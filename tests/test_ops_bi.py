"""Operations review (priorities, alerts, duplicates, stalled work, scorecards), business report, Telegram self-test.
All data here is test fixture data (simulated or in-memory)."""
import datetime as dt
import json

import httpx
import pytest

from commerce_hq import bi, db, ops, runtime, store_state, taskqueue, telegram
from commerce_hq.agents import REGISTRY


@pytest.fixture
def conn():
    c = db.connect(":memory:")
    db.init(c)
    return c


def _state(orders):
    return {"shop": {"name": "T", "myshopifyDomain": "t.myshopify.com"}, "productsCount": 0, "ordersCount": len(orders),
            "products": [], "orders": orders, "fetched_at": db.utcnow()}


def _order(n, total, test=False, fin="PAID", src="web"):
    return {"id": f"gid://shopify/Order/{n}", "name": f"#{n}", "createdAt": db.utcnow(), "test": test, "sourceName": src,
            "displayFinancialStatus": fin, "displayFulfillmentStatus": "UNFULFILLED", "total": str(total), "currency": "USD"}


def test_priority_labels():
    assert [ops.label(p) for p in (0, 1, 2, 4, 5, 9)] == ["P0", "P1", "P2", "P2", "P3", "P3"]


def test_alert_dedup_and_reopen(conn):
    assert ops.raise_alert(conn, "k", "P1", "s", "first") is True
    assert ops.raise_alert(conn, "k", "P1", "s", "again") is False
    a = db.one(conn, "SELECT * FROM alerts WHERE key='k'")
    assert a["seen_count"] == 2 and a["message"] == "again"
    assert ops.resolve_others(conn, "s", set()) == 1
    assert ops.raise_alert(conn, "k", "P1", "s", "back") is True     # re-opened counts as new
    with pytest.raises(ValueError):
        ops.raise_alert(conn, "x", "P9", "s", "bad level")


def test_deliver_without_bot_keeps_pending_and_with_bot_sends_once(conn):
    ops.raise_alert(conn, "a", "P0", "s", "paid order not shipped")
    ops.raise_alert(conn, "b", "P3", "s", "tidy docs")
    r = ops.deliver(conn, None)
    assert r["sent"] == 0 and r["pending"] == 1

    class FakeBot:
        sent = []

        def notify(self, text):
            self.sent.append(text)
    bot = FakeBot()
    assert ops.deliver(conn, bot) == {"sent": 1, "pending": 0}
    assert ops.deliver(conn, bot) == {"sent": 0, "pending": 0}       # never re-sent
    assert len(bot.sent) == 1 and "P0 paid order not shipped" in bot.sent[0] and "tidy" not in bot.sent[0]


def test_deliver_failure_is_recorded_and_retried(conn):
    ops.raise_alert(conn, "a", "P1", "s", "x")

    class Broken:
        def notify(self, text):
            raise RuntimeError("down")
    r = ops.deliver(conn, Broken())
    assert r["sent"] == 0 and "down" in r["why"]
    assert db.one(conn, "SELECT delivered_at FROM alerts WHERE key='a'")["delivered_at"] is None


def test_duplicates_cancelled(conn):
    a, _ = taskqueue.enqueue(conn, agent_id="pricing", type="check_prices", created_by="t")
    b, _ = taskqueue.enqueue(conn, agent_id="pricing", type="check_prices", created_by="t")
    c, _ = taskqueue.enqueue(conn, agent_id="pricing", type="check_prices", payload={"x": 1}, created_by="t")
    assert ops.cancel_duplicates(conn) == [b]
    assert db.one(conn, "SELECT status FROM tasks WHERE id=?", (c,))["status"] == "queued"


def test_review_flags_stalled_network_block_and_scorecards(conn, monkeypatch):
    tid, _ = taskqueue.enqueue(conn, agent_id="orders", type="scan_orders", created_by="t")
    conn.execute("UPDATE tasks SET run_after='2026-01-01T00:00:00+00:00' WHERE id=?", (tid,))
    # a network-policy refusal is not retried
    def blocked(ctx):
        raise RuntimeError("ProxyError: 403 Forbidden (agent proxy: no rule or network setting allows this host)")
    monkeypatch.setitem(REGISTRY["shopify"].handlers, "sync_store", blocked)
    sid, _ = taskqueue.enqueue(conn, agent_id="shopify", type="sync_store", created_by="t")
    runtime.run_task(conn, taskqueue.claim(conn, "w", ["shopify"]))
    t = db.one(conn, "SELECT status, attempts FROM tasks WHERE id=?", (sid,))
    assert t == {"status": "dead", "attempts": 1}
    r = ops.review(conn)
    keys = {a["key"]: a["level"] for a in ops.open_alerts(conn)}
    assert keys.get("blocked:shopify.sync_store") == "P2"
    assert "stalled_tasks" in keys and r["stalled"][0]["id"] == tid
    cards = {c["agent"]: c for c in ops.scorecards(conn)}
    assert cards["shopify"]["state"] == "failing" and cards["shopify"]["success_rate"] == 0.0
    assert cards["support"]["state"] == "never_ran"


def test_review_turns_findings_into_alerts_and_resolves_them(conn):
    store_state.upsert_finding(conn, "orders", "past_ship_promise", "#1001", "critical", "late")
    store_state.upsert_finding(conn, "pricing", "x", "y", "medium", "minor")
    ops.review(conn)
    lv = {a["key"]: a["level"] for a in ops.open_alerts(conn)}
    assert lv == {"finding:orders:past_ship_promise:#1001": "P0"}
    conn.execute("UPDATE ops_findings SET status='resolved'")
    assert ops.review(conn)["resolved"] == 1


