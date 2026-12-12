"""One Command Center cycle for a scheduled shift session (no always-on server needed yet).

  python scripts/shift_cycle.py [--capture store/snapshots/<file>.json]

1. Copies the persistent database from the project folder (PERSIST, below) to local disk (SQLite must not run on a network mount).
2. Imports the store capture if given (a read-only Shopify connector answer to connectors.shopify.STORE_QUERY, with fetched_at),
   else tries the Shopify agent's own sync (needs the store host on the network allowlist).
3. Loads store/costs.json, runs the operations agents and the health check, then the worker cycle (scheduled jobs).
4. Exports the read-only Command Center snapshot HTML and copies the database back.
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
    ap.add_argument("--no-persist", action="store_true", help="work on the local DB only (tests, dry runs)")
    a = ap.parse_args()
    LOCAL.parent.mkdir(parents=True, exist_ok=True)
    if not a.no_persist and PERSIST.exists():
        shutil.copy2(PERSIST, LOCAL)
    os.environ["COMMERCE_HQ_DB"] = str(LOCAL)
    from commerce_hq import db, launch, runtime, store_state, taskqueue
    conn = db.connect(str(LOCAL))
    db.init(conn)
    out = {"db": str(LOCAL)}
    if a.capture:
        out["capture"] = store_state.import_capture(conn, a.capture)
    else:
        taskqueue.enqueue(conn, agent_id="shopify", type="sync_store", created_by="shift", priority=1)
    store_state.load_costs(conn, str(ROOT / "store" / "costs.json"))
    for agent, typ in (("product_manager", "audit_catalog"), ("pricing", "check_prices"), ("orders", "scan_orders"), ("master", "health_check")):
        taskqueue.enqueue(conn, agent_id=agent, type=typ, created_by="shift", priority=2)
    out["ran"] = runtime.drain(conn, "shift", 200)
    runtime.tick(conn, "shift")
    out["failed"] = db.rows(conn, "SELECT agent_id, type, substr(error,1,160) error FROM tasks WHERE status='dead' AND created_by='shift'")
    lr = launch.checklist(conn)
    out["launch"] = lr["counts"]
    out["open_findings"] = {r["severity"]: r["n"] for r in db.rows(conn, "SELECT severity, COUNT(*) n FROM ops_findings WHERE status='open' GROUP BY severity")}
    out["money"] = store_state.money(conn)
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
