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
| Shopify Admin GraphQL 2026-10 | client credentials token | blocked | 2026-12-12: `SHOPIFY_CLIENT_SECRET` not in the `commerce-ai-hq` env (only `SHOPIFY_CLIENT_ID`, `SHOPIFY_SHOP` saved). Not yet known whether this admin-created store allows the grant |
| Shopify Admin GraphQL 2026-10 | read shop info / products | blocked | waits on token; check: `python scripts/shopify_live_check.py` (read-only) |
| Shopify Admin GraphQL 2026-10 | create draft / archive | implemented_untested | mock-tested only; live draft test deferred until reads pass |
| Simulated Shopify | read/create draft/archive | simulated | |
| CJdropshipping / other suppliers | API | blocked | account needed; evaluate in Phase 3 |
| Telegram | command center | blocked | bot token, Phase 6 |
| Anthropic API | AI gateway | implemented_untested | AI disabled by policy |
