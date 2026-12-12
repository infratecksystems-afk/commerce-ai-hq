"""Load a research file into the system THROUGH the agents (same validation as any task).

Used when research is done outside the worker (e.g. a Claude Code research session with web access).
Every item must carry a source_url. Format (JSON):
{
  "researched_at": "2026-12-12",
  "researcher": "claude-code-session",
  "candidates": [
    {"product_name": "...", "category": "...", "description": "...", "customer_problem": "...",
     "target_customer": "...", "estimated_price": 39.0, "claim": "...", "source_url": "https://...",
     "evidence": [{"field": "...", "kind": "estimate|verified_fact|hypothesis|missing", "claim": "...",
                   "value": 0.7, "source_url": "https://...", "gate_result": "pass|fail"}],
     "supplier_quotes": [{"supplier": "...", "unit_cost": 9.5, "shipping_cost": 4.0, "ship_days_min": 7,
                          "ship_days_max": 12, "moq": 1, "rating": 0.7, "source_url": "https://..."}],
     "competitor_prices": [{"url": "https://...", "price": 49.99, "currency": "USD", "product_title": "..."}]}
  ]
}
"""
from __future__ import annotations

import json

from . import runtime, taskqueue


def _run(conn, agent, type, payload, who):
    tid, _ = taskqueue.enqueue(conn, agent_id=agent, type=type, payload=payload, created_by=who, max_attempts=1)
    t = taskqueue.claim(conn, f"import-{who}", agent_ids=[agent])
    while t and t["id"] != tid:            # run anything queued earlier for that agent first
        runtime.run_task(conn, t)
        t = taskqueue.claim(conn, f"import-{who}", agent_ids=[agent])
    if t:
        runtime.run_task(conn, t)
    row = conn.execute("SELECT status, result, error FROM tasks WHERE id=?", (tid,)).fetchone()
    return dict(row)


def import_file(conn, path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    who = data.get("researcher", "research-import")
    report = {"candidates": 0, "errors": []}
    for c in data.get("candidates", []):
        base = {k: c.get(k) for k in ("product_name", "category", "description", "customer_problem", "target_customer",
                                      "estimated_price", "claim", "source_url")}
        r = _run(conn, "product_discovery", "add_candidate", base, who)
        if r["status"] != "done":
            report["errors"].append(f"{c.get('product_name')}: {r['error']}")
            continue
        oid = json.loads(r["result"])["opportunity_id"]
        report["candidates"] += 1
        for ev in c.get("evidence", []):
            r = _run(conn, "product_discovery", "add_evidence", {"opportunity_id": oid, **ev}, who)
            if r["status"] != "done":
                report["errors"].append(f"{c['product_name']} evidence {ev.get('field')}: {r['error']}")
        for q in c.get("supplier_quotes", []):
            r = _run(conn, "product_discovery", "add_supplier_quote", {"opportunity_id": oid, **q}, who)
            if r["status"] != "done":
                report["errors"].append(f"{c['product_name']} quote: {r['error']}")
        for cp in c.get("competitor_prices", []):
            r = _run(conn, "competitor", "record_observation", {"opportunity_id": oid, **cp}, who)
            if r["status"] != "done":
                report["errors"].append(f"{c['product_name']} competitor: {r['error']}")
        for k in ("est_ad_cost_per_order", "refund_rate_est", "customs_rate_est"):
            if c.get(k) is not None:
                conn.execute(f"UPDATE opportunities SET {k}=? WHERE id=?", (float(c[k]), oid))
    return report
