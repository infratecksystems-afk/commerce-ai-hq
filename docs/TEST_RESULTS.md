# Test results

2026-12-12 (GitHub skills): `python -m pytest -q tests` -> **32 passed** (skill registry, licences, no executables, marketing-context guardrails).

2026-12-12 (AI skills): `python -m pytest -q tests` -> **28 passed** (adds tests/test_skills.py: skill frontmatter and approval guardrail).

2026-12-12: `python -m pytest -q tests` -> **26 passed**. Covers queue (idempotency, retries, dead letter, dependencies,
lease recovery, depth limits), policy (modes, approvals, emergency stop, permissions), memory injection quarantine,
trend classes, finance verdicts, scoring gates, connectors (Wikimedia parse, JSON-LD, robots.txt, Shopify client
credentials + draft via mock), AI budgets/cache, the full pipeline (scan -> discovery -> finance -> decision -> QA)
with a labelled fixture series, the worker tick, and the API including owner-token enforcement.
Not yet tested live: Wikimedia API, competitor sites, Shopify store, Anthropic API.