def test_test_orders_excluded_everywhere(conn):
    store_state.save_snapshot(conn, _state([_order(1, 40), _order(2, 99, test=True), _order(3, 25, src="shop")]), "test_fixture")
    assert store_state.money(conn)["revenue"] == 65.0 and store_state.money(conn)["orders_total"] == 2
    r = bi.report(conn)
    m = r["metrics"]
    assert r["excluded"]["test_orders"] == 1
    assert m["orders_all_time"]["value"] == 2 and m["paid_revenue_all_time"]["value"] == 65.0
    assert m["average_order_value"]["value"] == 32.5
    assert m["orders_by_sales_channel"]["value"] == {"web": 1, "shop": 1}


def test_bi_marks_missing_figures_unavailable(conn, tmp_path):
    r = bi.report(conn)
    assert all(v["value"] is None for v in r["metrics"].values() if v["status"] in ("unavailable", "not_applicable"))
    assert r["metrics"]["sessions"]["status"] == "unavailable" and r["metrics"]["ad_spend"]["status"] == "not_applicable"
    p = tmp_path / "m.json"
    p.write_text(json.dumps({"fetched_at": "2026-12-13T01:20:00Z", "period": "7d", "results": {
        "sessions": {"rows": [{"sessions": "20", "conversion_rate": "0.0"}]},
        "sessions_by_referrer": {"rows": [{"referrer_source": "direct", "sessions": "20"}]}}}))
    r = bi.report(conn, bi.load_metrics(str(p)))
    assert r["metrics"]["sessions"]["value"] == 20 and r["metrics"]["sessions"]["status"] == "verified"
    assert r["metrics"]["sessions_by_referrer"]["value"] == {"direct": 20}
    assert "| sessions | 20 | verified |" in bi.to_markdown(r)
    p.write_text("{}")
    with pytest.raises(ValueError):
        bi.load_metrics(str(p))


def test_order_monitor_skips_test_orders(conn):
    o = _order(9, 40, test=True)
    o["createdAt"] = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=30)).isoformat()
    store_state.save_snapshot(conn, _state([o]), "test_fixture")
    tid, _ = taskqueue.enqueue(conn, agent_id="orders", type="scan_orders", created_by="t")
    runtime.drain(conn, "t")
    res = db.jload(db.one(conn, "SELECT result FROM tasks WHERE id=?", (tid,))["result"])
    assert res["orders"] == 0 and res["test_orders_skipped"] == 1
    assert conn.execute("SELECT COUNT(*) FROM ops_findings WHERE status='open'").fetchone()[0] == 0


def test_schema_v3_adds_order_columns_to_old_db(tmp_path):
    p = str(tmp_path / "old.db")
    c = db.connect(p)
    c.executescript(db.SCHEMA_FILE.read_text().split("-- ---- Operations (schema v3)")[0])
    c.execute("INSERT INTO schema_version(version) VALUES (2)")
    c.execute("ALTER TABLE store_orders DROP COLUMN test") if "test" in {r[1] for r in c.execute("PRAGMA table_info(store_orders)")} else None
    db.init(c)
    cols = {r[1] for r in c.execute("PRAGMA table_info(store_orders)")}
    assert {"test", "source_name"} <= cols and c.execute("SELECT version FROM schema_version").fetchone()[0] == 3


def test_telegram_self_test_paths():
    assert telegram.self_test(env={})["step"] == "env"
    calls = []

    def ok(req):
        calls.append(req.url.path.rsplit("/", 1)[-1])
        return httpx.Response(200, json={"ok": True, "result": {"username": "kw_bot"} if "getMe" in str(req.url) else {}})
    r = telegram.self_test(env={"TELEGRAM_BOT_TOKEN": "123:abc", "TELEGRAM_OWNER_CHAT_ID": "5"}, transport=httpx.MockTransport(ok))
    assert r == {"status": "verified", "step": "send", "bot": "kw_bot"} and calls == ["getMe", "sendMessage"]

    def bad(req):
        return httpx.Response(401, json={"ok": False, "description": "Unauthorized"})
    r = telegram.self_test(env={"TELEGRAM_BOT_TOKEN": "123:abc", "TELEGRAM_OWNER_CHAT_ID": "5"}, transport=httpx.MockTransport(bad))
    assert r["status"] == "failed" and r["step"] == "token" and "123:abc" not in r["detail"]


def test_telegram_alerts_command(conn):
    assert telegram.handle(conn, "/alerts") == "No open alerts."
    ops.raise_alert(conn, "a", "P1", "s", "dead task")
    assert "P1 dead task" in telegram.handle(conn, "/alerts")


def test_cli_schedule_toggle(tmp_path, monkeypatch, capsys):
    from commerce_hq import cli
    monkeypatch.setenv("COMMERCE_HQ_DB", str(tmp_path / "c.db"))
    cli.main(["schedule", "demand_scan", "off", "--why", "single product"])
    rows = {r["job"]: r["enabled"] for r in json.loads(capsys.readouterr().out)}
    assert rows["demand_scan"] == 0 and rows["health_check"] == 1
    with pytest.raises(SystemExit):
        cli.main(["schedule", "nope", "on"])
