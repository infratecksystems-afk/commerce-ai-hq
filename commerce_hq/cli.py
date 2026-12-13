"""Command line: python -m commerce_hq <command>

  init                         create/upgrade the database and seed defaults
  worker [--once] [--interval N]  run the persistent worker (or one cycle)
  serve [--host H] [--port P]  run the Command Center (API + dashboard)
  enqueue AGENT TYPE [JSON]    queue a task for an agent
  import FILE.json             load a research file (candidates, evidence, quotes, competitor prices) through the agents
  import-store FILE.json       load a read-only store capture (store/snapshots/) into the store mirror
  load-costs FILE.json         load the per-SKU cost basis (store/costs.json) for the pricing guard
  telegram [--once]            run the owner's Telegram command center (needs TELEGRAM_BOT_TOKEN, TELEGRAM_OWNER_CHAT_ID)
  telegram-test                check the Telegram set-up and send the owner one test message
  ops-review                   operations review: alerts (P0-P3), stalled/duplicate tasks, agent scorecards
  bi-report [--metrics F] [--md]  business report; missing figures are marked unavailable
  schedule [JOB on|off] [--why TEXT]  list the worker schedule, or switch one job on/off (logged)
  launch                       print the launch-readiness checklist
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
    sub.add_parser("import-store").add_argument("file")
    sub.add_parser("load-costs").add_argument("file")
    t = sub.add_parser("telegram")
    t.add_argument("--once", action="store_true")
    sub.add_parser("telegram-test")
    sub.add_parser("ops-review")
    b = sub.add_parser("bi-report")
    b.add_argument("--metrics")
    b.add_argument("--md", action="store_true")
    sc = sub.add_parser("schedule")
    sc.add_argument("job", nargs="?")
    sc.add_argument("state", nargs="?", choices=["on", "off"])
    sc.add_argument("--why", default="")
    sub.add_parser("launch")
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
    if a.cmd == "telegram-test":
        from .telegram import self_test
        print(json.dumps(self_test(), indent=2))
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
    elif a.cmd == "import-store":
        from .store_state import import_capture
        print(json.dumps(import_capture(conn, a.file)))
    elif a.cmd == "load-costs":
        from .store_state import load_costs
        print(load_costs(conn, a.file), "cost rows loaded")
    elif a.cmd == "launch":
        from .launch import checklist
        print(json.dumps(checklist(conn), indent=2, default=str))
    elif a.cmd == "telegram":
        from .telegram import Bot
        bot = Bot.from_env(conn)
        if bot is None:
            sys.exit("TELEGRAM_BOT_TOKEN and TELEGRAM_OWNER_CHAT_ID must be set in the environment")
        while True:
            bot.poll_once(0 if a.once else 30)
            if a.once:
                break
    elif a.cmd == "ops-review":
        from . import ops
        print(json.dumps(ops.review(conn), indent=2, default=str))
    elif a.cmd == "bi-report":
        from . import bi
        r = bi.report(conn, bi.load_metrics(a.metrics))
        print(bi.to_markdown(r) if a.md else json.dumps(r, indent=2, default=str))
    elif a.cmd == "schedule":
        if a.job and a.state:
            n = conn.execute("UPDATE schedule SET enabled=? WHERE job=?", (int(a.state == "on"), a.job)).rowcount
            if not n:
                sys.exit(f"no schedule job '{a.job}'")
            db.log_activity(conn, "owner-cli", f"schedule_{a.state}", f"{a.job}: {a.why}")
        print(json.dumps(db.rows(conn, "SELECT job, agent_id, task_type, every_minutes, enabled, last_enqueued_at FROM schedule ORDER BY job"), indent=2))
    elif a.cmd == "report":
        from .agents.master import build_report
        print(json.dumps(build_report(conn), indent=2, default=str))
    elif a.cmd == "status":
        from .agents.master import health_snapshot
        print(json.dumps(health_snapshot(conn), indent=2, default=str))


if __name__ == "__main__":
    sys.exit(main())
