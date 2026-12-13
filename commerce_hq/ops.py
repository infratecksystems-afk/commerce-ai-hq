"""Daily operations review: priorities, stalled and duplicate work, agent scorecards, owner alerts.

Run by scripts/shift_cycle.py on every scheduled shift (and by `python -m commerce_hq ops-review`).
It only reads the queue and the findings, cancels exact duplicate queued tasks, and records alerts.
It never touches the store, money or customers.

Priorities (used for alerts and for the shift's work queue, see docs/OPERATIONS.md):
  P0  money or a customer at risk now (paid order not shipped, checkout or payments broken, live price under cost)
  P1  revenue blocked or automation failing (dead tasks, a below-margin price, an owner step overdue)
  P2  growth work (conversion, content, channels); degraded automation that has a working fallback
  P3  housekeeping (docs, refactors, stale drafts)
Task queue priorities are integers (lower runs first); `label()` maps them onto P0-P3.
"""
from __future__ import annotations

import datetime as dt
from collections import defaultdict

from . import db

LEVELS = ("P0", "P1", "P2", "P3")
STALL_HOURS = 12            # a ready task nobody ran for this long is stalled
SILENT_AGENT_HOURS = 48     # a scheduled agent with no success for this long is flagged
DEAD_WINDOW_DAYS = 7        # dead tasks older than this are history, not alerts
FINDING_LEVEL = {"critical": "P0", "high": "P1"}   # lower findings stay on the dashboard, not in alerts


def label(priority: int) -> str:
    if priority <= 0:
        return "P0"
    if priority == 1:
        return "P1"
    return "P2" if priority <= 4 else "P3"


def _now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def _age_h(ts: str | None, now: dt.datetime) -> float | None:
    if not ts:
        return None
    return (now - dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))).total_seconds() / 3600


# ---- alerts -----------------------------------------------------------------------------------

def raise_alert(conn, key: str, level: str, source: str, message: str) -> bool:
    """Record an alert once per key. Returns True when it is new (or re-opened), False when it was already open."""
    if level not in LEVELS:
        raise ValueError(f"level must be one of {LEVELS}")
    now = db.utcnow()
    old = db.one(conn, "SELECT status FROM alerts WHERE key=?", (key,))
    if old is None:
        conn.execute("INSERT INTO alerts(key,level,source,message,first_seen,last_seen) VALUES (?,?,?,?,?,?)",
                     (key, level, source, message[:1000], now, now))
        return True
    reopened = old["status"] != "open"
    conn.execute("UPDATE alerts SET level=?, message=?, last_seen=?, seen_count=seen_count+1, status='open', resolved_at=NULL"
                 + (", delivered_at=NULL" if reopened else "") + " WHERE key=?", (level, message[:1000], now, key))
    return reopened


def resolve_others(conn, source: str, keep: set[str]) -> int:
    n = 0
    for a in db.rows(conn, "SELECT id, key FROM alerts WHERE source=? AND status='open'", (source,)):
        if a["key"] not in keep:
            conn.execute("UPDATE alerts SET status='resolved', resolved_at=? WHERE id=?", (db.utcnow(), a["id"]))
            n += 1
    return n


def open_alerts(conn, levels=LEVELS) -> list[dict]:
    marks = ",".join("?" * len(levels))
    return db.rows(conn, f"SELECT * FROM alerts WHERE status='open' AND level IN ({marks}) ORDER BY level, id", tuple(levels))


def deliver(conn, bot=None, levels=("P0", "P1")) -> dict:
    """Send open, not yet delivered P0/P1 alerts to the owner by Telegram. Without a bot they stay pending
    and the shift report carries them instead. Each alert is sent at most once until it re-opens."""
    pending = [a for a in open_alerts(conn, levels) if not a["delivered_at"]]
    if not pending:
        return {"sent": 0, "pending": 0}
    if bot is None:
        for a in pending:
            conn.execute("UPDATE alerts SET delivery_note=? WHERE id=?", ("Telegram not configured: shown in the shift report", a["id"]))
        return {"sent": 0, "pending": len(pending), "why": "Telegram not configured (TELEGRAM_BOT_TOKEN / TELEGRAM_OWNER_CHAT_ID)"}
    text = "Commerce AI HQ alerts\n" + "\n".join(f"{a['level']} {a['message']}" for a in pending)
    try:
        bot.notify(text)
    except Exception as e:  # noqa: BLE001 - a failed alert must not stop the shift; it is retried next run
        for a in pending:
            conn.execute("UPDATE alerts SET delivery_note=? WHERE id=?", (f"send failed: {str(e)[:200]}", a["id"]))
        return {"sent": 0, "pending": len(pending), "why": f"Telegram send failed: {str(e)[:200]}"}
    now = db.utcnow()
    for a in pending:
        conn.execute("UPDATE alerts SET delivered_at=?, delivery_note='telegram' WHERE id=?", (now, a["id"]))
    return {"sent": len(pending), "pending": 0}


# ---- review -----------------------------------------------------------------------------------

def cancel_duplicates(conn) -> list[int]:
    """Cancel queued tasks that repeat an earlier queued/running task exactly (same agent, type and payload)."""
    seen, cancelled = {}, []
    for t in db.rows(conn, "SELECT id, agent_id, type, payload, status FROM tasks WHERE status IN ('queued','running') ORDER BY id"):
        k = (t["agent_id"], t["type"], t["payload"])
        if k in seen and t["status"] == "queued":
            conn.execute("UPDATE tasks SET status='cancelled', error=?, updated_at=? WHERE id=?",
                         (f"duplicate of task #{seen[k]}", db.utcnow(), t["id"]))
            cancelled.append(t["id"])
        else:
            seen.setdefault(k, t["id"])
    return cancelled


