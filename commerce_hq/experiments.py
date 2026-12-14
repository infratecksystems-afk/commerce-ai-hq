"""Experiment register: load, validate and rank by ICE (average of impact, confidence, ease, each 1-10)."""
from __future__ import annotations

import json
import random
from pathlib import Path

REGISTER = Path(__file__).resolve().parent.parent / "research" / "strategy" / "experiments.json"
STATUSES = {"proposed", "approved", "running", "done", "stopped"}
REQUIRED = ("id", "name", "hypothesis", "metric", "target", "impact", "confidence", "ease", "needs_approval", "status")


def ice(e: dict) -> float:
    return round((e["impact"] + e["confidence"] + e["ease"]) / 3, 1)


def validate(e: dict) -> list[str]:
    errs = [f"{e.get('id', '?')}: missing {k}" for k in REQUIRED if k not in e]
    for k in ("impact", "confidence", "ease"):
        if k in e and not (1 <= e[k] <= 10):
            errs.append(f"{e['id']}: {k} must be 1-10")
    if e.get("status") not in STATUSES:
        errs.append(f"{e.get('id', '?')}: bad status {e.get('status')}")
    return errs


def ranked(path: Path = REGISTER) -> list[dict]:
    exps = json.loads(Path(path).read_text())["experiments"]
    errors = [m for e in exps for m in validate(e)]
    if errors:
        raise ValueError("; ".join(errors))
    return sorted(({**e, "ice": ice(e)} for e in exps), key=lambda e: -e["ice"])


def readout(a_visitors: int, a_conversions: int, b_visitors: int, b_conversions: int,
            min_per_arm: int = 200, min_conversions: int = 10, draws: int = 20000, seed: int = 7) -> dict:
    """Plain-words A/B readout with a "too early" guard.

    Chance that B beats A from Beta(1+conversions, 1+non-conversions) posteriors, estimated by sampling
    with a fixed seed so the result is repeatable. Approach (Bayesian "chance to win" plus a minimum
    sample before any verdict) follows the open-source GrowthBook stats engine; this code is our own.
    """
    for n, c in ((a_visitors, a_conversions), (b_visitors, b_conversions)):
        if n < 0 or c < 0 or c > n:
            raise ValueError("conversions must be between 0 and visitors")
    rng = random.Random(seed)
    wins = sum(rng.betavariate(1 + b_conversions, 1 + b_visitors - b_conversions)
               > rng.betavariate(1 + a_conversions, 1 + a_visitors - a_conversions) for _ in range(draws))
    p_b = round(wins / draws, 3)
    rate_a = a_conversions / a_visitors if a_visitors else 0.0
    rate_b = b_conversions / b_visitors if b_visitors else 0.0
    if min(a_visitors, b_visitors) < min_per_arm or a_conversions + b_conversions < min_conversions:
        verdict = "too early"
        words = (f"Too early: need {min_per_arm} visitors per version and {min_conversions} conversions in total "
                 f"(have {a_visitors}/{b_visitors} visitors, {a_conversions + b_conversions} conversions). Keep it running.")
    elif p_b >= 0.95:
        verdict, words = "B wins", f"B is very likely better ({p_b:.0%} chance). Keep B."
    elif p_b <= 0.05:
        verdict, words = "A wins", f"A is very likely better ({1 - p_b:.0%} chance). Keep A."
    else:
        verdict, words = "no clear winner", f"No clear winner yet ({p_b:.0%} chance B is better). Keep the simpler one or run longer."
    return {"rate_a": round(rate_a, 4), "rate_b": round(rate_b, 4), "chance_b_better": p_b,
            "verdict": verdict, "words": words}


if __name__ == "__main__":
    for e in ranked():
        flag = "needs owner OK" if e["needs_approval"] else "no approval needed"
        print(f"{e['ice']:>4}  {e['id']}  {e['name']}  ({flag}, {e['status']})")
