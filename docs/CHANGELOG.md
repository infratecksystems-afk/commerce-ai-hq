# Changelog

## 0.1.2 (2026-12-12)
- Live Shopify check passed on `wnejeq-hg` (Ma boutique): client credentials token, shop info, products, orders count, sales channels.
- `shopify_live_check.py --draft-test`: creates one "[TEST]" DRAFT product, reads it back, archives and deletes it. Ran live: passed, store left with 0 products.
- Seeded Shopify capability statuses updated to tested.

## 0.1.1 (2026-12-12)
- `scripts/shopify_live_check.py`: read-only live check (env vars, client credentials token, shop info, products); never prints the secret.
- Shopify connector: `shop_info()` read query; token errors now include Shopify's own error text (secret masked).
- First live attempt: blocked, `SHOPIFY_CLIENT_SECRET` not in the `commerce-ai-hq` environment. Store host reachable.

## 0.1.0 (2026-12-12)
- Foundation: schema, queue, policy, memory, AI gateway, 8 operational agents, Command Center API + dashboard, CLI, research import, snapshot export, CI, Dockerfile, docs.
