# Changelog

## Unreleased (2027-01-01) First AI product clips from Canva
- Canva create-video (H3 Max, guide `generic`, 768p, 10 s, 9:16, reference asset MAHdpGYJfzg) made 3 clips, then refused the 4th request with `quota_exceeded` (resets 2027-02-01 UTC). $0 spent.
- KWV-013 shower running: take 1 rejected, take 2 **pass** -> project files `marketing/videos/ai-real/kw-ai-02-running.mp4` (+ qc JSON, contact sheet). KWV-012 install: take 1 rejected. KWV-014 cartridge: not generated.
- QC records: `marketing_video/ai_clips/results/2027-01-01/*.qc.json`; rejected takes kept in project files `marketing/videos/ai-real/rejected/`.
- docs/marketing/AI_VIDEO_WORKFLOW.md: Canva run notes and what to change next time; content-log rows KWV-012..014 updated.

## Unreleased (2026-12-13) AI video production workflow
- `marketing_video/ai_clips/shots.json`: product must-match list from the real Shopify photos, negative prompt, three shot specs (KWV-012..014).
- `marketing_video/ai_clips/qc.py`: `finish` (1080x1920, 30 fps, H.264, max 12 s, no metadata) and `check` (spec check, contact sheet, qc JSON with `needs-visual-review`, `simulated=1`).
- docs/marketing/AI_VIDEO_WORKFLOW.md (steps, content rules, tool/credit table checked 2026-12-13); skill `ai-video-production`; content-log rows KWV-012..014 planned.
- tests/test_ai_clips.py.

## Unreleased (2026-12-13) Integration of open PRs 11, 13-24
- One branch merges PRs 11, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24 into main.
- `store/costs.json`: PR 13 (sale-price costs, verified) and PR 16 (list-price costs, estimate) clashed; kept PR 16 list prices ($25.15 filter / $12.25 cartridge) because the supplier sale ends 2026-12-13 23:59 ET and the live safe prices were set for list cost. The PR 13 entry below is superseded on this point.
- `store/policies/refund.html`, `shipping.html`: kept PR 16 wording (the launch thread pasted the live policies). `docs/marketing/VIDEO_WEEK_1.md`: kept PR 14 (inline-filter rewrite).
- Docs logs (CHANGELOG, PROGRESS, TEST_RESULTS) combined from all branches.

