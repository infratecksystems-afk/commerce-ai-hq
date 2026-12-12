"""Agent 01 Master AI Agent: supervises the organization.

Workflows:
  dispatch_schedule   enqueue scheduled jobs that are due (idempotent per time slot: no duplicate runs).
  advance_pipeline    move opportunities through the pipeline: anything discovered or with new evidence gets an
                      evaluation; nothing is evaluated twice in one day.
  health_check        queue health, dead letters, stale workers, failing agents -> alerts.
  executive_report    the daily report built only from recorded data.
"""
from __future__ import annotations

import datetime as dt

from .. import ai_gateway, db, policy, taskqueue
from .base import AgentSpec, Context

SPEC = AgentSpec(
    id="master", number=1, name="Master AI Agent", reports_to=None,
    mission="Supervise all agents, keep the pipeline moving, prevent duplicate work and report to the owner.",
    responsibilities=["Dispatch scheduled work", "Advance opportunities through the pipeline", "Prevent duplicate actions",
                      "Monitor system health, errors and costs", "Produce the daily executive report"],
    permissions=["write_internal"],
    kpis=["scheduled jobs dispatched on time", "dead-letter tasks open", "report delivered daily"],
    limits=["Cannot change owner settings, limits or mode", "Cannot create new agents (proposals only)",
            "Delegation depth and fan-out are capped by the queue"],
)


