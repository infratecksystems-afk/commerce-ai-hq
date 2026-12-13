"""Offer economics for Kindwater: contribution per order, the owner's floor, and the lowest safe price.

Pure functions. Inputs live in research/strategy/offer_inputs.json, each with a source or a basis
(verified | estimate | assumption). Run `python -m commerce_hq.offers` to print the tables used in
docs/strategy/KINDWATER_STRATEGY.md.

Contribution per order = price - supplier cost (all units) - payment fee (pct * price + fixed)
                         - handling per order - refund reserve (pct * price) - commission (pct * price)
Floor (owner rule): contribution >= $8 AND contribution >= 15% of price.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

INPUTS = Path(__file__).resolve().parent.parent / "research" / "strategy" / "offer_inputs.json"


def contribution(price: float, cost: float, *, payment_pct: float, payment_fixed: float, handling: float,
                 refund_pct: float, commission_pct: float = 0.0) -> float:
    variable = price * (payment_pct + refund_pct + commission_pct) + payment_fixed + handling
    return round(price - cost - variable, 2)


def passes_floor(price: float, contrib: float, *, min_abs: float = 8.0, min_pct: float = 0.15) -> bool:
    return contrib >= min_abs - 1e-9 and contrib >= min_pct * price - 1e-9


def floor_price(cost: float, *, payment_pct: float, payment_fixed: float, handling: float, refund_pct: float,
                commission_pct: float = 0.0, min_abs: float = 8.0, min_pct: float = 0.15) -> float:
    """Lowest price (rounded up to the next .99) that keeps both floor conditions."""
    keep = 1 - payment_pct - refund_pct - commission_pct      # share of price left after %-based costs
    fixed = cost + payment_fixed + handling
    p_abs = (fixed + min_abs) / keep
    p_pct = fixed / (keep - min_pct)
    p = max(p_abs, p_pct)
    dollars = math.floor(p)
    candidate = dollars + 0.99
    return round(candidate if candidate >= p - 1e-9 else dollars + 1.99, 2)


def offer_cost(units: dict, unit_costs: dict) -> float:
    return round(sum(unit_costs[k] * n for k, n in units.items()), 2)


def evaluate(inputs: dict, cost_case: str, commission: bool = False) -> list[dict]:
    a = inputs["assumptions"]
    kw = dict(payment_pct=a["payment_pct"]["value"], payment_fixed=a["payment_fixed"]["value"],
              handling=a["handling_per_order"]["value"], refund_pct=a["refund_reserve_pct"]["value"],
              commission_pct=a["creator_commission_pct"]["value"] if commission else 0.0)
    unit_costs = {k: v[cost_case] for k, v in inputs["unit_costs"].items()}
    rows = []
    for o in inputs["offers"]:
        cost = offer_cost(o["units"], unit_costs)
        row = {"offer": o["name"], "cost": cost, "floor_price": floor_price(cost, **kw)}
        for label, price in o["prices"].items():
            if price is None:
                row[label] = None
                continue
            c = contribution(price, cost, **kw)
            row[label] = {"price": price, "contribution": c, "pct": round(c / price, 3), "ok": passes_floor(price, c)}
        rows.append(row)
    return rows


def load_inputs(path: Path = INPUTS) -> dict:
    return json.loads(Path(path).read_text())


def markdown(inputs: dict) -> str:
    out = []
    labels = list(inputs["offers"][0]["prices"].keys())
    for case in ("sale", "list"):
        for commission in (False, True):
            title = f"Supplier {case} price" + (", sold through a creator (10% commission)" if commission else "")
            out.append(f"\n#### {title}\n")
            out.append("| Offer | Supplier cost | " + " | ".join(labels) + " | Lowest safe price |")
            out.append("|---|---|" + "---|" * len(labels) + "---|")
            for r in evaluate(inputs, case, commission):
                cells = []
                for lb in labels:
                    v = r[lb]
                    if v is None:
                        cells.append("not offered")
                        continue
                    mark = "ok" if v["ok"] else "BELOW"
                    cells.append(f"${v['price']:.2f}: {v['contribution']:+.2f} ({v['pct']:.0%}) {mark}")
                out.append(f"| {r['offer']} | ${r['cost']:.2f} | " + " | ".join(cells) + f" | ${r['floor_price']:.2f} |")
    return "\n".join(out)


if __name__ == "__main__":
    print(markdown(load_inputs()))
