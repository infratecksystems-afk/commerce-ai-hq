# Progress

| Item | Status |
|---|---|
| Repo, schema, DB layer | completed and verified (tests) |
| Task queue (leases, retries, dead letter, idempotency, dependencies, depth limits) | completed and verified |
| Policy engine, modes, approvals, emergency stop | completed and verified |
| Memory with provenance + injection quarantine | completed and verified |
| AI gateway (budgets, cache, ledger) | verified with a fake transport; real API call untested (AI off) |
| Trend analysis, scoring with gates, finance scenarios | completed and verified |
| Market Intelligence scan (Wikimedia) | implemented, untested live: host blocked in build sandbox; allowed in new `commerce-ai-hq` environment |
| Competitor page fetch (robots.txt + JSON-LD) | implemented, unit-tested; not run against a live site |
| Shopify Admin GraphQL connector | verified live 2026-12-12 against `wnejeq-hg` (Ma boutique): token, shop/product/order reads, DRAFT create/archive/delete. Publishing and pricing not exercised (approval-gated). Store still "not ready to sell" (paid plan + payments needed) |
| Simulated Shopify store | simulated, working |
| Command Center dashboard + API | completed and verified locally |
| Worker loop | verified locally (`worker --once`); not deployed |
| Daily shift (scheduled morning + evening runs) | implemented-untested: created, awaiting owner switch-on |
| Telegram, cloud deployment, Phase 5 agents | planned |
| Product research, second pass ($45-90 band) | partial: 3 candidates with sourced retail prices; supplier + US shipping quotes blocked (aliexpress/alibaba/cjdropshipping not reachable from the Default environment) |
| Product research, third pass (supplier quotes) | partial: AliExpress listing-level quotes (unverified) for the seat cushion + lumbar set ($15.33, free shipping, from 7 days) and a hanging double-decker cat bed ($18.99); arched pillow has none. Finance: break-even CAC $36.82 (cushion), $28.71 (perch). All `research_more`: item pages, CJ and Wikimedia blocked; CAC unknown |
| Product research, fourth pass (cushion confirmation) | partial: item page, CJ and Wikimedia still unreachable (www.aliexpress.us, frontend.cjdropshipping.com, wikimedia.org not allowed). With a $38.99 benchmark ad cost per sale the cushion set is `not_viable` at $59.99 (-$2.17/order) and $44.99; decision `reject` (26/100). See research/2026-12-12-fourth-pass-verdict.md |
| Product research, fifth pass (beyond paid social) | partial: no product survives paid ads at $34.55-$40.10 per sale (shower head $44.99 and shower kit $64.99 `not_viable`). Shower head with no ad spend `viable` on paper (+$18.51/order, volume unknown); Fulton insole via Shopify Collective `marginal`. Supplier pages unreachable (login.aliexpress.com redirect). See research/2026-12-12-fifth-pass-verdict.md |
| Kindwater storefront (Shopify) | partial: theme committed not published, products held at 0 stock, policies drafted; see docs/STORE_BUILD.md |
| AI selling skills (`.claude/skills/`: listing, launch readiness, ad creative, support reply) + tooling register (docs/AI_TOOLING.md) | implemented-untested: skill files tested for format/guardrails; not yet run on the live store (Shopify connector needs reconnect) |
| GitHub marketing skills (14 from coreyhaines31/marketingskills, frontend-design from anthropics/skills), Markdown-only, pinned; shared context `.claude/product-marketing.md` | implemented-untested: format/licence/no-executables tests pass; not yet used on a live page |
