"""Task execution and the persistent worker loop.

run_task()  executes one claimed task through its agent handler with error handling, retries and agent stats.
Worker      single-process loop: heartbeat -> master dispatch (schedule) -> drain ready tasks -> sleep.
            Safe to run several workers: claiming is atomic. `--once` mode suits cron / GitHub Actions.
"""
from __future__ import annotations

import os
import socket
import time
import traceback
import uuid

from . import db, policy, taskqueue
from .agents import REGISTRY
from .agents.base import Context, TaskInputError


def is_network_policy_block(e: BaseException) -> bool:
    text = f"{type(e).__name__}: {e}"
    return "agent proxy" in text or "Host not in allowlist" in text


def run_task(conn, task: dict) -> str:
    spec = REGISTRY.get(task["agent_id"])
    handler = spec.handlers.get(task["type"]) if spec else None
    if handler is None:
        taskqueue.fail(conn, task["id"], f"no handler for {task['agent_id']}.{task['type']}", retryable=False)
        return "dead"
    conn.execute("UPDATE agents SET status='running', current_activity=? WHERE id=?", (task["type"], spec.id))
    ctx = Context(conn, spec, task)
    try:
        with db.tx(conn):
            result = handler(ctx)
            taskqueue.complete(conn, task["id"], result or {})
            conn.execute("UPDATE agents SET status='idle', current_activity=NULL, last_success_at=?, "
                         "tasks_completed=tasks_completed+1, last_error=NULL WHERE id=?", (db.utcnow(), spec.id))
        return "done"
    except (TaskInputError, PermissionError) as e:
        outcome = taskqueue.fail(conn, task["id"], f"{type(e).__name__}: {e}", retryable=False)
    except Exception as e:  # noqa: BLE001 - every failure is recorded, then retried or dead-lettered
        # A host refused by the network policy will be refused again: retrying only repeats the failure.
        retryable = not is_network_policy_block(e)
        outcome = taskqueue.fail(conn, task["id"], f"{type(e).__name__}: {e}\n{traceback.format_exc(limit=3)}", retryable=retryable)
    status = "error" if outcome == "dead" else "idle"
    conn.execute("UPDATE agents SET status=?, current_activity=NULL, tasks_failed=tasks_failed+1, last_error=? WHERE id=?",
                 (status, (db.one(conn, "SELECT error FROM tasks WHERE id=?", (task["id"],)) or {}).get("error", "")[:500], spec.id))
    db.log_activity(conn, spec.id, "task_failed", f"#{task['id']} {task['type']} -> {outcome}", task["id"],
                    level="error" if outcome == "dead" else "warning")
    return outcome


def drain(conn, worker_id: str, max_tasks: int = 100) -> int:
    n = 0
    while n < max_tasks:
        t = taskqueue.claim(conn, worker_id)
        if t is None:
            break
        run_task(conn, t)
        n += 1
    return n


def beat(conn, worker_id: str, started: str, ran: int, status: str = "running") -> None:
    conn.execute("INSERT INTO worker_heartbeats(worker_id,host,started_at,last_beat,tasks_run,status) VALUES (?,?,?,?,?,?) "
                 "ON CONFLICT(worker_id) DO UPDATE SET last_beat=excluded.last_beat, tasks_run=excluded.tasks_run, status=excluded.status",
                 (worker_id, socket.gethostname(), started, db.utcnow(), ran, status))


def tick(conn, worker_id: str) -> int:
    """One cycle: dispatch due schedule entries, then run whatever is ready."""
    taskqueue.enqueue(conn, agent_id="master", type="dispatch_schedule", created_by="worker",
                      idempotency_key=f"dispatch:{int(time.time() // 300)}", priority=1)
    return drain(conn, worker_id)


def run_worker(once: bool = False, interval_s: int = 60, path: str | None = None) -> None:
    conn = db.connect(path)
    db.init(conn)
    worker_id = os.environ.get("WORKER_ID") or f"{socket.gethostname()}-{uuid.uuid4().hex[:6]}"
    started, ran = db.utcnow(), 0
    db.log_activity(conn, "master", "worker_started", f"{worker_id} mode={policy.current_mode(conn)}")
    try:
        while True:
            beat(conn, worker_id, started, ran)
            ran += tick(conn, worker_id)
            beat(conn, worker_id, started, ran, "idle")
            if once:
                break
            time.sleep(interval_s)
    finally:
        beat(conn, worker_id, started, ran, "stopped")
