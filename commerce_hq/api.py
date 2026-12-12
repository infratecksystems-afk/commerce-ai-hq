"""Command Center API + dashboard server.

Read endpoints are open on the bind address (bind to localhost or put behind auth when deployed).
Write endpoints need the owner token (COMMERCE_HQ_OWNER_TOKEN) sent as `Authorization: Bearer <token>`.
If no token is configured, writes are accepted only from localhost.
Owner-only settings (mode, limits, weights, emergency stop) can only change here, never from an agent.
"""
from __future__ import annotations

import hmac
import os
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import ai_gateway, db, launch, policy, store_state, taskqueue
from .agents import PLANNED, REGISTRY
from .agents.master import build_report, health_snapshot

DASH = Path(__file__).with_name("dashboard")
app = FastAPI(title="Commerce AI HQ", version="0.2.0")
app.mount("/static", StaticFiles(directory=DASH), name="static")
_conn = None


def conn():
    global _conn
    if _conn is None:
        _conn = db.connect()
        db.init(_conn)
    return _conn


def owner(request: Request):
    token = os.environ.get("COMMERCE_HQ_OWNER_TOKEN")
    if token:
        got = request.headers.get("authorization", "").removeprefix("Bearer ").strip()
        if not hmac.compare_digest(got, token):
            raise HTTPException(401, "owner token required")
    elif request.client is None or request.client.host not in ("127.0.0.1", "::1", "testclient"):
        raise HTTPException(403, "no owner token configured: writes only from localhost")
    return "owner"


@app.get("/")
def index():
    return FileResponse(DASH / "index.html")


@app.get("/api/overview")
def overview():
    c = conn()
    h = health_snapshot(c)
    snap, m = store_state.latest(c), store_state.money(c)
    lr = launch.checklist(c)
    return {
        "mode": h["mode"], "emergency_stop": h["emergency_stop"], "health": h["status"], "alerts": h["alerts"],
        "revenue_actual": m["revenue"], "orders_total": m["orders_total"], "orders_today": m["orders_today"],
        "money_note": (f"From the live store, read {snap['fetched_at']} ({snap['source']}). The store cannot take orders yet, so these are real zeros."
                       if snap and not m["orders_total"] else
                       f"From the live store, read {snap['fetched_at']} ({snap['source']})." if snap else "Store not read yet."),
        "store": {"name": snap["shop"].get("name"), "domain": snap["store"], "plan": (snap["shop"].get("plan") or {}).get("publicDisplayName"),
                  "fetched_at": snap["fetched_at"], "age_hours": snap["age_hours"], "source": snap["source"]} if snap else None,
        "active_products": c.execute("SELECT COUNT(*) FROM store_products WHERE status='ACTIVE' AND simulated=0").fetchone()[0],
        "launch": {"ready": lr["ready"], "counts": lr["counts"]},
        "open_findings": {r["severity"]: r["n"] for r in db.rows(c, "SELECT severity, COUNT(*) n FROM ops_findings WHERE status='open' GROUP BY severity")},
        "opportunities": c.execute("SELECT COUNT(*) FROM opportunities WHERE simulated=0").fetchone()[0],
        "suppliers_quoted": c.execute("SELECT COUNT(DISTINCT supplier) FROM supplier_quotes").fetchone()[0],
        "ai_spend": ai_gateway.spend(c),
        "pending_approvals": c.execute("SELECT COUNT(*) FROM approvals WHERE status='pending'").fetchone()[0],
        "operational_agents": len(REGISTRY), "planned_agents": len(PLANNED),
        "queue": h["queue"],
        "recent_decisions": db.rows(c, "SELECT d.id, o.code, o.product_name, d.decision, d.confidence, d.verification_status, d.created_at "
                                       "FROM decisions d LEFT JOIN opportunities o ON o.id=d.opportunity_id ORDER BY d.id DESC LIMIT 5"),
    }


