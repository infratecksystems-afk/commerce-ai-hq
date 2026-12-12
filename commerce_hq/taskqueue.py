"""Persistent task queue with leases, retries, a dead-letter state, dependencies,
idempotency keys (duplicate prevention) and delegation limits (no infinite loops).
"""
from __future__ import annotations

import datetime as dt
import sqlite3

from . import db

MAX_DEPTH = 4            # a task created by a task created by ... at most this deep
MAX_CHILDREN = 25        # one task cannot fan out into more than this many children
LEASE_SECONDS = 600
BACKOFF_BASE_S = 60


class QueueError(Exception):
    pass


def _ts(delta_s: float = 0) -> str:
    return (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=delta_s)).replace(microsecond=0).isoformat()


def enqueue(conn, *, agent_id: str, type: str, payload: dict | None = None, created_by: str,
            idempotency_key: str | None = None, parent_id: int | None = None, priority: int = 5,
            depends_on: list[int] | None = None, max_attempts: int = 3, delay_s: float = 0) -> tuple[int, bool]:
    """Returns (task_id, created). If the idempotency key already exists, returns the existing task."""
    if idempotency_key:
        existing = db.one(conn, "SELECT id FROM tasks WHERE idempotency_key=?", (idempotency_key,))
        if existing:
            return existing["id"], False
    depth = 0
    if parent_id is not None:
        parent = db.one(conn, "SELECT depth FROM tasks WHERE id=?", (parent_id,))
        if parent is None:
            raise QueueError(f"parent task {parent_id} does not exist")
        depth = parent["depth"] + 1
        if depth > MAX_DEPTH:
            raise QueueError(f"delegation depth {depth} exceeds limit {MAX_DEPTH}")
        n = conn.execute("SELECT COUNT(*) FROM tasks WHERE parent_id=?", (parent_id,)).fetchone()[0]
        if n >= MAX_CHILDREN:
            raise QueueError(f"task {parent_id} already has {n} children (limit {MAX_CHILDREN})")
    if not db.one(conn, "SELECT id FROM agents WHERE id=?", (agent_id,)):
        raise QueueError(f"unknown agent '{agent_id}'")
    now = db.utcnow()
    try:
        cur = conn.execute(
            "INSERT INTO tasks(type,agent_id,payload,status,priority,idempotency_key,parent_id,depth,depends_on,"
            "max_attempts,run_after,created_by,created_at,updated_at) VALUES (?,?,?,'queued',?,?,?,?,?,?,?,?,?,?)",
            (type, agent_id, db.jdump(payload or {}), priority, idempotency_key, parent_id, depth,
             db.jdump(depends_on or []), max_attempts, _ts(delay_s), created_by, now, now),
        )
    except sqlite3.IntegrityError:
        existing = db.one(conn, "SELECT id FROM tasks WHERE idempotency_key=?", (idempotency_key,))
        if existing:
            return existing["id"], False
        raise
    return cur.lastrowid, True


def _deps_done(conn, depends_on: list[int]) -> bool | None:
    """True when all dependencies are done, False when still pending, None when one failed for good."""
    if not depends_on:
        return True
    marks = ",".join("?" * len(depends_on))
    sts = [r["status"] for r in db.rows(conn, f"SELECT status FROM tasks WHERE id IN ({marks})", depends_on)]
    if any(s in ("dead", "cancelled") for s in sts):
        return None
    return len(sts) == len(depends_on) and all(s == "done" for s in sts)


def claim(conn, worker_id: str, agent_ids: list[str] | None = None) -> dict | None:
    """Atomically claim the next ready task. Expired leases are recovered first."""
    with db.tx(conn):
        now = db.utcnow()
        # automatic recovery: a worker died mid-task -> back to queued (counts as an attempt)
        conn.execute(
            "UPDATE tasks SET status='queued', lease_until=NULL, worker_id=NULL, error='lease expired', updated_at=? "
            "WHERE status='running' AND lease_until < ?", (now, now))
        sql = "SELECT * FROM tasks WHERE status='queued' AND run_after <= ?"
        params: list = [now]
        if agent_ids:
            sql += f" AND agent_id IN ({','.join('?' * len(agent_ids))})"
            params += agent_ids
        sql += " AND agent_id IN (SELECT id FROM agents WHERE enabled=1) ORDER BY priority, id LIMIT 50"
        for t in db.rows(conn, sql, params):
            ready = _deps_done(conn, db.jload(t["depends_on"], []))
            if ready is None:
                conn.execute("UPDATE tasks SET status='cancelled', error='dependency failed', updated_at=? WHERE id=?",
                             (now, t["id"]))
                continue
            if not ready:
                continue
            conn.execute(
                "UPDATE tasks SET status='running', attempts=attempts+1, lease_until=?, worker_id=?, updated_at=? WHERE id=?",
                (_ts(LEASE_SECONDS), worker_id, now, t["id"]))
            t.update(status="running", attempts=t["attempts"] + 1, worker_id=worker_id)
            t["payload"] = db.jload(t["payload"], {})
            return t
    return None


def complete(conn, task_id: int, result: dict) -> None:
    conn.execute("UPDATE tasks SET status='done', result=?, error=NULL, lease_until=NULL, updated_at=? WHERE id=?",
                 (db.jdump(result), db.utcnow(), task_id))


def fail(conn, task_id: int, error: str, retryable: bool = True) -> str:
    """Retry with exponential backoff; after max_attempts the task goes to the dead-letter state."""
    t = db.one(conn, "SELECT attempts, max_attempts FROM tasks WHERE id=?", (task_id,))
    if t is None:
        raise QueueError(f"task {task_id} not found")
    if retryable and t["attempts"] < t["max_attempts"]:
        delay = BACKOFF_BASE_S * (2 ** (t["attempts"] - 1))
        conn.execute("UPDATE tasks SET status='queued', error=?, lease_until=NULL, worker_id=NULL, run_after=?, updated_at=? "
                     "WHERE id=?", (error[:2000], _ts(delay), db.utcnow(), task_id))
        return "queued"
    conn.execute("UPDATE tasks SET status='dead', error=?, lease_until=NULL, updated_at=? WHERE id=?",
                 (error[:2000], db.utcnow(), task_id))
    return "dead"


def retry_dead(conn, task_id: int) -> None:
    conn.execute("UPDATE tasks SET status='queued', attempts=0, run_after=?, updated_at=? WHERE id=? AND status='dead'",
                 (db.utcnow(), db.utcnow(), task_id))


def stats(conn) -> dict:
    out = {s: 0 for s in ("queued", "running", "done", "failed", "dead", "cancelled")}
    for r in db.rows(conn, "SELECT status, COUNT(*) n FROM tasks GROUP BY status"):
        out[r["status"]] = r["n"]
    return out
