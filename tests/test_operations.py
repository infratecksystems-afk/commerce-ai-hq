"""Operations slice: store mirror, launch checklist, product/pricing/order/support agents, Telegram, API.
Fixture data is marked simulated=1 or test-only; the real capture file is loaded read-only."""
import datetime as dt
import json
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from commerce_hq import api, db, launch, policy, runtime, store_state, taskqueue, telegram
from commerce_hq.agents import REGISTRY
from commerce_hq.connectors import shopify as cshop

ROOT = Path(__file__).resolve().parents[1]
CAPTURE = ROOT / "store" / "snapshots" / "2026-12-12T1720Z.json"
COSTS = ROOT / "store" / "costs.json"


@pytest.fixture
def conn():
    c = db.connect(":memory:")
    db.init(c)
    return c


def run(conn, agent, type, payload=None):
    tid, _ = taskqueue.enqueue(conn, agent_id=agent, type=type, payload=payload or {}, created_by="test")
    runtime.drain(conn, "t", 50)
    return db.one(conn, "SELECT status, result, error FROM tasks WHERE id=?", (tid,))


def fixture_state(orders=(), products=None):
    return {"shop": {"name": "Test shop", "myshopifyDomain": "test.myshopify.com", "plan": {"publicDisplayName": "Basic", "partnerDevelopment": False}},
            "productsCount": 1, "ordersCount": len(orders), "policies": None,
            "products": products if products is not None else [{"id": "gid://shopify/Product/1", "title": "Thing", "status": "ACTIVE", "tags": [],
                          "totalInventory": 5, "tracksInventory": True, "media_count": 3, "description_chars": 600,
                          "variants": [{"id": "gid://shopify/ProductVariant/1", "title": "Default", "price": "10.00", "sku": "T-1",
                                        "inventoryPolicy": "DENY", "inventoryQuantity": 5}]}],
            "orders": list(orders)}


def test_operational_agents_have_workflows():
    for aid in ("product_manager", "pricing", "orders", "support"):
        assert REGISTRY[aid].handlers, aid


def test_schema_v2_upgrade_from_v1(tmp_path):
    p = str(tmp_path / "x.db")
    c = db.connect(p)
    db.init(c)
    c.execute("UPDATE schema_version SET version=1")
    db.init(c)
    assert c.execute("SELECT version FROM schema_version").fetchone()[0] == db.SCHEMA_VERSION == 2


def test_real_capture_loads_and_audit_flags_launch_gaps(conn):
    store_state.import_capture(conn, str(CAPTURE))
    snap = store_state.latest(conn)
    assert snap["source"] == "shopify_connector" and snap["simulated"] == 0
    assert "@" not in CAPTURE.read_text()          # no email addresses in the committed capture
    r = run(conn, "product_manager", "audit_catalog")
    assert r["status"] == "done", r["error"]
    kinds = {(f["kind"]) for f in db.rows(conn, "SELECT kind FROM ops_findings WHERE status='open'")}
    assert {"no_photos", "unverified_facts", "cannot_be_bought"} <= kinds


def test_pricing_guard_uses_costs_and_owner_floor(conn):
    store_state.import_capture(conn, str(CAPTURE))
    store_state.load_costs(conn, str(COSTS))
    r = run(conn, "pricing", "check_prices")
    assert r["status"] == "done", r["error"]
    rows = {s["sku"]: s for s in json.loads(r["result"])["skus"]}
    assert set(rows) == {"KW-HEAD-1", "KW-SET-3", "KW-REFILL-1", "KW-REFILL-2"}
    # head: 39.99 - 12.60 landed (supplier page 2026-12-12 + est. tax) - (1.16+0.30) fees - 1 packing - 3.20 refund reserve = 21.73
    assert rows["KW-HEAD-1"]["contribution"] == pytest.approx(21.73, abs=0.01) and rows["KW-HEAD-1"]["status"] == "ok"
    # costs read on the supplier page are 'verified' -> no estimated-cost findings
    assert conn.execute("SELECT COUNT(*) FROM ops_findings WHERE kind='estimated_cost' AND status='open'").fetchone()[0] == 0
    # with a paid-ads cost of $35/order the head falls below the floor and a safe price is suggested
    r2 = run(conn, "pricing", "check_prices", {"ad_cost_per_order": 35})
    head = {s["sku"]: s for s in json.loads(r2["result"])["skus"]}["KW-HEAD-1"]
    assert head["status"] == "below_floor" and head["min_safe_price"] > 39.99