def _slot(every_minutes: int, now: dt.datetime) -> str:
    epoch_min = int(now.timestamp() // 60)
    return str(epoch_min - epoch_min % every_minutes)


def dispatch_schedule(ctx: Context) -> dict:
    now = dt.datetime.now(dt.timezone.utc)
    enq = []
    for job in db.rows(ctx.conn, "SELECT * FROM schedule WHERE enabled=1"):
        if job["job"] == "master_dispatch":
            continue
        last = job["last_enqueued_at"]
        if last and (now - dt.datetime.fromisoformat(last)).total_seconds() < job["every_minutes"] * 60 - 30:
            continue
        tid, created = taskqueue.enqueue(ctx.conn, agent_id=job["agent_id"], type=job["task_type"], payload={},
                                         created_by="master", idempotency_key=f"sched:{job['job']}:{_slot(job['every_minutes'], now)}")
        ctx.conn.execute("UPDATE schedule SET last_enqueued_at=? WHERE job=?", (db.utcnow(), job["job"]))
        if created:
            enq.append(job["job"])
    if enq:
        ctx.log("schedule_dispatched", ", ".join(enq))
    return {"enqueued": enq}


def advance_pipeline(ctx: Context) -> dict:
    today = db.utcnow()[:10]
    todo = db.rows(ctx.conn, """
        SELECT o.id FROM opportunities o
        WHERE o.status IN ('discovered','researching','scored') AND o.simulated=0
          AND (NOT EXISTS (SELECT 1 FROM decisions d WHERE d.opportunity_id=o.id)
               OR EXISTS (SELECT 1 FROM evidence e WHERE e.opportunity_id=o.id AND e.observed_at >
                          (SELECT MAX(created_at) FROM decisions d2 WHERE d2.opportunity_id=o.id))
               OR EXISTS (SELECT 1 FROM supplier_quotes q WHERE q.opportunity_id=o.id AND q.observed_at >
                          (SELECT MAX(created_at) FROM decisions d3 WHERE d3.opportunity_id=o.id)))
        ORDER BY o.id LIMIT 20""")
    for o in todo:
        fin = ctx.delegate("finance", "analyze_opportunity", {"opportunity_id": o["id"]}, key=f"fin:{o['id']}:{today}")
        ctx.delegate("decision", "evaluate_opportunity", {"opportunity_id": o["id"]}, key=f"eval:{o['id']}:{today}",
                     depends_on=[fin])
    if todo:
        ctx.log("pipeline_advanced", f"{len(todo)} opportunities sent to finance + decision")
    return {"advanced": [o["id"] for o in todo]}


def health_snapshot(conn) -> dict:
    q = taskqueue.stats(conn)
    now = dt.datetime.now(dt.timezone.utc)
    workers = db.rows(conn, "SELECT * FROM worker_heartbeats")
    for w in workers:
        age = (now - dt.datetime.fromisoformat(w["last_beat"])).total_seconds()
        w["stale"] = age > 30 * 60
        w["age_s"] = int(age)
    errors_24h = conn.execute("SELECT COUNT(*) FROM activity WHERE level IN ('error','security') AND ts > ?",
                              ((now - dt.timedelta(hours=24)).isoformat(),)).fetchone()[0]
    failing = db.rows(conn, "SELECT id, last_error FROM agents WHERE status='error'")
    alerts = []
    if q["dead"]:
        alerts.append(f"{q['dead']} task(s) in the dead-letter queue")
    if any(w["stale"] for w in workers):
        alerts.append("a worker has not reported for over 30 minutes")
    if not workers:
        alerts.append("no worker has ever reported: the system is not running continuously yet")
    if failing:
        alerts.append("agents in error: " + ", ".join(a["id"] for a in failing))
    if policy.emergency_stopped(conn):
        alerts.append("EMERGENCY STOP is active")
    status = "ok" if not alerts else ("critical" if policy.emergency_stopped(conn) or q["dead"] > 5 else "degraded")
    return {"status": status, "queue": q, "workers": workers, "errors_24h": errors_24h, "alerts": alerts,
            "mode": policy.current_mode(conn), "emergency_stop": policy.emergency_stopped(conn)}


def health_check(ctx: Context) -> dict:
    h = health_snapshot(ctx.conn)
    if h["alerts"]:
        ctx.log("health_alerts", "; ".join(h["alerts"]), level="warning")
    return h


def build_report(conn) -> dict:
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=24)).isoformat()
    acts = db.rows(conn, "SELECT agent_id, action, COUNT(*) n FROM activity WHERE ts > ? GROUP BY agent_id, action ORDER BY n DESC", (since,))
    return {
        "generated_at": db.utcnow(),
        "mode": policy.current_mode(conn),
        "accomplished": acts,
        "new_opportunities": db.rows(conn, "SELECT code, product_name, category, status FROM opportunities WHERE created_at > ?", (since,)),
        "top_ranked": db.rows(conn, "SELECT code, product_name, score, confidence, recommended_action FROM opportunities "
                                    "WHERE score IS NOT NULL ORDER BY score DESC LIMIT 5"),
        "decisions": db.rows(conn, "SELECT id, opportunity_id, decision, confidence, verification_status FROM decisions WHERE created_at > ?", (since,)),
        "competitor_price_changes": db.rows(conn, "SELECT detail FROM activity WHERE action='competitor_price_change' AND ts > ?", (since,)),
        "failed_tasks": db.rows(conn, "SELECT id, agent_id, type, error FROM tasks WHERE status='dead' AND updated_at > ?", (since,)),
        "ai_spend": ai_gateway.spend(conn),
        "pending_approvals": db.rows(conn, "SELECT id, action_class, summary FROM approvals WHERE status='pending'"),
        "health": health_snapshot(conn),
        "blockers": db.rows(conn, "SELECT integration, capability, notes FROM integrations WHERE status='blocked'"),
    }


def executive_report(ctx: Context) -> dict:
    r = build_report(ctx.conn)
    ctx.log("executive_report", f"{len(r['new_opportunities'])} new opportunities, {len(r['decisions'])} decisions, "
                                f"{len(r['failed_tasks'])} failed tasks")
    return r


SPEC.handlers = {"dispatch_schedule": dispatch_schedule, "advance_pipeline": advance_pipeline,
                 "health_check": health_check, "executive_report": executive_report}
SPEC.inputs = {k: [] for k in SPEC.handlers}
