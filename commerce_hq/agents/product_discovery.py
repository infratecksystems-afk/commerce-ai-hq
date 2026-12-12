"""Agent 05 Product Discovery.

Workflows:
  discover_from_trend   turn a demand signal into an opportunity record (status 'discovered') with the
                        evidence it has and an explicit list of what is still missing.
  add_candidate         register a candidate found by research, with at least one source link.
  add_evidence          attach a sourced fact/estimate/hypothesis to an opportunity.
  add_supplier_quote    record a supplier price quote (with link) for an opportunity.
"""
from __future__ import annotations

from .. import db
from .base import AgentSpec, Context, TaskInputError

SPEC = AgentSpec(
    id="product_discovery", number=5, name="Product Discovery", reports_to="master",
    mission="Turn market signals into concrete, evidenced product opportunities across any category.",
    responsibilities=["Create opportunity records from demand signals and research", "Attach evidence with provenance",
                      "List missing information explicitly", "Record supplier alternatives and costs"],
    permissions=["write_internal"],
    kpis=["opportunities created", "share with complete evidence", "share later rejected for missing data"],
    limits=["No opportunity without at least one source", "Never fills a missing value with a guess",
            "Does not restrict research to a predefined niche"],
)

EVIDENCE_KINDS = ("verified_fact", "estimate", "hypothesis", "missing")
OPPORTUNITY_FIELDS = ("demand", "customer_problem", "competitor_price", "supplier_cost", "shipping", "refund_risk",
                      "safety", "legal", "ip", "authenticity")


def _code(conn) -> str:
    n = conn.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0] + 1
    return f"OPP-{n:04d}"


def _create(ctx: Context, name, category, **kw) -> int:
    existing = db.one(ctx.conn, "SELECT id FROM opportunities WHERE lower(product_name)=lower(?)", (name,))
    if existing:
        return existing["id"]
    now = db.utcnow()
    cur = ctx.conn.execute(
        "INSERT INTO opportunities(code,product_name,category,description,customer_problem,target_customer,status,"
        "estimated_price,discovered_by,created_at,updated_at,risk_flags) VALUES (?,?,?,?,?,?,'discovered',?,?,?,?,?)",
        (_code(ctx.conn), name, category, kw.get("description"), kw.get("customer_problem"), kw.get("target_customer"),
         kw.get("estimated_price"), ctx.spec.id, now, now, db.jdump({})))
    return cur.lastrowid


def _evidence(ctx, opp_id, field, kind, claim, value=None, source_url=None):
    if kind not in EVIDENCE_KINDS:
        raise TaskInputError(f"evidence kind must be one of {EVIDENCE_KINDS}")
    if kind in ("verified_fact", "estimate") and not source_url:
        raise TaskInputError("facts and estimates need a source_url")
    ctx.conn.execute("INSERT INTO evidence(opportunity_id,field,kind,claim,value,source_url,observed_at,agent_id) "
                     "VALUES (?,?,?,?,?,?,?,?)", (opp_id, field, kind, claim, value, source_url, db.utcnow(), ctx.spec.id))


def missing_fields(conn, opp_id) -> list[str]:
    have = {r["field"] for r in db.rows(conn, "SELECT DISTINCT field FROM evidence WHERE opportunity_id=? AND kind!='missing'", (opp_id,))}
    if conn.execute("SELECT COUNT(*) FROM supplier_quotes WHERE opportunity_id=?", (opp_id,)).fetchone()[0]:
        have |= {"supplier_cost", "shipping"}
    if conn.execute("SELECT COUNT(*) FROM competitor_observations WHERE opportunity_id=? AND price IS NOT NULL", (opp_id,)).fetchone()[0]:
        have.add("competitor_price")
    return [f for f in OPPORTUNITY_FIELDS if f not in have]


