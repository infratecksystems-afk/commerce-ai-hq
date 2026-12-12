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
| Shopify Admin GraphQL connector | implemented, tested against a mock only; blocked on store credentials |
| Simulated Shopify store | simulated, working |
| Command Center dashboard + API | completed and verified locally |
| Worker loop | verified locally (`worker --once`); not deployed |
| Telegram, cloud deployment, Phase 5 agents | planned |
| AI selling skills (`.claude/skills/`: listing, launch readiness, ad creative, support reply) + tooling register (docs/AI_TOOLING.md) | implemented-untested: skill files tested for format/guardrails; not yet run on the live store (Shopify connector needs reconnect) |
| GitHub marketing skills (14 from coreyhaines31/marketingskills, frontend-design from anthropics/skills), Markdown-only, pinned; shared context `.claude/product-marketing.md` | implemented-untested: format/licence/no-executables tests pass; not yet used on a live page |
