# Test results

2026-12-12: `python -m pytest -q tests` -> **26 passed**. Covers queue (idempotency, retries, dead letter, dependencies,
lease recovery, depth limits), policy (modes, approvals, emergency stop, permissions), memory injection quarantine,
trend classes, finance verdicts, scoring gates, connectors (Wikimedia parse, JSON-LD, robots.txt, Shopify client
credentials + draft via mock), AI budgets/cache, the full pipeline (scan -> discovery -> finance -> decision -> QA)
with a labelled fixture series, the worker tick, and the API including owner-token enforcement.
Not yet tested live: Wikimedia API, competitor sites, Shopify store, Anthropic API.

2026-12-12 (second research pass): `python -m pytest -q tests` -> **26 passed**. `python -m commerce_hq import research/2026-12-12-second-pass.json` on a scratch DB -> 3 candidates, 0 errors.

2026-12-12 (third research pass): `python -m pytest -q tests` -> **26 passed**. `python -m commerce_hq import research/2026-12-12-third-pass.json` on a scratch DB -> 3 candidates, 0 errors; finance agent: cushion `insufficient_data` (break-even CAC $36.82, ROAS 1.63), perch `insufficient_data` (break-even CAC $28.71, ROAS 1.92), arch pillow `insufficient_data` (no quote); decision agent: all `research_more` (scores 36, 36, 14).

2026-12-12 (fourth research pass): `python -m pytest -q tests` -> **26 passed**. Import of `research/2026-12-12-fourth-pass.json` on a scratch DB -> 2 candidates, 0 errors; finance agent: cushion at $59.99 `not_viable` (expected -$2.17/order at $38.99 CAC, break-even CAC $36.82), at $44.99 `not_viable` (-$15.53); decision agent: both `reject` (26/100, confidence 0.37). Market-intel scan in the same worker run failed: wikimedia.org blocked.

2026-12-12 (fifth research pass): `python -m pytest -q tests` -> **26 passed**. Import of `research/2026-12-12-fifth-pass.json` on a scratch DB -> 4 candidates, 0 errors; finance: shower head $44.99 at $40.10 CAC `not_viable` (-$17.13), shower kit $64.99 at $34.55 CAC `not_viable` (-$9.84), shower head $39.99 no ads `viable` (+$18.51), Fulton insole no ads `marginal` (+$7.87); decision: reject, reject, research_more (31), research_more (30).
