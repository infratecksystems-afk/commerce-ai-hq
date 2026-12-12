# Test results

2026-12-12: `python -m pytest -q tests` -> **26 passed**. Covers queue (idempotency, retries, dead letter, dependencies,
lease recovery, depth limits), policy (modes, approvals, emergency stop, permissions), memory injection quarantine,
trend classes, finance verdicts, scoring gates, connectors (Wikimedia parse, JSON-LD, robots.txt, Shopify client
credentials + draft via mock), AI budgets/cache, the full pipeline (scan -> discovery -> finance -> decision -> QA)
with a labelled fixture series, the worker tick, and the API including owner-token enforcement.
Not yet tested live: Wikimedia API, competitor sites, Shopify store, Anthropic API.

2026-12-12 (store build): `python -m pytest -q tests` -> **26 passed** (no Python code changed). Store checks done live
through the Shopify connector: products, pages, menus and US shipping rate read back after each write; theme
homepage and product page screenshotted at desktop and mobile before commit. Not tested: checkout (no payments yet),
storefront in English (store language is still French).