def test_costs_require_source(conn, tmp_path):
    f = tmp_path / "c.json"
    f.write_text(json.dumps({"costs": [{"sku": "X", "unit_cost": 1, "shipping_cost": 1, "basis": "estimate"}]}))
    with pytest.raises(ValueError):
        store_state.load_costs(conn, str(f))


def test_price_change_needs_approval_and_launch(conn):
    store_state.import_capture(conn, str(CAPTURE))
    r = run(conn, "pricing", "propose_price", {"sku": "KW-HEAD-1", "new_price": 42.0, "reason": "test"})
    aid = json.loads(r["result"])["approval_id"]
    assert db.one(conn, "SELECT status FROM approvals WHERE id=?", (aid,))["status"] == "pending"
    r = run(conn, "pricing", "apply_price", {"approval_id": aid})
    assert r["status"] == "dead" and "PermissionError" in r["error"]          # not approved, not launched
    conn.execute("UPDATE approvals SET status='approved' WHERE id=?", (aid,))
    r = run(conn, "pricing", "apply_price", {"approval_id": aid})
    assert r["status"] == "dead" and "development mode" in r["error"]         # blocked in development mode
    db.set_setting(conn, "mode", "supervised", "owner")
    r = run(conn, "pricing", "apply_price", {"approval_id": aid})
    assert r["status"] == "dead" and "launch" in r["error"]                    # still blocked: no launch authorisation


def test_variant_price_update_mock_transport(conn):
    seen = {}

    def handler(req):
        if req.url.path.endswith("access_token"):
            return httpx.Response(200, json={"access_token": "tok", "expires_in": 86399})
        seen["body"] = json.loads(req.content)
        return httpx.Response(200, json={"data": {"productVariantsBulkUpdate": {"productVariants": [{"id": "v1", "price": "42.00"}], "userErrors": []}}})

    s = cshop.AdminGraphQL(conn, "test-shop", "id", "secret", transport=httpx.MockTransport(handler))
    v = s.set_variant_price("gid://shopify/Product/1", "gid://shopify/ProductVariant/1", 42.0, "pricing", before={"price": 39.99})
    assert v["price"] == "42.00" and seen["body"]["variables"]["variants"][0]["price"] == "42.00"
    assert db.one(conn, "SELECT change FROM catalog_changes ORDER BY id DESC LIMIT 1")["change"] == "price_change"


def test_store_state_query_mock_transport(conn):
    def handler(req):
        if req.url.path.endswith("access_token"):
            return httpx.Response(200, json={"access_token": "tok", "expires_in": 86399})
        return httpx.Response(200, json={"data": {
            "shop": {"name": "S", "myshopifyDomain": "test-shop.myshopify.com", "plan": {"publicDisplayName": "Basic", "partnerDevelopment": False}},
            "productsCount": {"count": 1}, "ordersCount": {"count": 1},
            "products": {"nodes": [{"id": "p1", "title": "P", "handle": "p", "status": "ACTIVE", "tags": [], "totalInventory": 0, "tracksInventory": True,
                                    "updatedAt": "2026-12-12T00:00:00Z", "description": "abc", "media": {"nodes": []},
                                    "variants": {"nodes": [{"id": "v1", "title": "D", "price": "9.00", "sku": "S1", "inventoryPolicy": "DENY", "inventoryQuantity": 0}]}}]},
            "orders": {"nodes": [{"id": "o1", "name": "#1001", "createdAt": "2026-12-12T00:00:00Z", "displayFinancialStatus": "PAID",
                                  "displayFulfillmentStatus": "UNFULFILLED", "totalPriceSet": {"shopMoney": {"amount": "39.99", "currencyCode": "USD"}}}]}}})

    s = cshop.AdminGraphQL(conn, "test-shop", "id", "secret", transport=httpx.MockTransport(handler))
    st = s.store_state()
    assert st["products"][0]["description_chars"] == 3 and st["orders"][0]["total"] == "39.99"
    assert "customer" not in cshop.STORE_QUERY and "email" not in cshop.STORE_QUERY      # no personal data requested
    store_state.save_snapshot(conn, st, "test_fixture", simulated=True)
    assert store_state.money(conn)["orders_total"] == 0      # simulated orders never count as revenue