## Unreleased (2026-12-12) Supplier confirmed
- Supplier read on its own page (owner's Chrome, ship to Virginia): AliExpress 3256809230136700, Bathware Specialty Store (Choice). 20-stage inline shower filter $11.89 and refill cartridge $5.79 (sale to Dec 13; list $25.15 / $12.25), free shipping, Dec 21-28. Record: `research/2026-12-12-supplier-confirmation.md`.
- `store/costs.json`: costs now `verified` from the supplier page (sale price, est. 6% tax), replacing search-snippet estimates.
- Shopify (live): products renamed and rewritten to match the listing: "Kindwater Shower Filter" (variants "Shower filter", "Starter set (filter + 2 extra cartridges)"), refill copy updated. Prices unchanged; still 0 stock and tagged verify-before-launch. Supplier photos not used (copied-brand images).
- Shopify (live, owner's decision): 2 clean supplier photos on the shower filter, 1 on the refill, alt text marked "supplier photo"; 6 images left out (Amazon logo, claim text, duplicates). See the supplier confirmation record.
- Tests: pricing-guard test follows the verified costs; new test keeps the estimated-cost flag covered.
## 0.2.1 (2026-12-12) Owner overview page
- `docs/overview/index.html`: one-page, plain-words overview for the owner (order flow, agents by real status, daily shifts, on/off switches, money per sale, owner steps). Published as artifact https://claude.ai/artifact/HXeV3uQqJru6ewse67zYVx. Live facts sit in one JSON block.
- Shift playbook: new OWNER OVERVIEW PAGE step; shifts refresh only that JSON block with real numbers.
## Unreleased (2026-12-12) Launch
- `store/costs.json`: cost basis moved to the confirmed supplier's non-sale list prices (free US shipping); test expectations updated.
- `docs/LAUNCH.md`: purchase blockers checked live, margin table at list cost, safe prices proposed (set $69.99, refill $24.99, 2-pack $38.99).
## Unreleased (2026-12-12) Short videos made in code
- Native style mode (`"style": "native"` in edits.json): TikTok-app text boxes, no progress bar or designed end card, light handheld drift, film grain, supplier CG leaves cropped out. 3 native videos (owner said the pro set looked AI-made).
- Edited shorts 4-6 (3 things before you buy, new head or filter, chlorine or chloramine). `docs/marketing/CREATIVE_STUDIO.md` (creative brief, visual identity, shot list, phone guide) and `docs/marketing/CONTENT_ENGINE.md` (pipeline, asset ids KWV-###, UTM links, results log `content-log.csv`).
- Edited shorts (`edit.html`, `edits.json`, `render-edits.js`): real supplier photos with zooms and callouts, an AI shower clip (Canva) with its water sound, word-pop captions, end card. 3 videos (15/15/13 s), captions in `CAPTIONS-PRO.md`.
- `marketing_video/`: code-rendered vertical videos (HTML + Playwright + ffmpeg). Week-1 videos 1-3 rendered (21/24/30 s, 1080x1920, silent AAC), captions in `marketing_video/CAPTIONS.md`. No prices, sourced claims only, no AI imagery.
## Unreleased (2026-12-13) Store review
- Shopper walk-through of the live store (`docs/STORE_REVIEW_2026-12-13.md`): guide articles get real photos (placeholder T-shirt removed), SEO titles on contact/shipping/returns pages, home hero switched to the real fitted-filter photo (new `split` layout in `kw-hero`), footer Help menu, empty social links removed. Theme changes committed on 191926403226, published 2026-12-13 00:28 UTC (owner tap).
## Unreleased (2026-12-13) Store launch playbook
- `docs/STORE_LAUNCH_PLAYBOOK.md`: honest review of the Dec 12 Kindwater launch, the 13 AI roles, phases 0-11 with owner taps and Chrome/extension steps, owner-only steps, tool limits, fastest order, and a starter brief for the next store. Copy in project files `commerce-ai-hq/playbook/` and as a shareable doc.
## 0.2.1 (2026-12-13) Kindwater strategy, offers and experiment register
- `docs/strategy/KINDWATER_STRATEGY.md`: CEO verdict (no defensible advantage today), positioning, profit per offer at sale and list supplier cost, break-even and cash flow, top 10 opportunities, 7-day sprint, grouped owner approvals.
- `docs/strategy/CUSTOMER_LANGUAGE.md` + `research/strategy/customer_language.json`: customer-language database v1 (evidence vs hypothesis, sourced).
- `commerce_hq/offers.py` + `research/strategy/offer_inputs.json`: offer economics, $8/15% floor check, lowest safe price.
- `commerce_hq/experiments.py` + `research/strategy/experiments.json` + `docs/strategy/EXPERIMENTS.md`: ICE-ranked experiment register (10 entries).
## 0.3.0 (2026-12-13) Skill library and daily operations
- Skill library: 12 new skills (`ai-workforce-ops`, `business-intelligence`, `security-privacy-review`, `growth-strategy`, `customer-voice-research`,
  `offer-economics`, `ux-usability-audit`, `product-photography`, `merchant-center-feed`, `creator-affiliate`, `retention-lifecycle`,
  `supplier-fulfillment-qc`); the 4 earlier own skills gain Purpose/Methodology/Sources/Quality checklist/KPIs/Limitations sections.
- docs/CAPABILITY_INVENTORY.md, docs/SKILLS_MATRIX.md (31 capabilities -> skills, agent evaluation, duplicate/stalled work), docs/OPERATIONS.md.
- Schema v3: `alerts` table; `store_orders.test` and `source_name` columns (added to existing DBs on init). STORE_QUERY reads `test`, `sourceName`.
- `commerce_hq/ops.py`: P0-P3 labels, deduplicated alerts, Telegram delivery once per alert, duplicate-task cancel, stalled tasks, agent scorecards.
- `commerce_hq/bi.py`: business report with verified / estimate / unavailable / not_applicable per metric; ShopifyQL metrics capture; tracking register.
- Test orders excluded from revenue (`store_state.money`), the BI report and the Order Monitor.
- Runtime: failures caused by the network allowlist are dead-lettered at once instead of retried.
- `scripts/shift_cycle.py`: `--metrics`, `--slot` (idempotency keys per run), ops review + alert delivery + BI summary in its output.
- CLI: `ops-review`, `bi-report [--metrics F] [--md]`, `telegram-test`, `schedule [JOB on|off]`. Telegram: `/alerts` command, `self_test()`.
- Shift playbook (project folder + docs/SHIFT_PLAYBOOK.md): Kindwater P0-P3 work queue; metrics + operations review step.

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
- Competitor and market analysis (`research/2026-12-12-competitor-analysis.md`): same-type filters at $29.95 (refill $13.95) with 2-5 day shipping; Kindwater $39.99 / refill $24.99, 10-20 days. Pricing options with profit per order at supplier sale and normal cost. Found the live store showing all variants sold out (fixed by the launch thread ~19:40 UTC, verified via cart + shipping-rates). Product copy: "Honest pricing on refills" -> "Refills whenever you need them". Policy drafts: "shower head" -> "shower filter".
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
## Unreleased (2026-12-12)
- Marketing: first week of original short-video scripts for Kindwater (`docs/marketing/VIDEO_WEEK_1.md`), with AI-label and claims rules. Drafts only.

## 0.1.0 (2026-12-12)
- Foundation: schema, queue, policy, memory, AI gateway, 8 operational agents, Command Center API + dashboard, CLI, research import, snapshot export, CI, Dockerfile, docs.

## 2026-12-12 Daily shift
- Added two scheduled tasks (morning shift 7:47 AM ET, evening check 6:13 PM ET) and their playbook (`docs/DAILY_SHIFT.md`, `docs/SHIFT_PLAYBOOK.md`); shift log in project files. Implemented-untested: waiting for owner approval to switch on.

## 2026-12-12 free sales channels
- Added docs/marketing/FREE_CHANNELS.md and FREE_TRAFFIC_KIT.md.
## 2026-12-13 (video thread, real footage)
- marketing_video: supplier clip support (clipDir/frames, supplier clips picture-only), native chips on dark pills, zoom floor 1.035.
- Added kw-real-01-drop-test and kw-real-02-screws-on built from the supplier's own listing video (subtitles/voice removed). Captions: marketing_video/CAPTIONS-REAL.md.
## 2026-12-12 Supplier alternatives
- Research `research/2026-12-12-supplier-alternatives.md`: no verified drop-ship source beats the current supplier on everyday price; US-warehouse AliExpress listings are tiny-stock and dearer; Alibaba bulk is borderline on filters and fails on refills. CJ blocked by human verification.
