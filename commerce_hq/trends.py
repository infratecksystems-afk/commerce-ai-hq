"""Trend analysis on monthly time series (Emerging Trends logic). Pure functions, no I/O.

Given months of a demand proxy (e.g. Wikipedia pageviews) it computes:
  yoy_growth        last 3 months vs the same 3 months a year earlier
  momentum          last 3 months vs the previous 3 months
  acceleration      change in momentum vs the window before
  seasonality       peak-to-mean ratio of the average month-of-year profile (needs 24+ months)
  anomaly_z         z-score of the latest month vs the trailing 12 months
and classifies the topic as emerging, sustained_growth, seasonal, spike, stable or declining.
Confidence depends only on how much history exists and how noisy it is, never on the score itself.
"""
from __future__ import annotations

import statistics


def _mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def _ratio(a, b):
    return (a / b - 1.0) if b > 0 else None


def analyze(series: list[tuple[str, float]]) -> dict:
    """series: [(YYYY-MM, value)] sorted ascending. Returns metrics, trend_score (0-100), confidence (0-1), class."""
    vals = [float(v) for _, v in series]
    n = len(vals)
    out: dict = {"months": n}
    if n < 6:
        return {**out, "classification": "insufficient_data", "trend_score": None, "confidence": round(0.1 * n / 6, 2)}

    last3, prev3 = vals[-3:], vals[-6:-3]
    out["momentum"] = _ratio(_mean(last3), _mean(prev3))
    out["yoy_growth"] = _ratio(_mean(last3), _mean(vals[-15:-12])) if n >= 15 else None
    if n >= 9:
        prev_momentum = _ratio(_mean(prev3), _mean(vals[-9:-6]))
        out["acceleration"] = (out["momentum"] - prev_momentum) if None not in (out["momentum"], prev_momentum) else None
    else:
        out["acceleration"] = None

    trailing = vals[-13:-1] if n >= 13 else vals[:-1]
    sd = statistics.pstdev(trailing) if len(trailing) > 1 else 0.0
    if sd > 0:
        out["anomaly_z"] = (vals[-1] - _mean(trailing)) / sd
    else:
        out["anomaly_z"] = 0.0 if vals[-1] == _mean(trailing) else (10.0 if vals[-1] > _mean(trailing) else -10.0)
    base = _mean(trailing)
    # how much of the recent rise is confined to the latest month
    out["prior_two_vs_base"] = _ratio(_mean(vals[-3:-1]), base) if base > 0 else None

    if n >= 24:
        by_month: dict[int, list[float]] = {}
        for (period, v) in series:
            by_month.setdefault(int(period[5:7]), []).append(float(v))
        profile = [_mean(v) for v in by_month.values()]
        out["seasonality"] = (max(profile) / _mean(profile)) if _mean(profile) > 0 else None
    else:
        out["seasonality"] = None
    out["level"] = _mean(last3)

    # classification
    mom, yoy, acc, z, seas = out["momentum"], out["yoy_growth"], out["acceleration"], out["anomaly_z"], out["seasonality"]
    growth = yoy if yoy is not None else mom
    if z is not None and z > 3 and (out["prior_two_vs_base"] or 0) < 0.25:
        cls = "spike"                                   # one sharp jump that the months before do not support
    elif seas is not None and seas > 1.6 and (yoy is None or abs(yoy) < 0.25):
        cls = "seasonal"
    elif growth is not None and growth > 0.25 and (acc or 0) > 0:
        cls = "emerging"
    elif growth is not None and growth > 0.10:
        cls = "sustained_growth"
    elif growth is not None and growth < -0.15:
        cls = "declining"
    else:
        cls = "stable"
    out["classification"] = cls

    # trend score: growth dominates, acceleration helps, spikes are discounted
    def clamp(x, lo=0.0, hi=1.0):
        return max(lo, min(hi, x))
    g = clamp(((growth or 0) + 0.2) / 0.8)               # -20% -> 0, +60% -> 1
    a = clamp(((acc or 0) + 0.2) / 0.4)
    m = clamp(((mom or 0) + 0.2) / 0.6)
    score = 100 * (0.55 * g + 0.25 * m + 0.20 * a)
    if cls == "spike":
        score *= 0.6
    out["trend_score"] = round(score, 1)

    noise = (statistics.pstdev(vals[-12:]) / _mean(vals[-12:])) if _mean(vals[-12:]) > 0 else 1.0
    history = clamp(n / 36)
    out["confidence"] = round(clamp(0.2 + 0.6 * history + 0.2 * clamp(1 - noise)), 2)
    out["classification"] = cls
    return out
