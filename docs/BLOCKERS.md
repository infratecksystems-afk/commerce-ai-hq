# Blockers

| Blocker | Needs | Owner action |
|---|---|---|
| Real Shopify store access | all three variables in `commerce-ai-hq` env | done 2026-12-12, live check passed |
| Store host on network allowlist | `wnejeq-hg.myshopify.com` | done 2026-12-12 |
| Live demand data in this build session | `wikimedia.org` was dropped from the `commerce-ai-hq` allowlist on 2026-12-12 | owner re-adds it |
| Selling for real | paid Shopify plan, payment setup, legal checklist, launch approval | later, with cost |
| 24/7 worker | scheduled daily shift covers it for now; VPS ~EUR 4.35-4.51/mo when orders flow (see DAILY_SHIFT.md) | later |
| Supplier API | supplier account (e.g. CJdropshipping) | later |
| Supplier quotes with US shipping | `www.aliexpress.us` (AliExpress item pages redirect there for US shoppers) and `frontend.cjdropshipping.com` (CJ's site redirects there) reachable from a research session; search pages on www.aliexpress.com already work | add those hosts to the `commerce-ai-hq` environment's allowed domains and start research threads on that environment |
| Exact AliExpress item data (2026-12-12 re-check) | the session allowlist has `aliexpress.us` but item pages need `www.aliexpress.us` (with www); `frontend.cjdropshipping.com` and `wikimedia.org` also still refused | owner adds those three exact names to the `commerce-ai-hq` environment's allowed domains; CJ still shows a bot-validation page, so CJ really needs an account + API key |
| Python store sync from build/shift sessions (2026-12-12 17:20 UTC) | `wnejeq-hg.myshopify.com` is not in this session's allowed hosts (refused by the proxy); `www.aliexpress.us`, `frontend.cjdropshipping.com`, `wikimedia.org` now are | owner re-adds `wnejeq-hg.myshopify.com` to the `commerce-ai-hq` environment's allowed domains; meanwhile shifts capture the store with the Shopify connector |
| Telegram command center | bot token + owner chat id in the environment; `api.telegram.org` allowed | owner creates a bot with @BotFather (free) when wanted |
| Merging PRs into main | auto mode blocks the build session from merging | owner approves the merge |
