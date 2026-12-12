"""Command line: python -m commerce_hq <command>

  init                         create/upgrade the database and seed defaults
  worker [--once] [--interval N]  run the persistent worker (or one cycle)
  serve [--host H] [--port P]  run the Command Center (API + dashboard)
  enqueue AGENT TYPE [JSON]    queue a task for an agent
  import FILE.json             load a research file (candidates, evidence, quotes, competitor prices) through the agents
  report                       print the executive report as JSON
  status                       health snapshot
"""
from __future__ import annotations

import argparse
import json
import sys

from . import db, runtime, taskqueue


def main(argv=None):
    ap = argparse.ArgumentParser(prog="commerce_hq")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    w = sub.add_parser("worker")
    w.add_argument("--once", action="store_true")
    w.add_argument("--interval", type=int, default=60)
    s = sub.add_parser("serve")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8040)
    e = sub.add_parser("enqueue")
    e.add_argument("agent")
    e.add_argument("type")
    e.add_argument("payload", nargs="?", default="{}")
    i = sub.add_parser("import")
    i.add_argument("file")
    sub.add_parser("report")
    sub.add_parser("status")
    a = ap.parse_args(argv)

    if a.cmd == "serve":
        import uvicorn
        uvicorn.run("commerce_hq.api:app", host=a.host, port=a.port)
        return
    if a.cmd == "worker":
        runtime.run_worker(once=a.once, interval_s=a.interval)
        return
    conn = db.connect()
    db.init(conn)
    if a.cmd == "init":
        print("database ready:", db.default_path())
    elif a.cmd == "enqueue":
        print(taskqueue.enqueue(conn, agent_id=a.agent, type=a.type, payload=json.loads(a.payload), created_by="owner-cli"))
    elif a.cmd == "import":
        from .research_import import import_file
        print(json.dumps(import_file(conn, a.file), indent=2))
    elif a.cmd == "report":
        from .agents.master import build_report
        print(json.dumps(build_report(conn), indent=2, default=str))
    elif a.cmd == "status":
        from .agents.master import health_snapshot
        print(json.dumps(health_snapshot(conn), indent=2, default=str))


if __name__ == "__main__":
    sys.exit(main())
