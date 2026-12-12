# Integration capability matrix

Live copy: dashboard -> System Health. Statuses: tested / implemented_untested / simulated / unavailable / blocked.

| Integration | Capability | Status | Note |
|---|---|---|---|
| Wikimedia Pageviews API | monthly demand proxy | implemented_untested | host now allowed in `commerce-ai-hq` env |
| Public web (schema.org JSON-LD) | competitor prices | implemented_untested | robots-aware |
| Google Trends | search interest | unavailable | no official API; import exports with link |
| TikTok Creative Center | trends | unavailable | manual research only |
| Meta Ad Library API | ads | blocked | needs Meta developer app + ID verification |
| Reddit API | discussions | blocked | needs approved app |
| Amazon PA-API | product data | blocked | needs Associates account with sales |
| Shopify Admin GraphQL 2026-10 | read/create draft/archive | blocked | needs dev store app credentials |
| Simulated Shopify | read/create draft/archive | simulated | |
| CJdropshipping / other suppliers | API | blocked | account needed; evaluate in Phase 3 |
| Telegram | command center | blocked | bot token, Phase 6 |
| Anthropic API | AI gateway | implemented_untested | AI disabled by policy |