@app.get("/api/agents")
def agents():
    c = conn()
    state = {a["id"]: a for a in db.rows(c, "SELECT * FROM agents")}
    pending = {r["agent_id"]: r["n"] for r in db.rows(c, "SELECT agent_id, COUNT(*) n FROM tasks WHERE status IN ('queued','running') GROUP BY agent_id")}
    out = []
    for s in REGISTRY.values():
        st = state.get(s.id, {})
        model = ai_gateway.ai_policy(c)["levels"].get(str(s.model_level))
        out.append({"id": s.id, "number": s.number, "name": s.name, "reports_to": s.reports_to, "mission": s.mission,
                    "responsibilities": s.responsibilities, "permissions": s.permissions, "kpis": s.kpis, "limits": s.limits,
                    "workflows": {k: s.inputs.get(k, []) for k in s.handlers}, "model": model or "none (deterministic code, $0)",
                    "enabled": bool(st.get("enabled", 1)), "status": st.get("status"), "current_activity": st.get("current_activity"),
                    "last_success_at": st.get("last_success_at"), "last_error": st.get("last_error"),
                    "tasks_completed": st.get("tasks_completed", 0), "tasks_failed": st.get("tasks_failed", 0),
                    "pending_tasks": pending.get(s.id, 0)})
    return {"operational": sorted(out, key=lambda a: a["number"]),
            "planned": [{"number": n, "name": name, "status": "planned", "note": note} for n, name, note in PLANNED]}


@app.get("/api/market")
def market():
    c = conn()
    latest = db.rows(c, """SELECT t.* FROM trend_scores t JOIN (SELECT topic, MAX(id) mid FROM trend_scores GROUP BY topic) l
                           ON t.id=l.mid ORDER BY t.trend_score DESC""")
    for r in latest:
        r["metrics"] = db.jload(r["metrics"], {})
        r["series"] = db.rows(c, "SELECT period, value FROM signals WHERE topic=? AND source=? ORDER BY period", (r["topic"], r["source"]))
    return {"trends": latest, "watchlist": db.rows(c, "SELECT topic, category, wiki_article, active FROM watchlist ORDER BY category, topic")}


@app.get("/api/opportunities")
def opportunities():
    c = conn()
    rows = db.rows(c, "SELECT * FROM opportunities ORDER BY COALESCE(score,-1) DESC, id DESC")
    for r in rows:
        r["risk_flags"] = db.jload(r["risk_flags"], {})
    return rows


@app.get("/api/opportunities/{oid}")
def opportunity(oid: int):
    c = conn()
    o = db.one(c, "SELECT * FROM opportunities WHERE id=?", (oid,))
    if not o:
        raise HTTPException(404)
    o["risk_flags"] = db.jload(o["risk_flags"], {})
    fa = db.one(c, "SELECT * FROM financial_analyses WHERE opportunity_id=? ORDER BY id DESC LIMIT 1", (oid,))
    if fa:
        for k in ("inputs", "scenarios", "missing"):
            fa[k] = db.jload(fa[k])
    sc = db.one(c, "SELECT * FROM scores WHERE opportunity_id=? ORDER BY id DESC LIMIT 1", (oid,))
    if sc:
        for k in ("components", "weights", "gates"):
            sc[k] = db.jload(sc[k])
    from .agents.product_discovery import missing_fields
    return {"opportunity": o, "evidence": db.rows(c, "SELECT * FROM evidence WHERE opportunity_id=? ORDER BY id", (oid,)),
            "supplier_quotes": db.rows(c, "SELECT * FROM supplier_quotes WHERE opportunity_id=?", (oid,)),
            "competitors": db.rows(c, "SELECT co.*, c.domain FROM competitor_observations co JOIN competitors c ON c.id=co.competitor_id WHERE opportunity_id=? ORDER BY co.id DESC", (oid,)),
            "finance": fa, "score": sc, "missing": missing_fields(c, oid),
            "decisions": db.rows(c, "SELECT * FROM decisions WHERE opportunity_id=? ORDER BY id DESC", (oid,))}


@app.get("/api/competitors")
def competitors():
    c = conn()
    return db.rows(c, """SELECT c.domain, c.first_seen, COUNT(o.id) observations, MIN(o.price) min_price, MAX(o.price) max_price,
                         MAX(o.observed_at) last_seen FROM competitors c LEFT JOIN competitor_observations o ON o.competitor_id=c.id
                         GROUP BY c.id ORDER BY last_seen DESC""")


@app.get("/api/decisions")
def decisions():
    rows = db.rows(conn(), "SELECT d.*, o.code, o.product_name FROM decisions d LEFT JOIN opportunities o ON o.id=d.opportunity_id ORDER BY d.id DESC LIMIT 200")
    for r in rows:
        r["evidence"], r["alternatives"] = db.jload(r["evidence"]), db.jload(r["alternatives"])
    return rows


