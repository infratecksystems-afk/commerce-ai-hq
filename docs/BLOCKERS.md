# Blockers

| Blocker | Needs | Owner action |
|---|---|---|
| Real Shopify store access | Dev store + Dev Dashboard app installed; `SHOPIFY_CLIENT_ID`, `SHOPIFY_CLIENT_SECRET`, `SHOPIFY_SHOP` in the `commerce-ai-hq` environment | in progress |
| Store host on network allowlist | the store's `*.myshopify.com` address | reply with the address |
| Live demand data in this build session | `wikimedia.org` allowed (done in `commerce-ai-hq` env); needs a session on that environment | none |
| Selling for real | paid Shopify plan, payment setup, legal checklist, launch approval | later, with cost |
| 24/7 worker | hosting choice and approval if paid | later |
| Supplier API | supplier account (e.g. CJdropshipping) | later |
| Supplier quotes with US shipping | `www.aliexpress.us` (AliExpress item pages redirect there for US shoppers) and `frontend.cjdropshipping.com` (CJ's site redirects there) reachable from a research session; search pages on www.aliexpress.com already work | add those hosts to the `commerce-ai-hq` environment's allowed domains and start research threads on that environment |
| Exact AliExpress item data (2026-12-12 re-check) | the session allowlist has `aliexpress.us` but item pages need `www.aliexpress.us` (with www); `frontend.cjdropshipping.com` and `wikimedia.org` also still refused | owner adds those three exact names to the `commerce-ai-hq` environment's allowed domains; CJ still shows a bot-validation page, so CJ really needs an account + API key |
