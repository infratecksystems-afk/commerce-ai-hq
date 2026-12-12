# Changelog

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
