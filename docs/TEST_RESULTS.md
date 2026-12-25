# Test results

2026-12-25 18:35 UTC (Friday experiment re-score): `python -m pytest -q tests` -> **87 passed**. Live reads via the Shopify connector 18:24 UTC: 0 orders; prices 39.99/69.99/74.99/24.99/38.99; last 7 days 7 sessions, all bot; since Dec 14 2 human sessions, 0 human add-to-carts; 0 sessions with utm_campaign=promote-test-1 since Dec 11. Live writes read back: articleUpdate x2 (`best-shower-filter-for-renters`, `how-to-choose-a-shower-filter`, both updatedAt 18:25:42 UTC), userErrors empty.

2026-12-18 18:30 UTC (Friday experiment re-score): `python -m pytest -q tests` -> **87 passed** (1 new: experiments that are running, done or stopped state a result). Live reads via the Shopify connector 18:25 UTC: 0 orders; prices 39.99/69.99/74.99/24.99/38.99; last 7 days 65 sessions = 50 bot, 15 human; 0 sessions with utm_campaign=promote-test-1 since Dec 11. Live writes read back: articleCreate + articleUpdate (`do-shower-filters-work`, published, updatedAt 18:26:32 UTC), productUpdate (filter page link, updatedAt 18:26:33 UTC), userErrors empty.

2026-12-13 19:50 UTC (integration of PRs 11, 13-24): `python -m pytest -q tests` -> **86 passed** in 1.1 s (after `pip install -r requirements.txt`). No live store calls.

2026-12-12 (supplier confirmation): `python -m pytest -q tests` -> **61 passed** (pricing-guard test moved to the verified supplier costs:
KW-HEAD-1 +$21.73; new test keeps the estimated-cost flag covered).
Live this session: AliExpress item pages read in the owner's Chrome (ship to Abingdon, Virginia); CJdropshipping search stopped at a
human-verification page (not bypassed). Shopify connector: productUpdate x2 and productOptionUpdate x1 on wnejeq-hg, userErrors empty,
variants read back ("Shower filter" $39.99, "Starter set (filter + 2 extra cartridges)" $64.99).
2026-12-12 (0.2.1, overview page): `python -m pytest -q tests` -> **60 passed** (no code changed). Overview page checked with Playwright
at 400px light and dark and 1100px light: no console errors, no sideways scroll. Store facts on it re-read live via the Shopify connector 18:33 UTC
(Kindwater, Basic, 2 ACTIVE products, prices $39.99 / $64.99 / $22.99 / $31.99, stock 0, 0 media, 0 orders). Shift refresh step: implemented-untested (no shift has run it yet).
2026-12-12 19:05 UTC (launch, list-price costs): `python -m pytest -q tests` -> **60 passed**. Live read via Shopify connector: password off, free US rate active, 4 variants stock 0 / DENY, only privacy policy present.
2026-12-12 (competitor analysis): `python -m pytest -q tests` -> **60 passed** (no code changed). Live storefront checks from the owner's Chrome: 19:30 and 19:36 UTC all four variants `available: false`, cart/add 422 "sold out"; ~19:45 UTC after the launch thread's market + ship-from fix: all `available: true`, cart/add 200, shipping_rates for VA 24210 = Free standard shipping $0.00; cart cleared. Checkout payment page not tested.
2026-12-13 (creator plan, docs only): no code change; `python -m pytest -q tests` -> **60 passed**.

2026-12-13 (SEO pass, store content only, no code change): Shopify GraphQL read-back verified 2 product SEO fields, 1 product description, 1 article title tag, 5 article bodies. `python -m pytest -q tests` -> **60 passed**.
2026-12-13 (videos 4-6 + content engine): no Python changes; `python -m pytest -q tests` -> 60 passed. 3 more MP4s rendered (h264 1080x1920 + aac, 15 s each), frames checked by eye; content-log.csv parses (9 rows).

2026-12-13 (edited shorts): no Python changes; `python -m pytest -q tests` -> 60 passed. ffprobe: 3 x h264 1080x1920 + aac (15/15/13 s); audio mean -42 dB (water only); frames checked by eye.

2026-12-12 (short videos): `python -m pytest -q tests` -> **60 passed** (no Python changes). Videos rendered with `node marketing_video/render.js`; ffprobe: 3 x h264 1080x1920 + aac, 21/24/30 s; frames checked by eye (text in the safe zone, no carry-over between videos after a fix).
## 2026-12-13 store review
- `python -m pytest -q tests`: 60 passed (no code changed; docs only).
- Store checks: theme_screenshot phone + desktop of home, product, cart, Guides list and a guide after the changes; article images confirmed by `articles { image }` query.
2026-12-13 (store launch playbook, docs only): `python -m pytest -q tests` -> **60 passed** on main + this branch. No code changed.
2026-12-13 (0.2.1): `python -m pytest -q tests` -> **66 passed** (new tests/test_offers.py: contribution matches the PR 17 table, floor rule, lowest safe price, commission, input file renders, experiment register valid and ranked).
Live reads: Shopify connector 01:12 UTC: 2 products ACTIVE, live prices $29.99 / $44.99 / $14.99 / $24.99, unit costs $25.15 / $49.65 / $12.25 / $24.50, 0 orders. AliExpress item page from the cloud session: robot check (sale end not verifiable tonight).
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
2026-12-12 (video week 1, docs only): `python -m pytest -q tests` -> **26 passed**. No code changed; scripts are drafts and were not posted or test-filmed.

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

## 2026-12-12 free sales channels
- python -m pytest -q tests: 60 passed (docs-only change).

## 2026-12-12 UX/CRO pass
- `python -m pytest -q tests`: 60 passed (no code changed; store content and staged theme only).
- 2026-12-13 19:50 UTC: pytest 60 passed (video thread, real-footage round).
## 2026-12-12 supplier alternatives (docs/research only)
- `python -m pytest -q tests`: 60 passed. No code changed.