@app.get("/api/activity")
def activity(limit: int = 200):
    return db.rows(conn(), "SELECT * FROM activity ORDER BY id DESC LIMIT ?", (min(limit, 1000),))


@app.get("/api/tasks")
def tasks(status: str | None = None, limit: int = 200):
    sql, params = "SELECT id,type,agent_id,status,priority,attempts,max_attempts,error,created_by,created_at,updated_at FROM tasks", []
    if status:
        sql += " WHERE status=?"
        params.append(status)
    sql += " ORDER BY id DESC LIMIT ?"
    params.append(min(limit, 1000))
    return db.rows(conn(), sql, params)


@app.get("/api/integrations")
def integrations():
    return db.rows(conn(), "SELECT * FROM integrations ORDER BY integration, capability")


@app.get("/api/shopify")
def shopify_view():
    c = conn()
    snap = store_state.latest(c)
    real = [{"name": f"{snap['shop'].get('name')} ({snap['store']})", "type": "live", "status": f"connected, read {snap['fetched_at']} via {snap['source']}"}] if snap else []
    return {"stores": real + [{"name": "Simulated store", "type": "simulated", "status": "active (SIMULATED)"}],
            "products": db.rows(c, "SELECT gid, title, status, price, opportunity_id, updated_at FROM sim_products ORDER BY id DESC"),
            "changes": db.rows(c, "SELECT * FROM catalog_changes ORDER BY id DESC LIMIT 50"),
            "capabilities": db.rows(c, "SELECT * FROM integrations WHERE integration LIKE 'shopify%'")}


@app.get("/api/store")
def store_view():
    c = conn()
    snap = store_state.latest(c)
    return {"snapshot": snap, "products": store_state.products(c, snap["store"]) if snap else [],
            "orders": store_state.orders(c, snap["store"]) if snap else [], "money": store_state.money(c),
            "costs": db.rows(c, "SELECT * FROM product_costs ORDER BY sku")}


@app.get("/api/operations")
def operations_view():
    c = conn()
    return {"findings": db.rows(c, "SELECT * FROM ops_findings WHERE status='open' ORDER BY CASE severity WHEN 'critical' THEN 0 "
                                   "WHEN 'high' THEN 1 WHEN 'medium' THEN 2 WHEN 'low' THEN 3 ELSE 4 END, agent_id, subject"),
            "resolved": db.rows(c, "SELECT * FROM ops_findings WHERE status='resolved' ORDER BY resolved_at DESC LIMIT 50"),
            "pricing": (db.jload((db.one(c, "SELECT result FROM tasks WHERE agent_id='pricing' AND type='check_prices' AND status='done' ORDER BY id DESC LIMIT 1") or {}).get("result"), {}) or {}),
            "support_drafts": db.rows(c, "SELECT * FROM support_drafts ORDER BY id DESC LIMIT 50")}


@app.get("/api/launch")
def launch_view():
    c = conn()
    return {**launch.checklist(c), "pending_approvals": db.rows(c, "SELECT * FROM approvals WHERE status='pending' ORDER BY id")}


@app.get("/api/finance")
def finance_view():
    c = conn()
    m = store_state.money(c)
    return {"actual": {"revenue": m["revenue"], "product_costs": None, "shipping": None, "advertising": 0.0, "refunds": m["refunded_orders_value"],
                       "note": (f"Revenue and refunds come from {m['orders_total']} synced store orders. Product and shipping costs are not tracked per order "
                                "until a supplier is connected (shown as —). No ad spend has been approved, so advertising is a real $0.")},
            "ai_spend": ai_gateway.spend(c),
            "ai_usage": db.rows(c, "SELECT * FROM ai_usage ORDER BY id DESC LIMIT 50"),
            "analyses": db.rows(c, "SELECT f.opportunity_id, o.code, o.product_name, f.verdict, f.created_at FROM financial_analyses f "
                                   "JOIN opportunities o ON o.id=f.opportunity_id ORDER BY f.id DESC LIMIT 50")}


@app.get("/api/health")
def health():
    c = conn()
    return {**health_snapshot(c), "dead_letters": db.rows(c, "SELECT id, agent_id, type, error, updated_at FROM tasks WHERE status='dead' ORDER BY id DESC LIMIT 20"),
            "schedule": db.rows(c, "SELECT * FROM schedule ORDER BY every_minutes")}


@app.get("/api/report")
def report():
    return build_report(conn())


