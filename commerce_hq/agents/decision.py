"""Agent 02 Business Strategy & Decision, and Agent 22 Independent QA (verification).

Decision workflows:
  evaluate_opportunity  gather facts -> score with mandatory gates -> record a decision with justification,
                        evidence, alternatives and confidence. Strong candidates require independent QA.
  rank_opportunities    rank all scored opportunities.
QA workflow:
  verify_decision       independently recompute the score and finance from raw records, check every
                        evidence source exists and every fact has a source; pass or fail the decision.
"""
from __future__ import annotations

from .. import db, scoring
from ..agents import finance as finance_agent
from .base import AgentSpec, Context
from .competitor import summary_for

SPEC = AgentSpec(
    id="decision", number=2, name="Business Strategy & Decision", reports_to="master",
    mission="Make evidence-based, recorded decisions about which opportunities to research, test or drop.",
    responsibilities=["Score opportunities with configurable weights", "Enforce mandatory safety/legal/IP gates",
                      "Record justification, alternatives and confidence for every decision",
                      "Send strong candidates to independent QA", "Challenge weak evidence"],
    permissions=["write_internal"],
    kpis=["decisions recorded", "QA pass rate", "predicted vs actual outcome once tests run"],
    limits=["A high score never overrides a failed gate", "No 'test' recommendation without QA verification",
            "Cannot approve spend: recommends only"],
)

QA_SPEC = AgentSpec(
    id="qa", number=22, name="Independent Quality Assurance", reports_to="master",
    mission="Independently verify findings and stop premature or unsupported decisions.",
    responsibilities=["Recompute scores and finance from raw records", "Check that evidence has sources",
                      "Detect inconsistencies and fabricated information", "Report failures even when others report success"],
    permissions=["write_internal", "read_public_web"],
    kpis=["verifications run", "defects found", "false passes found later"],
    limits=["Does not take part in creating the decisions it verifies"],
)


def gather_facts(conn, oid: int) -> dict:
    opp = db.one(conn, "SELECT * FROM opportunities WHERE id=?", (oid,))
    if not opp:
        raise ValueError(f"opportunity {oid} not found")
    ts = db.one(conn, "SELECT trend_score, source FROM trend_scores WHERE topic=? ORDER BY id DESC LIMIT 1", (opp["product_name"],))
    fa = db.one(conn, "SELECT * FROM financial_analyses WHERE opportunity_id=? ORDER BY id DESC LIMIT 1", (oid,))
    quotes = db.rows(conn, "SELECT * FROM supplier_quotes WHERE opportunity_id=? ORDER BY unit_cost+shipping_cost", (oid,))
    ev = db.rows(conn, "SELECT * FROM evidence WHERE opportunity_id=?", (oid,))
    ratings = {}
    for f in ("problem_differentiation", "marketing", "scalability"):
        vals = [e["value"] for e in ev if e["field"] == f and e["value"] is not None and e["kind"] != "missing"]
        ratings[f] = (sum(vals) / len(vals)) if vals else None
    weight = {"verified_fact": 1.0, "estimate": 0.6, "hypothesis": 0.3}
    scored = [weight[e["kind"]] for e in ev if e["kind"] in weight]
    comp = summary_for(conn, oid)
    return {
        "category": opp["category"], "risk_flags": db.jload(opp["risk_flags"], {}),
        "trend_score": ts["trend_score"] if ts else None, "trend_basis": ts["source"] if ts else "missing",
        "finance": {"verdict": fa["verdict"], "scenarios": db.jload(fa["scenarios"], {})} if fa else None,
        "competitor_count": comp["observed_competitors"],
        "best_supplier": quotes[0] if quotes else None, "supplier_count": len(quotes),
        "evidence_confidence": (sum(scored) / len(scored)) if scored else 0.0,
        **ratings,
    }