def discover_from_trend(ctx: Context) -> dict:
    ctx.require("topic", "category")
    topic = ctx.payload["topic"]
    ts = db.one(ctx.conn, "SELECT * FROM trend_scores WHERE topic=? ORDER BY id DESC LIMIT 1", (topic,))
    if not ts:
        raise TaskInputError(f"no trend analysis exists for '{topic}'")
    src = db.one(ctx.conn, "SELECT source_url FROM signals WHERE topic=? ORDER BY period DESC LIMIT 1", (topic,))
    opp_id = _create(ctx, topic, ctx.payload["category"],
                     description=f"Demand-led candidate from {ts['source']} ({ts['classification']}).")
    m = db.jload(ts["metrics"], {})
    _evidence(ctx, opp_id, "demand", "estimate",
              f"Public interest proxy ({ts['source']}): class={ts['classification']}, trend score {ts['trend_score']}, "
              f"yoy={m.get('yoy_growth')}, momentum={m.get('momentum')}. Proxy only, not sales.",
              ts["trend_score"], src["source_url"] if src else None)
    miss = missing_fields(ctx.conn, opp_id)
    ctx.log("opportunity_discovered", f"{topic} (#{opp_id}); missing: {', '.join(miss)}")
    return {"opportunity_id": opp_id, "missing": miss}


def add_candidate(ctx: Context) -> dict:
    ctx.require("product_name", "category", "source_url", "claim")
    p = ctx.payload
    opp_id = _create(ctx, p["product_name"], p["category"], description=p.get("description"),
                     customer_problem=p.get("customer_problem"), target_customer=p.get("target_customer"),
                     estimated_price=p.get("estimated_price"))
    _evidence(ctx, opp_id, p.get("field", "demand"), p.get("kind", "estimate"), p["claim"], p.get("value"), p["source_url"])
    if p.get("customer_problem"):
        _evidence(ctx, opp_id, "customer_problem", "hypothesis", p["customer_problem"], None, p.get("source_url"))
    ctx.log("candidate_added", f"{p['product_name']} (#{opp_id})")
    return {"opportunity_id": opp_id, "missing": missing_fields(ctx.conn, opp_id)}


def add_evidence(ctx: Context) -> dict:
    ctx.require("opportunity_id", "field", "kind", "claim")
    p = ctx.payload
    _evidence(ctx, int(p["opportunity_id"]), p["field"], p["kind"], p["claim"], p.get("value"), p.get("source_url"))
    if p["field"] in ("safety", "legal", "ip", "authenticity") and p.get("gate_result") in ("pass", "fail"):
        opp = db.one(ctx.conn, "SELECT risk_flags FROM opportunities WHERE id=?", (int(p["opportunity_id"]),))
        flags = db.jload(opp["risk_flags"], {})
        # a 'pass' needs a source; a 'fail' is accepted on any evidence (fail-safe)
        if p["gate_result"] == "pass" and not p.get("source_url"):
            raise TaskInputError("a gate can only be marked pass with a source")
        flags[p["field"]] = p["gate_result"]
        ctx.conn.execute("UPDATE opportunities SET risk_flags=?, updated_at=? WHERE id=?",
                         (db.jdump(flags), db.utcnow(), int(p["opportunity_id"])))
    return {"ok": True, "missing": missing_fields(ctx.conn, int(p["opportunity_id"]))}


def add_supplier_quote(ctx: Context) -> dict:
    ctx.require("opportunity_id", "supplier", "unit_cost", "shipping_cost", "source_url")
    p = ctx.payload
    ctx.conn.execute(
        "INSERT INTO supplier_quotes(opportunity_id,supplier,unit_cost,shipping_cost,ship_days_min,ship_days_max,moq,"
        "rating,source_url,verified,observed_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (int(p["opportunity_id"]), p["supplier"], float(p["unit_cost"]), float(p["shipping_cost"]), p.get("ship_days_min"),
         p.get("ship_days_max"), p.get("moq"), p.get("rating"), p["source_url"], int(bool(p.get("verified"))), db.utcnow()))
    ctx.log("supplier_quote_recorded", f"{p['supplier']} for opportunity #{p['opportunity_id']}")
    return {"ok": True}


SPEC.handlers = {"discover_from_trend": discover_from_trend, "add_candidate": add_candidate,
                 "add_evidence": add_evidence, "add_supplier_quote": add_supplier_quote}
SPEC.inputs = {"discover_from_trend": ["topic", "category"],
               "add_candidate": ["product_name", "category", "source_url", "claim"],
               "add_evidence": ["opportunity_id", "field", "kind", "claim"],
               "add_supplier_quote": ["opportunity_id", "supplier", "unit_cost", "shipping_cost", "source_url"]}
