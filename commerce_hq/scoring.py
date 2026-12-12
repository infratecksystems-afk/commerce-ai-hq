"""Product opportunity scoring (0-100) with mandatory gates and a separate confidence score.

Weights are hypotheses stored in settings.scoring_weights (owner-only) and versioned.
A component with no data scores 0 and lowers confidence: missing evidence never earns points.
Mandatory gates (safety, legal, IP, authenticity, restricted category) are evaluated independently;
any FAIL forces 'reject' whatever the score, and any UNKNOWN caps the decision at 'research_more'.
"""
from __future__ import annotations

DEFAULT_WEIGHTS = {
    "version": 1,
    "demand": 20, "profitability": 20, "competition": 15, "supplier": 15,
    "problem_differentiation": 10, "shipping": 10, "marketing": 5, "scalability": 5,
}
GATES = ("safety", "legal", "ip", "authenticity", "restricted_category")
BANDS = [(90, "high_priority"), (80, "candidate_for_test"), (65, "research_more"), (0, "reject_or_monitor")]


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def components(f: dict) -> dict[str, dict]:
    """f = facts gathered by the Decision agent. Each component -> {value 0..1 or None, basis}."""
    c: dict[str, dict] = {}
    ts = f.get("trend_score")
    c["demand"] = {"value": None if ts is None else clamp(ts / 100), "basis": f.get("trend_basis", "missing")}

    fin = f.get("finance") or {}
    exp = (fin.get("scenarios") or {}).get("expected") or {}
    if exp.get("contribution_pct") is not None:
        c["profitability"] = {"value": clamp(exp["contribution_pct"] / 0.35), "basis": "contribution after CAC"}
    elif exp.get("contribution_before_ads") is not None and exp.get("price"):
        # no CAC known: headroom only, capped at half credit
        c["profitability"] = {"value": 0.5 * clamp((exp["contribution_before_ads"] / exp["price"]) / 0.5),
                              "basis": "pre-ads margin only (CAC unknown), capped at 50%"}
    else:
        c["profitability"] = {"value": None, "basis": "missing"}

    n_comp = f.get("competitor_count")
    if n_comp:
        # observed competitors only: few = opportunity, many = saturation signal
        c["competition"] = {"value": clamp(1 - (n_comp - 1) / 15), "basis": f"{n_comp} competitors observed (sample, not market total)"}
    else:
        c["competition"] = {"value": None, "basis": "missing"}

    q = f.get("best_supplier")
    if q:
        rel = q.get("rating") if q.get("rating") is not None else 0.4
        alt_bonus = 0.15 if f.get("supplier_count", 0) >= 2 else 0
        ver = 1.0 if q.get("verified") else 0.75
        c["supplier"] = {"value": clamp(rel * ver + alt_bonus), "basis": f"{f.get('supplier_count', 1)} supplier quote(s)"}
        days = q.get("ship_days_max")
        c["shipping"] = {"value": None if days is None else clamp((25 - days) / 18), "basis": f"max {days} days" if days else "missing"}
    else:
        c["supplier"] = {"value": None, "basis": "missing"}
        c["shipping"] = {"value": None, "basis": "missing"}

    for key in ("problem_differentiation", "marketing", "scalability"):
        v = f.get(key)
        c[key] = {"value": None if v is None else clamp(v), "basis": "evidence rating" if v is not None else "missing"}
    return c


def gates(risk_flags: dict, category: str, restricted: list[str]) -> dict:
    g = {k: (risk_flags.get(k) or "unknown") for k in GATES if k != "restricted_category"}
    g["restricted_category"] = "fail" if category.lower() in {r.lower() for r in restricted} else "pass"
    return g


def score(facts: dict, weights: dict | None = None, restricted: list[str] | None = None) -> dict:
    w = {**DEFAULT_WEIGHTS, **(weights or {})}
    comp = components(facts)
    total_w = sum(w[k] for k in comp)
    total = sum(w[k] * (comp[k]["value"] or 0) for k in comp) * 100 / total_w
    covered_w = sum(w[k] for k in comp if comp[k]["value"] is not None)
    coverage = covered_w / total_w
    evidence_conf = facts.get("evidence_confidence", 0.5)
    confidence = round(clamp(coverage * (0.4 + 0.6 * evidence_conf)), 2)

    g = gates(facts.get("risk_flags") or {}, facts.get("category", ""), restricted or [])
    band = next(name for floor, name in BANDS if total >= floor)
    decision = {"high_priority": "high_priority", "candidate_for_test": "candidate_for_test",
                "research_more": "research_more", "reject_or_monitor": "monitor"}[band]
    reasons = []
    if any(v == "fail" for v in g.values()):
        decision = "reject"
        reasons.append("mandatory gate failed: " + ", ".join(k for k, v in g.items() if v == "fail"))
    elif any(v == "unknown" for v in g.values()) and decision in ("high_priority", "candidate_for_test"):
        decision = "research_more"
        reasons.append("mandatory checks not yet verified: " + ", ".join(k for k, v in g.items() if v == "unknown"))
    if coverage < 0.6 and decision != "reject":
        # too little data to judge either way: a low score here means "unknown", not "bad"
        decision = "research_more"
        reasons.append(f"only {coverage:.0%} of the score is backed by data")
    if total < 65 and coverage >= 0.6 and decision == "monitor" and total < 40:
        decision = "reject"
    return {"total": round(total, 1), "confidence": confidence, "coverage": round(coverage, 2), "band": band,
            "decision": decision, "components": comp, "gates": g, "weights": w, "reasons": reasons,
            "missing": [k for k, v in comp.items() if v["value"] is None]}
