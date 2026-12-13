"""One Command Center cycle for a scheduled shift session (no always-on server needed yet).

  python scripts/shift_cycle.py [--capture /tmp/store-capture.json] [--metrics /tmp/metrics-capture.json]

1. Copies the persistent database from the project folder (PERSIST, below) to local disk (SQLite must not run on a network mount).
2. Imports the store capture if given (a read-only Shopify connector answer to connectors.shopify.STORE_QUERY, with fetched_at),
   else tries the Shopify agent's own sync (needs the store host on the network allowlist).
3. Loads store/costs.json, runs the operations agents and the health check, then the worker cycle (scheduled jobs).
4. Operations review (commerce_hq/ops.py): cancels duplicate tasks, raises P0-P3 alerts, scores the agents, and sends
   new P0/P1 alerts by Telegram when it is configured (otherwise the shift report carries them).
5. Business report (commerce_hq/bi.py), with the ShopifyQL metrics capture if given; missing figures say so.
6. Exports the read-only Command Center snapshot HTML and copies the database back.
Prints a short JSON summary for the shift report. Never publishes, reprices, spends or contacts anyone.
"""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PERSIST = Path(os.environ.get("COMMERCE_HQ_PERSIST", "/mnt/project-files/commerce-ai-hq/data/hq.db"))
LOCAL = Path(os.environ.get("COMMERCE_HQ_DB", "/tmp/commerce_hq/hq.db"))
SNAPSHOT_OUT = Path(os.environ.get("COMMERCE_HQ_SNAPSHOT", "/mnt/project-files/commerce-ai-hq/command-center-snapshot.html"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--capture")
    ap.add_argument("--metrics", help="ShopifyQL answers for commerce_hq.bi.METRICS_QUERIES (see the shift playbook)")
    ap.add_argument("--slot", help="run name for duplicate prevention, e.g. 2026-12-13-morning (default: UTC date + hour)")
    ap.add_argument("--no-persist", action="store_true", help="work on the local DB only (tests, dry runs)")
    a = ap.parse_args()
    LOCAL.parent.mkdir(parents=True, exist_ok=True)
    if not a.no_persist and PERSIST.exists():
        shutil.copy2(PERSIST, LOCAL)
    os.environ["COMMERCE_HQ_DB"] = str(LOCAL)
    import datetime as dt

    from commerce_hq import bi, db, launch, ops, runtime, store_state, taskqueue
    from commerce_hq.telegram import Bot
    slot = a.slot or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H")
    conn = db.connect(str(LOCAL))
    db.init(conn)
    out = {"db": str(LOCAL)}
    if a.capture:
        out["capture"] = store_state.import_capture(conn, a.capture)
    else:
        taskqueue.enqueue(conn, agent_id="shopify", type="sync_store", created_by="shift", priority=1,
                          idempotency_key=f"shift:{slot}:sync_store")
    store_state.load_costs(conn, str(ROOT / "store" / "costs.json"))
    for agent, typ in (("product_manager", "audit_catalog"), ("pricing", "check_prices"), ("orders", "scan_orders"), ("master", "health_check")):
        # one task per agent per run: re-running the same shift never queues the work twice
        taskqueue.enqueue(conn, agent_id=agent, type=typ, created_by="shift", priority=2, idempotency_key=f"shift:{slot}:{agent}.{typ}")
    out["ran"] = runtime.drain(conn, "shift", 200)
    runtime.tick(conn, "shift")
    out["failed"] = db.rows(conn, "SELECT agent_id, type, substr(error,1,160) error FROM tasks WHERE status='dead' AND created_by='shift'")
    lr = launch.checklist(conn)
    out["launch"] = lr["counts"]
    out["open_findings"] = {r["severity"]: r["n"] for r in db.rows(conn, "SELECT severity, COUNT(*) n FROM ops_findings WHERE status='open' GROUP BY severity")}
    out["money"] = store_state.money(conn)
    out["ops"] = ops.review(conn)
    out["alerts_delivery"] = ops.deliver(conn, Bot.from_env(conn))
    rep = bi.report(conn, bi.load_metrics(a.metrics))
    out["bi"] = {"summary": rep["summary"], "excluded": rep["excluded"],
                 "figures": {k: v["value"] for k, v in rep["metrics"].items() if v["status"] == "verified"}}
    conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")   # everything into the main file before it is copied
    conn.close()
    if not a.no_persist:
        import subprocess
        subprocess.run([sys.executable, str(ROOT / "scripts" / "export_snapshot.py"), str(SNAPSHOT_OUT)], check=True,
                       env={**os.environ, "COMMERCE_HQ_DB": str(LOCAL)})
        PERSIST.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(LOCAL, PERSIST)
        out["persisted_to"] = str(PERSIST)
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