@app.get("/api/settings")
def settings():
    return {r["key"]: {"value": db.jload(r["value"]), "updated_at": r["updated_at"], "updated_by": r["updated_by"]}
            for r in db.rows(conn(), "SELECT * FROM settings ORDER BY key")}


@app.get("/api/approvals")
def approvals():
    return db.rows(conn(), "SELECT * FROM approvals ORDER BY id DESC LIMIT 100")


# ---- owner writes ---------------------------------------------------------------------------

class ModeIn(BaseModel):
    mode: str


class StopIn(BaseModel):
    active: bool
    reason: str = ""


class SettingIn(BaseModel):
    value: object


class DecisionIn(BaseModel):
    approve: bool
    note: str = ""


class TaskIn(BaseModel):
    agent_id: str
    type: str
    payload: dict = {}


class OwnerStepIn(BaseModel):
    key: str


class AgentToggleIn(BaseModel):
    enabled: bool


@app.post("/api/control/mode")
def set_mode(body: ModeIn, who=Depends(owner)):
    if body.mode not in policy.MODES:
        raise HTTPException(400, f"mode must be one of {policy.MODES}")
    c = conn()
    if body.mode == "autopilot" and not db.get_setting(c, "commercial_launch_authorized", False):
        raise HTTPException(409, "autopilot requires commercial launch authorization first")
    db.set_setting(c, "mode", body.mode, who)
    db.log_activity(c, "owner", "mode_changed", body.mode, level="security")
    return {"mode": body.mode}


@app.post("/api/control/emergency-stop")
def emergency_stop(body: StopIn, who=Depends(owner)):
    c = conn()
    db.set_setting(c, "emergency_stop", body.active, who)
    db.log_activity(c, "owner", "emergency_stop_on" if body.active else "emergency_stop_off", body.reason, level="security")
    return {"emergency_stop": body.active}


@app.put("/api/settings/{key}")
def put_setting(key: str, body: SettingIn, who=Depends(owner)):
    if key in ("mode", "emergency_stop"):
        raise HTTPException(400, "use the control endpoints for mode and emergency stop")
    c = conn()
    db.set_setting(c, key, body.value, who)
    db.log_activity(c, "owner", "setting_changed", key, level="security")
    return {"key": key}


@app.post("/api/agents/{agent_id}/enabled")
def toggle_agent(agent_id: str, body: AgentToggleIn, who=Depends(owner)):
    c = conn()
    if agent_id not in REGISTRY:
        raise HTTPException(404)
    c.execute("UPDATE agents SET enabled=?, status=? WHERE id=?", (int(body.enabled), "idle" if body.enabled else "disabled", agent_id))
    db.log_activity(c, "owner", "agent_enabled" if body.enabled else "agent_disabled", agent_id, level="security")
    return {"agent": agent_id, "enabled": body.enabled}


@app.post("/api/approvals/{aid}")
def decide_approval(aid: int, body: DecisionIn, who=Depends(owner)):
    c = conn()
    ap = db.one(c, "SELECT status FROM approvals WHERE id=?", (aid,))
    if not ap or ap["status"] != "pending":
        raise HTTPException(409, "approval is not pending")
    st = "approved" if body.approve else "rejected"
    c.execute("UPDATE approvals SET status=?, decided_at=?, decided_by=?, note=? WHERE id=?", (st, db.utcnow(), who, body.note, aid))
    db.log_activity(c, "owner", f"approval_{st}", f"#{aid} {body.note}", level="security")
    return {"id": aid, "status": st}


@app.post("/api/launch/confirm")
def confirm_step(body: OwnerStepIn, who=Depends(owner)):
    try:
        launch.confirm_owner_step(conn(), body.key, who)
    except KeyError:
        raise HTTPException(400, f"unknown step; one of {sorted(launch.OWNER_STEPS)}")
    return {"confirmed": body.key}


@app.post("/api/tasks")
def create_task(body: TaskIn, who=Depends(owner)):
    spec = REGISTRY.get(body.agent_id)
    if not spec or body.type not in spec.handlers:
        raise HTTPException(400, "unknown agent or workflow")
    tid, created = taskqueue.enqueue(conn(), agent_id=body.agent_id, type=body.type, payload=body.payload, created_by=who)
    return {"task_id": tid, "created": created}


@app.post("/api/tasks/{tid}/retry")
def retry(tid: int, who=Depends(owner)):
    taskqueue.retry_dead(conn(), tid)
    return {"task_id": tid}
