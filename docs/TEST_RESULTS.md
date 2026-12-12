# Test results

2026-12-12 (0.1.2): `python -m pytest -q tests` -> **28 passed** (new: draft-test path only sends DRAFT, no price, cleans up).
Live, `commerce-ai-hq` env, ~16:25 UTC, all three `SHOPIFY_*` variables present (secret not printed):
`python scripts/shopify_live_check.py` -> all 5 steps passed: token; shop info {"name": "Ma boutique", "currencyCode": "USD",
"plan": {"displayName": "Basic", "partnerDevelopment": false}, productsCount 0, 1 active location}; products 0; orders 0,
channels Online Store / Shop / Point of Sale.
`python scripts/shopify_live_check.py --draft-test` -> also passed: created gid://shopify/Product/15634654953626 as DRAFT,
read back DRAFT, archived, deleted. Re-read: productsCount 0.

2026-12-12 (0.1.1): `python -m pytest -q tests` -> **27 passed** (new: live-check script with missing secret,
Shopify OAuth error and secret masking, read-only happy path via mock).
Live run `python scripts/shopify_live_check.py` on the `commerce-ai-hq` env, 16:15 UTC:
`[blocked] environment variables: missing: SHOPIFY_CLIENT_SECRET`. Network probe to
`https://wnejeq-hg.myshopify.com/admin/oauth/access_token` without a secret returned HTTP 400 "Oauth error invalid_request"
(expected), so the host is reachable. Token grant, shop read and product read: not run.

2026-12-12: `python -m pytest -q tests` -> **26 passed**. Covers queue (idempotency, retries, dead letter, dependencies,
lease recovery, depth limits), policy (modes, approvals, emergency stop, permissions), memory injection quarantine,
trend classes, finance verdicts, scoring gates, connectors (Wikimedia parse, JSON-LD, robots.txt, Shopify client
credentials + draft via mock), AI budgets/cache, the full pipeline (scan -> discovery -> finance -> decision -> QA)
with a labelled fixture series, the worker tick, and the API including owner-token enforcement.
Not yet tested live: Wikimedia API, competitor sites, Shopify store, Anthropic API.
