"""Experiment register: load, validate and rank by ICE (average of impact, confidence, ease, each 1-10)."""
from __future__ import annotations

import json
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


if __name__ == "__main__":
    for e in ranked():
        flag = "needs owner OK" if e["needs_approval"] else "no approval needed"
        print(f"{e['ice']:>4}  {e['id']}  {e['name']}  ({flag}, {e['status']})")
