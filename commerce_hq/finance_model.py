"""Unit economics and scenario model. Pure functions.

Contribution per order = price - product cost - supplier shipping - customs - payment fees
                         - fulfillment/packaging - refund reserve - acquisition cost (CAC)
Every input carries a basis (verified | estimate | assumption). Missing inputs are never invented:
the analysis returns 'insufficient_data' and lists what is missing.
"""
from __future__ import annotations

REQUIRED = ("price", "unit_cost", "shipping_cost")

DEFAULT_ASSUMPTIONS = {
    # Shopify Payments US online card rate varies by plan; 2.9% + $0.30 is the Basic-plan public rate.
    # Treated as an ASSUMPTION until the actual plan is known.
    "payment_pct": 0.029, "payment_fixed": 0.30,
    "fulfillment_per_order": 1.00,      # packaging/handling assumption for dropship
    "refund_rate": 0.08,                # share of orders refunded; product cost usually lost
    "customs_rate": 0.0,                # unknown until HS code and route are known
    "cac": None,                        # acquisition cost per order; None = unknown
    "monthly_fixed_costs": 79.0,        # software (Shopify plan + apps) assumption for break-even
}

SCENARIOS = {
    # multipliers / overrides applied to the expected case
    "pessimistic": {"price_mult": 0.92, "cost_mult": 1.10, "refund_mult": 1.6, "cac_mult": 1.5},
    "expected": {"price_mult": 1.0, "cost_mult": 1.0, "refund_mult": 1.0, "cac_mult": 1.0},
    "optimistic": {"price_mult": 1.05, "cost_mult": 0.95, "refund_mult": 0.7, "cac_mult": 0.75},
}


def unit_economics(price, unit_cost, shipping_cost, *, payment_pct, payment_fixed, fulfillment_per_order,
                   refund_rate, customs_rate, cac):
    customs = unit_cost * customs_rate
    payment = price * payment_pct + payment_fixed
    refund_reserve = refund_rate * price          # conservative: assume full refund, goods not recovered
    landed = unit_cost + shipping_cost + customs
    gross_margin = price - landed
    pre_ads = price - landed - payment - fulfillment_per_order - refund_reserve
    contribution = pre_ads - cac if cac is not None else None
    return {
        "price": round(price, 2), "landed_cost": round(landed, 2), "customs": round(customs, 2),
        "payment_fees": round(payment, 2), "fulfillment": round(fulfillment_per_order, 2),
        "refund_reserve": round(refund_reserve, 2), "cac": None if cac is None else round(cac, 2),
        "gross_margin": round(gross_margin, 2), "gross_margin_pct": round(gross_margin / price, 3) if price else None,
        "contribution_before_ads": round(pre_ads, 2),
        "contribution": None if contribution is None else round(contribution, 2),
        "contribution_pct": None if contribution is None else round(contribution / price, 3),
        # the most you can pay to acquire one order and still break even on it
        "break_even_cac": round(pre_ads, 2),
        "break_even_roas": round(price / pre_ads, 2) if pre_ads > 0 else None,
    }


def analyze(inputs: dict, thresholds: dict) -> dict:
    """inputs: {name: {"value": x, "basis": "..."}} or plain numbers. thresholds: min_contribution_pct etc."""
    vals = {k: (v["value"] if isinstance(v, dict) else v) for k, v in inputs.items()}
    missing = [k for k in REQUIRED if vals.get(k) in (None, "")]
    a = {**DEFAULT_ASSUMPTIONS, **{k: v for k, v in vals.items() if v is not None and k in DEFAULT_ASSUMPTIONS}}
    if a["cac"] is None:
        missing.append("cac (acquisition cost per order)")
    if missing and any(k in REQUIRED for k in missing):
        return {"verdict": "insufficient_data", "missing": missing, "scenarios": {}}

    scenarios = {}
    for name, s in SCENARIOS.items():
        scenarios[name] = unit_economics(
            vals["price"] * s["price_mult"], vals["unit_cost"] * s["cost_mult"], vals["shipping_cost"] * s["cost_mult"],
            payment_pct=a["payment_pct"], payment_fixed=a["payment_fixed"],
            fulfillment_per_order=a["fulfillment_per_order"],
            refund_rate=min(0.9, a["refund_rate"] * s["refund_mult"]), customs_rate=a["customs_rate"],
            cac=None if a["cac"] is None else a["cac"] * s["cac_mult"])
        c = scenarios[name]["contribution"]
        fixed = a["monthly_fixed_costs"]
        scenarios[name]["break_even_orders_per_month"] = (round(fixed / c, 1) if c and c > 0 else None)

    exp, pes = scenarios["expected"], scenarios["pessimistic"]
    min_pct = thresholds.get("min_contribution_pct", 0.15)
    min_abs = thresholds.get("min_contribution_usd", 8.0)
    if exp["contribution"] is None:
        # without a CAC we can only judge headroom for advertising
        head = exp["break_even_cac"]
        verdict = "insufficient_data" if head > min_abs else "not_viable"
    elif exp["contribution"] >= min_abs and exp["contribution_pct"] >= min_pct and (pes["contribution"] or 0) > 0:
        verdict = "viable"
    elif exp["contribution"] > 0:
        verdict = "marginal"
    else:
        verdict = "not_viable"
    return {"verdict": verdict, "missing": missing, "scenarios": scenarios, "assumptions_used": a}


def test_budget(break_even_cac: float, orders_needed: int = 30) -> float:
    """Cash at risk for a controlled ad test sized to reach `orders_needed` orders at break-even CAC."""
    return round(max(0.0, break_even_cac) * orders_needed, 2)