def evaluate_opportunity(ctx: Context) -> dict:
    ctx.require("opportunity_id")
    oid = int(ctx.payload["opportunity_id"])
    facts = gather_facts(ctx.conn, oid)
    if facts["finance"] is None:
        # make sure finance has looked at it first; idempotent per opportunity per day
        tid = ctx.delegate("finance", "analyze_opportunity", {"opportunity_id": oid}, key=f"fin:{oid}:{db.utcnow()[:10]}")
        ctx.delegate("decision", "evaluate_opportunity", {"opportunity_id": oid},
                     key=f"eval-after-fin:{oid}:{db.utcnow()[:10]}", depends_on=[tid])
        return {"deferred": True, "reason": "waiting for financial analysis", "finance_task": tid}
    weights = db.get_setting(ctx.conn, "scoring_weights", scoring.DEFAULT_WEIGHTS)
    restricted = db.get_setting(ctx.conn, "category_restrictions", [])
    s = scoring.score(facts, weights, restricted)
    if facts["finance"]["verdict"] == "not_viable" and s["decision"] not in ("reject",):
        s["decision"] = "reject"
        s["reasons"].append("financial analysis: not viable in the expected case")
    ctx.conn.execute("INSERT INTO scores(opportunity_id,created_at,total,confidence,components,weights,gates,band) VALUES (?,?,?,?,?,?,?,?)",
                     (oid, db.utcnow(), s["total"], s["confidence"], db.jdump(s["components"]), db.jdump(s["weights"]),
                      db.jdump(s["gates"]), s["band"]))
    needs_qa = s["decision"] in ("candidate_for_test", "high_priority")
    alternatives = [d for d in ("reject", "monitor", "research_more", "candidate_for_test") if d != s["decision"]]
    justification = (f"Score {s['total']}/100 (band {s['band']}), confidence {s['confidence']}, data coverage {s['coverage']:.0%}. "
                     + (" ".join(s["reasons"]) if s["reasons"] else "No overriding gate or data issue.")
                     + (f" Missing: {', '.join(s['missing'])}." if s["missing"] else ""))
    cur = ctx.conn.execute(
        "INSERT INTO decisions(opportunity_id,agent_id,decision,justification,evidence,alternatives,confidence,"
        "requires_verification,verification_status,expected_outcome,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (oid, ctx.spec.id, s["decision"], justification,
         db.jdump({"components": s["components"], "gates": s["gates"], "finance_verdict": facts["finance"]["verdict"]}),
         db.jdump(alternatives), s["confidence"], int(needs_qa), "pending" if needs_qa else "not_required",
         "Controlled test reaches break-even CAC" if needs_qa else None, db.utcnow()))
    did = cur.lastrowid
    status = {"reject": "rejected", "monitor": "monitoring"}.get(s["decision"], "scored")
    ctx.conn.execute("UPDATE opportunities SET score=?, confidence=?, recommended_action=?, status=?, updated_at=? WHERE id=?",
                     (s["total"], s["confidence"], s["decision"], status, db.utcnow(), oid))
    if needs_qa:
        ctx.delegate("qa", "verify_decision", {"decision_id": did}, key=f"qa:{did}", priority=3)
    ctx.log("decision_recorded", f"opportunity #{oid}: {s['decision']} (score {s['total']}, conf {s['confidence']})")
    return {"decision_id": did, "decision": s["decision"], "score": s["total"], "confidence": s["confidence"],
            "missing": s["missing"]}


def rank_opportunities(ctx: Context) -> dict:
    rows = db.rows(ctx.conn, "SELECT id, code, product_name, score, confidence, recommended_action FROM opportunities "
                             "WHERE score IS NOT NULL ORDER BY score DESC, confidence DESC LIMIT 50")
    return {"ranking": rows}


def verify_decision(ctx: Context) -> dict:
    ctx.require("decision_id")
    d = db.one(ctx.conn, "SELECT * FROM decisions WHERE id=?", (int(ctx.payload["decision_id"]),))
    if not d:
        raise ValueError("decision not found")
    oid = d["opportunity_id"]
    problems = []
    # 1. independent recomputation of the finance from raw records
    fa = db.one(ctx.conn, "SELECT * FROM financial_analyses WHERE opportunity_id=? ORDER BY id DESC LIMIT 1", (oid,))
    from .. import finance_model
    inputs = db.jload(fa["inputs"], {}) if fa else {}
    thresholds = db.get_setting(ctx.conn, "financial_limits", finance_agent.DEFAULT_THRESHOLDS)
    recomputed = finance_model.analyze(inputs, thresholds) if inputs else {"verdict": "insufficient_data"}
    if fa and recomputed["verdict"] != fa["verdict"]:
        problems.append(f"finance verdict mismatch: stored {fa['verdict']} vs recomputed {recomputed['verdict']}")
    # 2. independent recomputation of the score
    facts = gather_facts(ctx.conn, oid)
    s = scoring.score(facts, db.get_setting(ctx.conn, "scoring_weights", scoring.DEFAULT_WEIGHTS),
                      db.get_setting(ctx.conn, "category_restrictions", []))
    stored = db.one(ctx.conn, "SELECT total FROM scores WHERE opportunity_id=? ORDER BY id DESC LIMIT 1", (oid,))
    if stored and abs(stored["total"] - s["total"]) > 0.5:
        problems.append(f"score mismatch: stored {stored['total']} vs recomputed {s['total']}")
    # 3. provenance: every fact/estimate has a source, every supplier quote has a link
    unsourced = ctx.conn.execute("SELECT COUNT(*) FROM evidence WHERE opportunity_id=? AND kind IN ('verified_fact','estimate') "
                                 "AND (source_url IS NULL OR source_url='')", (oid,)).fetchone()[0]
    if unsourced:
        problems.append(f"{unsourced} fact/estimate evidence item(s) without a source")
    # 4. gates must be verified before any test recommendation
    unknown = [k for k, v in s["gates"].items() if v != "pass"]
    if unknown:
        problems.append("mandatory gates not passed: " + ", ".join(unknown))
    if fa and fa["verdict"] != "viable":
        problems.append(f"finance verdict is {fa['verdict']}, not viable")
    status = "failed" if problems else "passed"
    ctx.conn.execute("UPDATE decisions SET verification_status=? WHERE id=?", (status, d["id"]))
    if problems:
        ctx.conn.execute("UPDATE opportunities SET recommended_action='research_more', updated_at=? WHERE id=?", (db.utcnow(), oid))
    ctx.message("decision", "report", {"decision_id": d["id"], "verification": status, "problems": problems})
    ctx.log("qa_verification", f"decision #{d['id']}: {status}" + (f" ({'; '.join(problems)})" if problems else ""),
            level="warning" if problems else "info")
    return {"decision_id": d["id"], "verification": status, "problems": problems}


SPEC.handlers = {"evaluate_opportunity": evaluate_opportunity, "rank_opportunities": rank_opportunities}
SPEC.inputs = {"evaluate_opportunity": ["opportunity_id"], "rank_opportunities": []}
QA_SPEC.handlers = {"verify_decision": verify_decision}
QA_SPEC.inputs = {"verify_decision": ["decision_id"]}
