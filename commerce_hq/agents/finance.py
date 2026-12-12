"""Agent 09 Financial Intelligence.

Workflows:
  analyze_opportunity   build unit economics for 3 scenarios from recorded evidence (supplier quotes, competitor
                        prices, owner thresholds). Inputs are tagged by basis. Missing inputs -> insufficient_data.
  finance_summary       actual vs. estimated money position (AI spend, real revenue = 0 until a store is live).
"""
from __future__ import annotations

from .. import db, finance_model
from .base import AgentSpec, Context
from .competitor import summary_for

SPEC = AgentSpec(
    id="finance", number=9, name="Financial Intelligence", reports_to="master",
    mission="Judge every product on net contribution under pessimistic, expected and optimistic cases.",
    responsibilities=["Unit economics: landed cost, fees, refunds, CAC, contribution", "Break-even CAC/ROAS and volume",
                      "Scenario and downside analysis", "Track estimates vs actual results", "Monitor AI and software spend"],
    permissions=["write_internal"],
    kpis=["analyses produced", "share with complete inputs", "forecast error once real data exists"],
    limits=["Never approves on price minus supplier cost", "Never invents a missing cost",
            "Labels every input as verified, estimate or assumption"],
)

DEFAULT_THRESHOLDS = {"min_contribution_pct": 0.15, "min_contribution_usd": 8.0, "max_test_budget_usd": 300.0}


def analyze_opportunity(ctx: Context) -> dict:
    ctx.require("opportunity_id")
    oid = int(ctx.payload["opportunity_id"])
    opp = db.one(ctx.conn, "SELECT * FROM opportunities WHERE id=?", (oid,))
    if not opp:
        raise ValueError(f"opportunity {oid} not found")
    quotes = db.rows(ctx.conn, "SELECT * FROM supplier_quotes WHERE opportunity_id=? ORDER BY unit_cost+shipping_cost", (oid,))
    comp = summary_for(ctx.conn, oid)
    inputs: dict = {}
    if opp["estimated_price"]:
        inputs["price"] = {"value": opp["estimated_price"], "basis": "estimate (opportunity record)"}
    elif comp["price_median"]:
        inputs["price"] = {"value": comp["price_median"], "basis": f"median of {comp['observations']} observed competitor prices"}
    else:
        inputs["price"] = {"value": None, "basis": "missing"}
    if quotes:
        q = quotes[0]
        basis = "verified quote" if q["verified"] else "listed supplier price (unverified)"
        inputs["unit_cost"] = {"value": q["unit_cost"], "basis": f"{basis}: {q['supplier']}"}
        inputs["shipping_cost"] = {"value": q["shipping_cost"], "basis": f"{basis}: {q['supplier']}"}
    else:
        inputs["unit_cost"] = {"value": None, "basis": "missing"}
        inputs["shipping_cost"] = {"value": None, "basis": "missing"}
    if opp["est_ad_cost_per_order"] is not None:
        inputs["cac"] = {"value": opp["est_ad_cost_per_order"], "basis": "estimate"}
    if opp["refund_rate_est"] is not None:
        inputs["refund_rate"] = {"value": opp["refund_rate_est"], "basis": "estimate"}
    if opp["customs_rate_est"] is not None:
        inputs["customs_rate"] = {"value": opp["customs_rate_est"], "basis": "estimate"}

    thresholds = db.get_setting(ctx.conn, "financial_limits", DEFAULT_THRESHOLDS)
    res = finance_model.analyze(inputs, thresholds)
    if res["scenarios"]:
        res["test_budget_usd"] = min(thresholds.get("max_test_budget_usd", 300.0),
                                     finance_model.test_budget(res["scenarios"]["expected"]["break_even_cac"]))
    ctx.conn.execute("INSERT INTO financial_analyses(opportunity_id,created_at,inputs,scenarios,missing,verdict) VALUES (?,?,?,?,?,?)",
                     (oid, db.utcnow(), db.jdump(inputs), db.jdump(res["scenarios"]), db.jdump(res["missing"]), res["verdict"]))
    ctx.log("financial_analysis", f"opportunity #{oid}: {res['verdict']}" + (f"; missing {', '.join(res['missing'])}" if res["missing"] else ""))
    return {"opportunity_id": oid, "verdict": res["verdict"], "missing": res["missing"],
            "expected": res["scenarios"].get("expected")}


def finance_summary(ctx: Context) -> dict:
    from .. import ai_gateway
    return {"revenue_actual": 0.0, "note": "No live store: all revenue figures are zero (not simulated).",
            "ai_spend": ai_gateway.spend(ctx.conn)}


SPEC.handlers = {"analyze_opportunity": analyze_opportunity, "finance_summary": finance_summary}
SPEC.inputs = {"analyze_opportunity": ["opportunity_id"], "finance_summary": []}
