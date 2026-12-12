# Blockers

| Blocker | Needs | Owner action |
|---|---|---|
| Real Shopify store access | `SHOPIFY_CLIENT_SECRET` environment variable in the `commerce-ai-hq` environment (ID and shop are saved; secret missing as of 2026-12-12 16:15 UTC) | owner adds variable, then a new session runs `scripts/shopify_live_check.py` |
| Store host on network allowlist | `wnejeq-hg.myshopify.com` | done 2026-12-12 |
| Live demand data in this build session | `wikimedia.org` was dropped from the `commerce-ai-hq` allowlist on 2026-12-12 | owner re-adds it |
| Selling for real | paid Shopify plan, payment setup, legal checklist, launch approval | later, with cost |
| 24/7 worker | hosting choice and approval if paid | later |
| Supplier API | supplier account (e.g. CJdropshipping) | later |
