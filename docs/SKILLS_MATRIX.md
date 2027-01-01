# Skills matrix and AI workforce evaluation

Updated 2026-12-13 by the "Build skills library and operations" thread. Kindwater is the only commercial priority.
Rule: reuse a skill that already solves the problem; write our own only where nothing fits or Kindwater rules
(claims, approvals, $8 and 15% floor) must be built in. Our own skills carry Purpose, Methodology, Approved tools,
Procedure, Sources, Quality checklist, KPIs and Limitations (`tests/test_skills.py` checks this).

## Capability -> skill map (owner directive section 1)

"Own" = written for Kindwater in `.claude/skills/`. "Vendored" = third-party Markdown in `.claude/skills/` (reviewed,
see docs/AI_TOOLING.md). "Account" = plugin/connector skill on the owner's claude.ai account. Status: how far the
method has actually been used on Kindwater.

| # | Capability | Skill(s) | Status |
|---|---|---|---|
| 1 | E-commerce growth strategy | Own `growth-strategy`; Account marketing:campaign-plan | written, first use by strategy thread (PR 23) |
| 2 | Shopify development and optimization | Own `shopify-product-listing`, `store-launch-readiness`; Account Shopify admin-graphql, editing-themes, admin-pages | verified (store built and launched Dec 12) |
| 3 | Conversion rate optimization | Own `ux-usability-audit`; Vendored `cro`, `popups` | used Dec 12 (store review PR 21); new skill written |
| 4 | Customer acquisition / growth marketing | Own `growth-strategy`, `merchant-center-feed`, `creator-affiliate`; Vendored `social` | partly used (free Google listings, Collabs 10%) |
| 5 | Consumer behavior and purchasing psychology | Vendored `marketing-psychology`; Own `customer-voice-research` | written |
| 6 | Direct-response copywriting | Vendored `copywriting`, `copy-editing` | used (store copy) |
| 7 | Commercial product photography | Own `product-photography`; Vendored `image` | written; waits for the sample |
| 8 | Professional video production | Own `product-photography` (video section), `ai-video-production` (generated clips, 2026-12-13); Vendored `video` | used (PR 19 videos); AI clip pipeline implemented, waits on a video tool |
| 9 | Graphic design and creative direction | Own `product-photography`; Vendored `frontend-design`, `image`; Canva | used |
| 10 | UX/UI design and usability testing | Own `ux-usability-audit`; Vendored `frontend-design` | written |
| 11 | Technical and commercial SEO | Own `merchant-center-feed`; Vendored `seo-audit`, `schema`, `ai-seo` | used (guides, SEO titles) |
| 12 | Google Merchant Center optimization | Own `merchant-center-feed` | written; 4 products accepted "Limited" (no GTIN) |
| 13 | Social media intelligence | Own `customer-voice-research`; Vendored `social` | written |
| 14 | Short-form video marketing | Vendored `video`, `social`, `ad-creative`; Own `ad-creative-pack` | used (TikTok video 1 posted by owner) |
| 15 | Influencer and affiliate marketing | Own `creator-affiliate` | written; Collabs open at 10% |
| 16 | Email lifecycle marketing | Own `retention-lifecycle`; Vendored `emails` | drafts exist (marketing/EMAILS.md) |
| 17 | Customer relationship management | Own `retention-lifecycle` | written; no customers yet |
| 18 | Customer retention and lifetime value | Own `retention-lifecycle`, `offer-economics` | written |
| 19 | Product merchandising | Own `offer-economics`, `shopify-product-listing` | used (starter set box) |
| 20 | Offer engineering and bundling | Own `offer-economics`; Vendored `offers` | written; strategy thread applying it |
| 21 | Competitor intelligence | Own `customer-voice-research`; Account marketing:competitive-brief | used (PR 17) |
| 22 | Market research | Own `customer-voice-research`; Account deep-research | written |
| 23 | Data analytics and forecasting | Own `business-intelligence`; code `commerce_hq/bi.py` | verified (ShopifyQL read 2026-12-13) |
| 24 | Financial intelligence | Own `offer-economics`; agents Financial Intelligence + Pricing Guard | running; Pricing Guard costs stale on main |
| 25 | Supplier negotiation | Own `supplier-fulfillment-qc` | written |
| 26 | Quality control | Own `supplier-fulfillment-qc` | written; no sample yet |
| 27 | Fulfillment management | Own `supplier-fulfillment-qc`; agent Order Monitor | implemented; 0 orders |
| 28 | Customer service | Own `customer-support-reply`; agent Support Drafts | implemented-untested |
| 29 | AI workforce management | Own `ai-workforce-ops`; code `commerce_hq/ops.py` | verified on the real DB |
| 30 | Cybersecurity and privacy | Own `security-privacy-review`; Account `security-review` | written; used for this review |
| 31 | Business process automation | Own `ai-workforce-ops`; shift playbook + `scripts/shift_cycle.py` | running twice daily |