def test_order_monitor_flags_late_orders(conn):
    now = dt.datetime.now(dt.timezone.utc)
    ago = lambda h: (now - dt.timedelta(hours=h)).isoformat()  # noqa: E731
    orders = [{"id": "o1", "name": "#1001", "createdAt": ago(1), "displayFinancialStatus": "PAID", "displayFulfillmentStatus": "UNFULFILLED", "total": "39.99"},
              {"id": "o2", "name": "#1002", "createdAt": ago(72), "displayFinancialStatus": "PAID", "displayFulfillmentStatus": "UNFULFILLED", "total": "39.99"},
              {"id": "o3", "name": "#1003", "createdAt": ago(24 * 20), "displayFinancialStatus": "PAID", "displayFulfillmentStatus": "UNFULFILLED", "total": "64.99"},
              {"id": "o4", "name": "#1004", "createdAt": ago(30), "displayFinancialStatus": "PENDING", "displayFulfillmentStatus": "UNFULFILLED", "total": "16.99"},
              {"id": "o5", "name": "#1005", "createdAt": ago(24 * 20), "displayFinancialStatus": "PAID", "displayFulfillmentStatus": "FULFILLED", "total": "16.99"}]
    store_state.save_snapshot(conn, fixture_state(orders), "test_fixture", simulated=True)
    r = run(conn, "orders", "scan_orders")
    assert r["status"] == "done"
    f = {x["subject"]: x for x in db.rows(conn, "SELECT * FROM ops_findings WHERE agent_id='orders' AND status='open'")}
    assert set(f) == {"#1002", "#1003", "#1004"}
    assert f["#1003"]["severity"] == "critical" and f["#1004"]["kind"] == "unpaid"
    # once shipped, the finding resolves
    orders[2]["displayFulfillmentStatus"] = "FULFILLED"
    store_state.save_snapshot(conn, fixture_state(orders), "test_fixture", simulated=True)
    run(conn, "orders", "scan_orders")
    assert db.one(conn, "SELECT status FROM ops_findings WHERE subject='#1003'")["status"] == "resolved"


@pytest.mark.parametrize("msg,intent,human", [
    ("Where is my order? It hasn't arrived", "order_status", False),
    ("I want a refund please", "refund_return", False),
    ("The head arrived cracked", "damaged", False),
    ("Does it fit a 1/2 inch arm?", "product_question", False),
    ("I got a rash after using it", "safety_or_legal", True),
    ("Please cancel my order", "cancel", True),
    ("hello", "other", True)])
def test_support_classify_and_draft(conn, msg, intent, human):
    r = run(conn, "support", "draft_reply", {"message": msg, "simulated": True})
    out = json.loads(r["result"])
    assert out["intent"] == intent and out["needs_human"] is human
    d = db.one(conn, "SELECT * FROM support_drafts WHERE id=?", (out["draft_id"],))
    assert d["status"] == "draft" and d["simulated"] == 1
    for banned in ("guarantee", "cure", "100%", "certified"):
        assert banned not in d["draft"].lower()


