# Changelog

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
- Creator plan (2026-12-13, directive section 8): `docs/marketing/CREATORS.md` lists 27 US home/renter/cleaning creators (all not contacted; follower count sourced for 10, US location for 8), 27 personalised pitches marked DRAFT NOT SENT, Collabs economics (10% commission puts refill and 2-refill orders under the $8 floor at today's prices; every variant under the floor at supplier list cost), gift payback, FTC/TikTok/Instagram disclosure rules, grouped owner approval list. Matches `strategy/KINDWATER_STRATEGY.md` (PR 23). SEO report copied to `docs/marketing/SEO_AUDIT.md`.
- SEO pass on Kindwater (2026-12-13), live content only, all writes read back: shower-filter meta description 161->145 chars and install-guide link in the description; refill SEO title 60->50 chars; gift-guide title tag 68->51 chars; internal links added to 5 guides (install, how-often, chlorine-or-chloramine, softener, choose) so every guide links a product and a sibling guide. No price/variant/theme changes. Report: `/mnt/project-files/commerce-ai-hq/marketing/SEO_AUDIT.md` (keyword map, structured-data gaps, indexing, Merchant Center 'Limited' analysis).
- UX/CRO pass on Kindwater (2026-12-12): live product content only for `shower-filter` (description adds "Which set should I pick?" with the Starter set as the suggested pick, ceiling/built-in head fit caveat, secure checkout + contact line; removed the 1/2-inch thread claim; SEO description mentions the Starter set). No price or variant changes. Theme edits staged on new UNPUBLISHED theme `gid://shopify/OnlineStoreTheme/191926403226` (Starter set note + select link, trust line under buy buttons, FAQ contact via /pages/contact instead of the shop email, thread-size and chloramine wording removed, home Starter CTA deep-links the Starter variant). Not published; needs owner tap. Screenshots: `/mnt/project-files/commerce-ai-hq/store-preview/ux-audit-2026-12-12/`.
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

## 2026-12-12 free sales channels
- Added docs/marketing/FREE_CHANNELS.md and FREE_TRAFFIC_KIT.md.
