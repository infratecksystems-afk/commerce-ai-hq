"""AI gateway: the only path from an agent to an AI model.

Responsibilities: model routing by task level, budgets (daily/monthly USD and per-task call caps),
caching of identical requests, a cost ledger (ai_usage), and a hard OFF switch.
AI is OFF by default (ai_policy.enabled=false): the Phase-1 agents are deterministic and need no model.
Prices: Anthropic published table, cached 2026-11-03 (USD per 1M tokens).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import os
from dataclasses import dataclass

from . import db, policy

DEFAULT_AI_POLICY = {
    "enabled": False,
    "budgets": {"daily_usd": 1.0, "monthly_usd": 20.0, "max_calls_per_task_type_per_day": 20},
    "levels": {
        "1": None,                          # deterministic code, $0
        "2": "claude-haiku-5-5",            # routine classification / extraction
        "3": "claude-sonnet-5-5",           # analysis, drafting
        "4": "claude-opus-5-5",             # strategy and important decisions
    },
    "models": {
        "claude-haiku-5-5": {"provider": "anthropic", "usd_in": 0.10, "usd_out": 0.50},
        "claude-sonnet-5-5": {"provider": "anthropic", "usd_in": 2.00, "usd_out": 10.00},
        "claude-opus-5-5": {"provider": "anthropic", "usd_in": 4.00, "usd_out": 20.00},
    },
    "fallback_order": ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"],
}


class AIBlocked(Exception):
    pass


@dataclass
class AIResult:
    text: str
    model: str
    input_tokens: int
    output_tokens: int
    usd: float | None
    cached: bool


def ai_policy(conn) -> dict:
    return db.get_setting(conn, "ai_policy", DEFAULT_AI_POLICY)


def cost(pol: dict, model: str, tin: int, tout: int) -> float | None:
    m = pol["models"].get(model)
    if not m:
        return None
    return round(tin / 1e6 * m["usd_in"] + tout / 1e6 * m["usd_out"], 6)


def spend(conn) -> dict:
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    month = today[:7]
    d = db.one(conn, "SELECT COALESCE(SUM(usd),0) usd, COUNT(*) n FROM ai_usage WHERE status='ok' AND cached=0 AND substr(ts,1,10)=?", (today,))
    m = db.one(conn, "SELECT COALESCE(SUM(usd),0) usd, COUNT(*) n FROM ai_usage WHERE status='ok' AND cached=0 AND substr(ts,1,7)=?", (month,))
    return {"day_usd": round(d["usd"], 4), "day_calls": d["n"], "month_usd": round(m["usd"], 4), "month_calls": m["n"]}


def allow(conn, task_type: str, level: int) -> tuple[bool, str, str | None]:
    pol = ai_policy(conn)
    model = pol["levels"].get(str(level))
    if model is None:
        return True, "level 1: no AI needed", None
    if not pol.get("enabled"):
        return False, "AI is disabled by the owner (ai_policy.enabled=false)", model
    v = policy.check(conn, "ai_call")
    if not v.allowed:
        return False, v.reason, model
    s = spend(conn)
    b = pol["budgets"]
    if s["day_usd"] >= b["daily_usd"]:
        return False, f"daily AI budget reached (${s['day_usd']} of ${b['daily_usd']})", model
    if s["month_usd"] >= b["monthly_usd"]:
        return False, f"monthly AI budget reached (${s['month_usd']} of ${b['monthly_usd']})", model
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    n = conn.execute("SELECT COUNT(*) FROM ai_usage WHERE task_type=? AND substr(ts,1,10)=? AND cached=0",
                     (task_type, today)).fetchone()[0]
    if n >= b["max_calls_per_task_type_per_day"]:
        return False, f"'{task_type}' already called AI {n} times today (cap {b['max_calls_per_task_type_per_day']})", model
    return True, "ok", model


def _anthropic_call(model: str, system: str, prompt: str, max_tokens: int) -> tuple[str, int, int]:
    import anthropic  # imported lazily: AI is optional

    client = anthropic.Anthropic()
    resp = client.beta.messages.create(
        model=model, max_tokens=max_tokens, system=system,
        messages=[{"role": "user", "content": prompt}],
        betas=["server-side-fallback-2026-07-01"], fallbacks="default",
    )
    if resp.stop_reason == "refusal":
        raise AIBlocked("model declined the request (refusal)")
    text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
    return text, resp.usage.input_tokens, resp.usage.output_tokens


def complete(conn, *, agent_id: str, task_type: str, level: int, system: str, prompt: str,
             max_tokens: int = 4000, transport=None) -> AIResult:
    """Run one model call through budgets, cache and ledger. `transport` is injectable for tests."""
    pol = ai_policy(conn)
    model = pol["levels"].get(str(level))
    if model is None:
        raise AIBlocked("level 1 tasks must not call AI")
    if not pol.get("enabled") or not policy.check(conn, "ai_call").allowed:
        raise AIBlocked("AI is disabled or blocked by policy")
    key = hashlib.sha256(f"{model}\n{system}\n{prompt}".encode()).hexdigest()
    hit = db.one(conn, "SELECT response FROM ai_cache WHERE key=?", (key,))   # a cached answer is free
    if not hit:
        ok, reason, _ = allow(conn, task_type, level)
        if not ok:
            db.log_activity(conn, agent_id, "ai_blocked", f"{task_type}: {reason}", level="warning")
            raise AIBlocked(reason)
    if hit:
        conn.execute("INSERT INTO ai_usage(ts,agent_id,task_type,model,input_tokens,output_tokens,usd,cached,status) "
                     "VALUES (?,?,?,?,0,0,0,1,'ok')", (db.utcnow(), agent_id, task_type, model))
        return AIResult(hit["response"], model, 0, 0, 0.0, True)
    if transport is None:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise AIBlocked("no Anthropic credential configured in the worker environment")
        transport = _anthropic_call
    try:
        text, tin, tout = transport(model, system, prompt, max_tokens)
    except Exception as e:  # noqa: BLE001 - recorded, then re-raised for the queue's retry logic
        conn.execute("INSERT INTO ai_usage(ts,agent_id,task_type,model,input_tokens,output_tokens,usd,cached,status) "
                     "VALUES (?,?,?,?,0,0,NULL,0,?)", (db.utcnow(), agent_id, task_type, model, f"error: {e}"[:200]))
        raise
    usd = cost(pol, model, tin, tout)
    conn.execute("INSERT INTO ai_usage(ts,agent_id,task_type,model,input_tokens,output_tokens,usd,cached,status) "
                 "VALUES (?,?,?,?,?,?,?,0,'ok')", (db.utcnow(), agent_id, task_type, model, tin, tout, usd))
    conn.execute("INSERT OR REPLACE INTO ai_cache(key,response,created_at) VALUES (?,?,?)", (key, text, db.utcnow()))
    return AIResult(text, model, tin, tout, usd, False)