def test_support_uses_order_status(conn):
    store_state.save_snapshot(conn, fixture_state([{"id": "o1", "name": "#1001", "createdAt": "2026-12-12T00:00:00+00:00",
                                                    "displayFinancialStatus": "PAID", "displayFulfillmentStatus": "UNFULFILLED", "total": "39.99"}]),
                              "test_fixture", simulated=True)
    out = json.loads(run(conn, "support", "draft_reply", {"message": "where is my order", "order_name": "1001"})["result"])
    assert "#1001" in out["draft"] and "unfulfilled" in out["draft"]


def test_launch_checklist_from_real_capture(conn):
    store_state.import_capture(conn, str(CAPTURE))
    store_state.load_costs(conn, str(COSTS))
    run(conn, "pricing", "check_prices")
    c = launch.checklist(conn)
    st = {i["key"]: i["status"] for i in c["items"]}
    assert c["ready"] is False
    assert st["paid_plan"] == "done" and st["store_name"] == "todo" and st["photos"] == "todo"
    assert st["policies"] == "todo" and st["payments_on"] == "unknown" and st["launch_authorized"] == "todo"
    launch.confirm_owner_step(conn, "payments_on", "owner")
    assert {i["key"]: i["status"] for i in launch.checklist(conn)["items"]}["payments_on"] == "done"


def test_owner_confirmations_are_owner_only(conn):
    assert "owner_confirmed_steps" in policy.OWNER_ONLY_SETTINGS
    with pytest.raises(KeyError):
        launch.confirm_owner_step(conn, "not_a_step", "owner")


def test_sync_store_without_credentials_dead_letters(conn):
    r = run(conn, "shopify", "sync_store")
    assert r["status"] == "dead" and "credentials" in r["error"]


# ---------- Telegram ----------

def _tg(conn, updates, sent):
    def handler(req):
        body = json.loads(req.content)
        if req.url.path.endswith("getUpdates"):
            return httpx.Response(200, json={"ok": True, "result": [u for u in updates if u["update_id"] >= body.get("offset", 0)]})
        sent.append(body)
        return httpx.Response(200, json={"ok": True, "result": {}})
    return telegram.Bot(conn, "TEST", "42", transport=httpx.MockTransport(handler))


def test_telegram_owner_only_and_once(conn):
    aid = policy.request_approval(conn, "supplier_order", "sample $20", {}, "master")
    ups = [{"update_id": 1, "message": {"chat": {"id": 42}, "text": f"/approve {aid} ok"}},
           {"update_id": 2, "message": {"chat": {"id": 99}, "text": "/stop"}}]
    sent = []
    bot = _tg(conn, ups, sent)
    assert bot.poll_once() == 2
    assert db.one(conn, "SELECT status FROM approvals WHERE id=?", (aid,))["status"] == "approved"
    assert db.get_setting(conn, "emergency_stop") is False          # stranger's /stop ignored
    assert len(sent) == 1 and "approved" in sent[0]["text"]
    assert bot.poll_once() == 0                                       # nothing handled twice


def test_telegram_commands(conn):
    assert "Commands" in telegram.handle(conn, "/help")
    assert "Store: not read yet" in telegram.handle(conn, "/status")
    assert telegram.handle(conn, "/approvals") == "No pending approvals."
    assert "ON" in telegram.handle(conn, "/stop") and policy.emergency_stopped(conn)
    telegram.handle(conn, "/resume")
    assert not policy.emergency_stopped(conn)
    assert "Launch readiness" in telegram.handle(conn, "/launch")


# ---------- API ----------

def test_api_operations_endpoints(monkeypatch, conn):
    store_state.import_capture(conn, str(CAPTURE))
    monkeypatch.setattr(api, "_conn", conn)
    c = TestClient(api.app)
    o = c.get("/api/overview").json()
    assert o["store"]["name"] == "Ma boutique" and o["active_products"] == 2 and o["revenue_actual"] == 0
    assert c.get("/api/store").json()["snapshot"]["products_count"] == 2
    assert "findings" in c.get("/api/operations").json()
    assert c.get("/api/launch").json()["ready"] is False
    assert c.post("/api/launch/confirm", json={"key": "store_name_typo"}).status_code == 400
    assert c.post("/api/launch/confirm", json={"key": "language_english"}).status_code == 200


