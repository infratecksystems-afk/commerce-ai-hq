# Test results

2026-12-13 (0.3.0, skill library + operations): `python -m pytest -q tests` -> **76 passed** (new tests/test_ops_bi.py: 14 tests for priority
labels, alert dedup/re-open, Telegram delivery once and failure retry, duplicate cancel, stalled + network-blocked tasks, scorecards, findings ->
alerts, test-order exclusion, unavailable metrics, metrics capture, Order Monitor skipping test orders, schema v3 column upgrade, Telegram
self-test paths, `/alerts`, `schedule` CLI; tests/test_skills.py: required sections + matrix coverage).
Live checks this session:
- Shopify connector ShopifyQL (2026-12-13 ~01:20 UTC): sessions 20 / conversion 0.0 for the last 7 days, referrer all `direct`, sales 0 orders / $0.
  `Order.test`, `sourceName` and `customerJourneySummary` validated in a query (no orders to return). `webPixel` refused: needs `read_pixels`.
- `scripts/shift_cycle.py --no-persist --metrics ...` on a copy of the persistent DB: ran; 7 P1 alerts (2 network-blocked Shopify jobs,
  5 findings priced on stale costs), BI 5 verified / 6 unavailable / 3 not applicable; Shopify host refused as expected.
- `python -m commerce_hq telegram-test`: blocked (TELEGRAM_* variables missing); api.telegram.org refused by the network policy.

2026-12-12 (0.2.0, main plan slice): `python -m pytest -q tests` -> **60 passed** (new tests/test_operations.py: 26 tests for schema
upgrade, real-capture import, product audit, pricing guard + floor, price-change approval gating, variant price + store query via mock
transport, order monitor, support classification/drafts, launch checklist, Telegram owner-only/once, API endpoints, Wikimedia 429 handling).
Tests no longer see live credentials (tests/conftest.py).
Live checks this session:
- Shopify connector (read-only): STORE_QUERY validated and run on wnejeq-hg 17:15 and 17:20 UTC: Basic plan, 2 ACTIVE products, 4 variants, 0 media, stock 0, 0 orders; only a French privacy policy.
- Agents on that real snapshot: product audit 4 high findings; pricing guard: KW-HEAD-1 +$18.51, KW-SET-3 +$24.71 (ok), KW-REFILL-1 +$3.30 and KW-REFILL-2 +$7.34 (below the $8 / 15% floor); launch checklist 2 done / 7 to do / 4 owner-confirm.
- Wikimedia pageviews live: works; heavy 429 rate limiting from this network (Retry-After 48 s). First unthrottled run timed out; the throttled scan collected 4 topics and stopped politely.
- Python Shopify client against the store: not run (wnejeq-hg.myshopify.com refused by this session's proxy).
- Dashboard: served locally on the real data, 7 pages screenshotted with Playwright, no console errors.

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
2026-12-12 (GitHub skills): `python -m pytest -q tests` -> **32 passed** (skill registry, licences, no executables, marketing-context guardrails).

2026-12-12 (AI skills): `python -m pytest -q tests` -> **28 passed** (adds tests/test_skills.py: skill frontmatter and approval guardrail).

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
## 2026-12-12 Daily shift setup
- `python -m pytest -q tests`: 26 passed (docs-only change). Scheduled runs themselves: not yet run (awaiting owner switch-on).
2026-12-12 (store build): `python -m pytest -q tests` -> **26 passed** (no Python code changed). Store checks done live
through the Shopify connector: products, pages, menus and US shipping rate read back after each write; theme
homepage and product page screenshotted at desktop and mobile before commit. Not tested: checkout (no payments yet),
storefront in English (store language is still French).
