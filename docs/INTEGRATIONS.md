# Integration capability matrix

Live copy: dashboard -> System Health. Statuses: tested / implemented_untested / simulated / unavailable / blocked.

| Integration | Capability | Status | Note |
|---|---|---|---|
| Wikimedia Pageviews API | monthly demand proxy | blocked | 2026-12-12: `wikimedia.org` is no longer in the `commerce-ai-hq` env allowlist (was added earlier); re-add to use live demand data |
| Public web (schema.org JSON-LD) | competitor prices | implemented_untested | robots-aware |
| Google Trends | search interest | unavailable | no official API; import exports with link |
| TikTok Creative Center | trends | unavailable | manual research only |
| Meta Ad Library API | ads | blocked | needs Meta developer app + ID verification |
| Reddit API | discussions | blocked | needs approved app |
| Amazon PA-API | product data | blocked | needs Associates account with sales |
| Shopify store host `wnejeq-hg.myshopify.com` | network reachability | tested | 2026-12-12: host allowed in `commerce-ai-hq` env; OAuth endpoint answers (HTTP 400 `invalid_request` to a deliberately secret-less probe) |
| Shopify Admin GraphQL 2026-10 | client credentials token | tested | 2026-12-12 ~16:25 UTC: token granted for `wnejeq-hg` (admin-created trial store, not a dev store); the store-org caveat did not apply |
| Shopify Admin GraphQL 2026-10 | read shop info (name, plan, currency, locations) | tested | "Ma boutique", USD, plan displayName "Basic", partnerDevelopment false, 1 active location |
| Shopify Admin GraphQL 2026-10 | read products | tested | 0 products in store |
| Shopify Admin GraphQL 2026-10 | read orders count / sales channels | tested | 0 orders; channels Online Store, Shop, Point of Sale |
| Shopify Admin GraphQL 2026-10 | create DRAFT product / read back / archive / delete | tested | `--draft-test`: one "[TEST]" draft created, read back as DRAFT, archived, deleted (store back to 0 products). Never published, no price |
| Shopify Admin GraphQL 2026-10 | publish / set price / inventory / orders write | implemented_untested or not built | approval-gated; not exercised |
| Simulated Shopify | read/create draft/archive | simulated | |
| CJdropshipping / other suppliers | API | blocked | account needed; evaluate in Phase 3 |
| Telegram | command center | blocked | bot token, Phase 6 |
| Anthropic API | AI gateway | implemented_untested | AI disabled by policy |