def test_import_raw_connector_answer(conn, tmp_path):
    raw = {"fetched_at": "2026-12-12T17:20:00+00:00", "data": {
        "shop": {"name": "S", "myshopifyDomain": "s.myshopify.com", "plan": {"publicDisplayName": "Basic", "partnerDevelopment": False}},
        "productsCount": {"count": 1}, "ordersCount": {"count": 0},
        "products": {"nodes": [{"id": "p1", "title": "P", "handle": "p", "status": "DRAFT", "tags": [], "totalInventory": 0, "tracksInventory": True,
                                "updatedAt": None, "description": "hello", "media": {"nodes": [{"id": "m"}]},
                                "variants": {"nodes": [{"id": "v", "title": "D", "price": "5.00", "sku": "X", "inventoryPolicy": "DENY", "inventoryQuantity": 0}]}}]},
        "orders": {"nodes": []}}}
    f = tmp_path / "cap.json"
    f.write_text(json.dumps(raw))
    store_state.import_capture(conn, str(f))
    p = store_state.products(conn)[0]
    assert p["media_count"] == 1 and p["description_chars"] == 5 and p["status"] == "DRAFT"
    f.write_text(json.dumps({**raw, "fetched_at": None}))
    with pytest.raises(ValueError):
        store_state.import_capture(conn, str(f))


def test_wikimedia_retries_on_429():
    from commerce_hq.connectors import wikimedia
    calls, waits = [], []

    def handler(req):
        calls.append(1)
        if len(calls) < 3:
            return httpx.Response(429, headers={"retry-after": "1"})
        return httpx.Response(200, json={"items": [{"timestamp": "2026010100", "views": 10}]})

    url, series = wikimedia.fetch_monthly("Kettlebell", transport=httpx.MockTransport(handler), sleep=waits.append)
    assert series == [("2026-01", 10.0)] and waits == [1.0, 1.0]


def test_scan_stops_on_rate_limit_and_skips_fresh_topics(conn, monkeypatch):
    from commerce_hq.connectors import wikimedia
    calls = []

    def fake(article, months=36, transport=None):
        calls.append(article)
        if len(calls) == 3:
            raise wikimedia.RateLimited("429")
        return "https://wikimedia.org/fixture", [(f"2025-{m:02d}", 100.0 + m) for m in range(1, 13)]

    monkeypatch.setattr(wikimedia, "fetch_monthly", fake)
    r = run(conn, "market_intel", "scan_demand", {"spacing_s": 0, "limit": 8})
    out = json.loads(r["result"])
    assert r["status"] == "done" and out["scanned"] == 2 and out["rate_limited"] is True and len(calls) == 3
    fresh = [a for (a,) in conn.execute("SELECT wiki_article FROM watchlist WHERE topic IN (SELECT DISTINCT topic FROM signals)")]
    calls.clear()
    run(conn, "market_intel", "scan_demand", {"spacing_s": 0, "limit": 8})
    assert len(fresh) == 2 and not set(calls) & set(fresh)        # fresh topics are not fetched again this month


def test_pricing_guard_flags_estimated_costs(conn, tmp_path):
    store_state.import_capture(conn, str(CAPTURE))
    data = json.loads(COSTS.read_text())
    for c in data["costs"]:
        c["basis"] = "estimate"
    f = tmp_path / "est.json"
    f.write_text(json.dumps(data))
    store_state.load_costs(conn, str(f))
    r = run(conn, "pricing", "check_prices")
    assert r["status"] == "done", r["error"]
    assert conn.execute("SELECT COUNT(*) FROM ops_findings WHERE kind='estimated_cost' AND status='open'").fetchone()[0] == 4