Own skills (16): `ai-workforce-ops`, `business-intelligence`, `security-privacy-review`, `growth-strategy`,
`customer-voice-research`, `offer-economics`, `ux-usability-audit`, `product-photography`, `merchant-center-feed`,
`creator-affiliate`, `retention-lifecycle`, `supplier-fulfillment-qc`, `shopify-product-listing`, `store-launch-readiness`,
`ad-creative-pack`, `customer-support-reply`.

Not built on purpose: separate skills per capability where one method covers several (e.g. CRM + retention + LTV),
new agents for these areas (threads with skills do the work at lower cost), paid tools.

### Security review of external sources (this round)
No new external skill, plugin, app or package was installed. All 12 new skills were written in-house from public
documentation (links in each skill). Sources were opened by web search on 2026-12-13 for Core Web Vitals thresholds,
FTC reviews rule, FTC influencer disclosures, Merchant Center identifiers, Shopify test orders, Shopify Subscriptions and
Baymard; the other links are standard references not re-opened this session.

## Agent performance evaluation (owner directive section 14)

Measured from task history in the persistent DB (2026-12-13 ~01:10 UTC) and `python -m commerce_hq ops-review`.
"Works" means done tasks with results, not activity.

| Agent | Evidence | Verdict | Action taken / needed |
|---|---|---|---|
| Master, Financial, Product Mgmt, Order Monitor | done tasks every shift, 0 failures | keep | none |
| Pricing Guard | runs every shift, 0 failures | **output wrong**: costs on main are Dec 12 snippet estimates | merge one of PR 13 (sale prices) / PR 16 (list prices); list prices are the safe basis after Dec 13 |
| Shopify Development | 1 done, 2 dead (network refused store host) | failing, has a working fallback | network failures no longer retried; hourly sync jobs paused; shifts use the connector capture |
| Product Discovery, Market Intel, Decision, Competitor | 82 / 2 / 13 / 15 done on Dec 12 | finished their job (picked Kindwater) | new-product scheduled jobs paused; agents kept for a future store |
| Independent QA | 0 tasks ever | never used | no action; reconsider when product drafts are created again |
| Support Drafts | 0 tasks | waiting for first customer message | none |

## Duplicate and stalled work found (2026-12-13)

1. **Two PRs set different supplier costs** (PR 13: sale prices $11.89/$5.79; PR 16: list prices $25.15/$12.25). Neither is
   merged, so the Pricing Guard uses older estimates and raises below-margin alerts based on wrong numbers. Needs one merge
   decision (recommend PR 16's list-price basis, as the sale ends Dec 13 11:59 PM ET).
2. **12 open PRs** (11, 13-23), the oldest from Dec 12 17:12 UTC. Work merged nowhere is invisible to the shifts, which run
   from main. The launch playbook's lesson "merge each phase's PRs" is not yet followed.
3. **Shift playbook still sent the morning run to look for new products** although Kindwater is the only priority: changed
   to a Kindwater P0-P3 work queue (docs/OPERATIONS.md).
4. **Shopify hourly sync jobs failed every shift** against a blocked host: stopped retrying, alert raised once (P2).
5. **Shift playbook edits in two places** (project folder copy and docs/SHIFT_PLAYBOOK.md, also changed by PR 15): keep both
   in sync when merging.
6. **Price-revert scheduled task** (Dec 13 11:40 PM ET) needed the owner's Allow tap; check it is on before the sale ends.