def scorecards(conn, now: dt.datetime | None = None) -> list[dict]:
    """One row per agent from real task history: what it did, how often it failed, whether it is silent."""
    now = now or _now()
    scheduled = {r["agent_id"] for r in db.rows(conn, "SELECT DISTINCT agent_id FROM schedule WHERE enabled=1")}
    by_agent = defaultdict(lambda: defaultdict(int))
    for r in db.rows(conn, "SELECT agent_id, status, COUNT(*) n FROM tasks GROUP BY agent_id, status"):
        by_agent[r["agent_id"]][r["status"]] = r["n"]
    findings = {r["agent_id"]: r["n"] for r in db.rows(conn, "SELECT agent_id, COUNT(*) n FROM ops_findings WHERE status='open' GROUP BY agent_id")}
    out = []
    for a in db.rows(conn, "SELECT id, name, enabled, last_success_at, last_error FROM agents ORDER BY id"):
        c = by_agent[a["id"]]
        done, dead = c["done"], c["dead"]
        finished = done + dead
        age = _age_h(a["last_success_at"], now)
        if not a["enabled"]:
            state = "disabled"
        elif finished == 0 and not c["queued"]:
            state = "never_ran"
        elif c["dead"]:
            state = "failing"
        elif a["id"] in scheduled and (age is None or age > SILENT_AGENT_HOURS):
            state = "silent"
        else:
            state = "ok"
        out.append({"agent": a["id"], "name": a["name"], "state": state, "done": done, "dead": c["dead"],
                    "queued": c["queued"], "success_rate": round(done / finished, 2) if finished else None,
                    "last_success_h": round(age, 1) if age is not None else None, "open_findings": findings.get(a["id"], 0),
                    "last_error": (a["last_error"] or "")[:160] or None})
    return out


def review(conn, now: dt.datetime | None = None) -> dict:
    """The operations review. Returns a summary for the shift report and keeps the alerts table current."""
    now = now or _now()
    keep: set[str] = set()

    def alert(key, level, msg):
        raise_alert(conn, key, level, "ops_review", msg)
        keep.add(key)

    dupes = cancel_duplicates(conn)
    # dead tasks: one alert per agent+type, and a separate one when the network policy is the cause
    since = (now - dt.timedelta(days=DEAD_WINDOW_DAYS)).replace(microsecond=0).isoformat()
    dead = db.rows(conn, "SELECT agent_id, type, COUNT(*) n, MAX(error) err FROM tasks WHERE status='dead' AND updated_at >= ? "
                         "GROUP BY agent_id, type", (since,))
    for d in dead:
        err = d["err"] or ""
        if "agent proxy" in err or "Host not in allowlist" in err:
            alert(f"blocked:{d['agent_id']}.{d['type']}", "P2",
                  f"{d['agent_id']}.{d['type']} is blocked by the network allowlist ({d['n']} failed); shifts use the Shopify connector capture instead.")
        else:
            alert(f"dead:{d['agent_id']}.{d['type']}", "P1", f"{d['agent_id']}.{d['type']} failed {d['n']} time(s) for good: {err[:120]}")
    # stalled: ready but nobody ran it, or a lease that ran out
    stalled = []
    for t in db.rows(conn, "SELECT id, agent_id, type, status, run_after, lease_until, attempts FROM tasks WHERE status IN ('queued','running')"):
        ref = t["lease_until"] if t["status"] == "running" else t["run_after"]
        age = _age_h(ref, now)
        if age is not None and age > (0 if t["status"] == "running" else STALL_HOURS):
            stalled.append({"id": t["id"], "task": f"{t['agent_id']}.{t['type']}", "status": t["status"], "hours": round(age, 1), "attempts": t["attempts"]})
    if stalled:
        alert("stalled_tasks", "P2", f"{len(stalled)} task(s) waiting over {STALL_HOURS} h: "
              + ", ".join(f"#{s['id']} {s['task']}" for s in stalled[:5]))
    cards = scorecards(conn, now)
    for c in cards:
        if c["state"] == "silent":
            alert(f"silent:{c['agent']}", "P2", f"{c['name']} has a schedule but no success for over {SILENT_AGENT_HOURS} h.")
    # store findings that matter now
    for f in db.rows(conn, "SELECT id, agent_id, kind, subject, severity, detail FROM ops_findings WHERE status='open' AND simulated=0"):
        lvl = FINDING_LEVEL.get(f["severity"])
        if lvl:
            alert(f"finding:{f['agent_id']}:{f['kind']}:{f['subject']}", lvl, f"{f['subject']}: {f['detail']}")
    resolved = resolve_others(conn, "ops_review", keep)
    db.log_activity(conn, "master", "ops_review",
                    f"alerts open={len(keep)} resolved={resolved} duplicates_cancelled={len(dupes)} stalled={len(stalled)}")
    counts = {lvl: 0 for lvl in LEVELS}
    for a in open_alerts(conn):
        counts[a["level"]] += 1
    return {"alerts": counts, "resolved": resolved, "duplicates_cancelled": dupes, "stalled": stalled,
            "agents": {c["agent"]: c["state"] for c in cards},
            "top": [f"{a['level']} {a['message']}" for a in open_alerts(conn, ("P0", "P1"))][:8]}
