# Changelog

## Unreleased (2026-12-12) Short videos made in code
- Native style mode (`"style": "native"` in edits.json): TikTok-app text boxes, no progress bar or designed end card, light handheld drift, film grain, supplier CG leaves cropped out. 3 native videos (owner said the pro set looked AI-made).
- Edited shorts 4-6 (3 things before you buy, new head or filter, chlorine or chloramine). `docs/marketing/CREATIVE_STUDIO.md` (creative brief, visual identity, shot list, phone guide) and `docs/marketing/CONTENT_ENGINE.md` (pipeline, asset ids KWV-###, UTM links, results log `content-log.csv`).
- Edited shorts (`edit.html`, `edits.json`, `render-edits.js`): real supplier photos with zooms and callouts, an AI shower clip (Canva) with its water sound, word-pop captions, end card. 3 videos (15/15/13 s), captions in `CAPTIONS-PRO.md`.
- `marketing_video/`: code-rendered vertical videos (HTML + Playwright + ffmpeg). Week-1 videos 1-3 rendered (21/24/30 s, 1080x1920, silent AAC), captions in `marketing_video/CAPTIONS.md`. No prices, sourced claims only, no AI imagery.

## 0.2.0 (2026-12-12) Main plan: store operations slice
- Integrated open PRs 2, 3, 5, 6, 7, 8, 9, 10 into one branch (docs conflicts resolved by keeping both sides).
- Schema v2 (additive): store_snapshots, store_products, store_orders (no customer data), product_costs, ops_findings, support_drafts, telegram_updates.
- Shopify: `STORE_QUERY` (validated on the live store), `store_state()`, `set_variant_price()` (approval-gated); plan field moved to `publicDisplayName` (displayName is deprecated).
- New agents: Product Management (12), Pricing Guard (13), Order & Fulfilment Monitor (14), Customer Support Drafts (15). Shopify agent gains `sync_store`.
- Launch readiness checklist (`launch.py`), owner confirmations (owner-only setting), API `/api/store`, `/api/operations`, `/api/launch`, `/api/launch/confirm`.
- Dashboard: Launch Checklist, Live Store, Store Operations pages; approve/reject buttons; overview from real store data.
- Telegram command center (`telegram.py`, `python -m commerce_hq telegram`).
- CLI: `import-store`, `load-costs`, `launch`, `telegram`. `scripts/shift_cycle.py` for scheduled shifts.
- Real data: `store/snapshots/2026-12-12T1720Z.json` (read-only capture), `store/costs.json` (estimates with sources).
- Wikimedia: 429 retry with Retry-After and 1.5 s spacing between topics (first live run was rate-limited).
- Tests never use live credentials (`tests/conftest.py`).
- `docs/MAIN_PLAN.md`: status of everything, path to first sale, cloud plan with prices.

## Unreleased (2026-12-12)
- Research fifth pass (`research/2026-12-12-fifth-pass.json`, verdict in `research/2026-12-12-fifth-pass-verdict.md`): shower filter (ads and no-ads), shower kit via Google Shopping, Fulton insole via Shopify Collective. Verdict: nothing survives paid ads; recommend a no-ad-spend shower filter test plus a free Collective margin check.
- Research fourth pass (`research/2026-12-12-fourth-pass.json`, verdict in `research/2026-12-12-fourth-pass-verdict.md`): cushion set re-checked; adds benchmark ad cost per order ($38.99), market price band, Alibaba wholesale alternative, and test-cost list. Verdict: not yet (finance `not_viable` at $59.99 and $44.99).
- Research third pass (`research/2026-12-12-third-pass.json`): AliExpress search-card quotes (ship-to US, new-shopper prices excluded) for 2 of 3 candidates; run through import, finance and decision agents. Item pages (www.aliexpress.us), CJ (frontend.cjdropshipping.com) and wikimedia.org still blocked; AliExpress showed a captcha on the third search, so scraping stopped there.
- Research second pass (`research/2026-12-12-second-pass.json`): 3 candidates in the $45-90 band with sourced retail prices. Supplier quotes with US shipping still missing (supplier sites blocked from the research session's network).
## 0.1.2 (2026-12-12)
- Live Shopify check passed on `wnejeq-hg` (Ma boutique): client credentials token, shop info, products, orders count, sales channels.
- `shopify_live_check.py --draft-test`: creates one "[TEST]" DRAFT product, reads it back, archives and deletes it. Ran live: passed, store left with 0 products.
- Seeded Shopify capability statuses updated to tested.

## 0.1.1 (2026-12-12)
- `scripts/shopify_live_check.py`: read-only live check (env vars, client credentials token, shop info, products); never prints the secret.
- Shopify connector: `shop_info()` read query; token errors now include Shopify's own error text (secret masked).
- First live attempt: blocked, `SHOPIFY_CLIENT_SECRET` not in the `commerce-ai-hq` environment. Store host reachable.
## 2026-12-12 store build
- Kindwater storefront built in Shopify: brand, theme sections, homepage, product page, pages, menus, free US shipping rate, two products held at 0 stock. Policy texts in `store/policies/`. Record in `docs/STORE_BUILD.md`.
- Vendored 15 public skills (marketing copy, CRO, SEO, schema, AI search, short video, social, ad creative, email, offers, images, popups, storefront design) with pinned commits and licences; added `.claude/product-marketing.md` with claims and approval rules.
- Added four repo skills for selling (Shopify draft listing, store launch readiness, ad creative pack, customer support reply) and docs/AI_TOOLING.md with adopted/rejected AI tools.

## 0.1.0 (2026-12-12)
- Foundation: schema, queue, policy, memory, AI gateway, 8 operational agents, Command Center API + dashboard, CLI, research import, snapshot export, CI, Dockerfile, docs.

## 2026-12-12 Daily shift
- Added two scheduled tasks (morning shift 7:47 AM ET, evening check 6:13 PM ET) and their playbook (`docs/DAILY_SHIFT.md`, `docs/SHIFT_PLAYBOOK.md`); shift log in project files. Implemented-untested: waiting for owner approval to switch on.

## 2026-12-13 (video thread, real footage)
- marketing_video: supplier clip support (clipDir/frames, supplier clips picture-only), native chips on dark pills, zoom floor 1.035.
- Added kw-real-01-drop-test and kw-real-02-screws-on built from the supplier's own listing video (subtitles/voice removed). Captions: marketing_video/CAPTIONS-REAL.md.
