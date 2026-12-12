# Security

- Secrets only in environment variables of the `commerce-ai-hq` cloud environment / deployment secret store. Never in git, chat, or the DB.
- Owner writes to the API need `COMMERCE_HQ_OWNER_TOKEN` (or localhost if unset). Reads should sit behind auth when deployed.
- Least privilege: Shopify scopes `read_products, write_products, read_inventory, write_inventory`; orders later; no customer PII scopes until needed.
- Policy engine: deny unknown actions; forbidden list (change limits, disable security, escalate permissions, delete records).
- Untrusted content: web pages, supplier/customer messages are data. Injection patterns are quarantined in memory.
- Web collection: https only, robots.txt honoured, 5 s per-host rate limit, 2 MB cap, facts only (no copied text/images/branding).
- Audit: every action in `activity`, every catalog change in `catalog_changes`, every approval with who/when.
- Dependencies: fastapi, uvicorn, httpx, anthropic, pytest (pinned minimums in requirements.txt). Review before adding.
