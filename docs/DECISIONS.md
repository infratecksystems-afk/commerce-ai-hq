# Technical and business decisions

- 2026-12-12 **Python + FastAPI + SQLite + table queue.** Fewest moving parts that meet the reliability needs. Postgres when deployed.
- 2026-12-12 **AI off by default.** Phase-1 agents are deterministic; every future AI call goes through budgets. Saves money until AI adds measurable value.
- 2026-12-12 **Wikipedia pageviews as the first automated demand source.** Official, free, keyless, auditable. It is a proxy for interest, never presented as sales.
- 2026-12-12 **No Google Trends scraping.** No official API; exports can be imported with a link instead.
- 2026-12-12 **Shopify auth = Dev Dashboard app + client credentials grant**, Admin GraphQL `2026-10`. Legacy custom apps can no longer be created.
- 2026-12-12 **Owner priority: money soon.** Breadth of agents is paused after the foundation; validation and a first store come first.
- 2026-12-12 **Scoring weights** are the brief's initial hypotheses; to be recalibrated against real test outcomes.
- 2026-12-12 **Daily shift instead of an always-on host for now.** Two scheduled Claude runs a day (no extra hosting cost) until there are orders to watch; then a ~EUR 4.5/month VPS, with owner approval.
- 2026-12-12 **Integrate open PRs 2-10 into one branch** instead of merging each: stacked research PRs and four docs-conflicting PRs; one tested branch is simpler for the owner to approve. Auto mode blocks the build session from merging.
- 2026-12-12 **Next slice = store operations** (product audit, pricing guard, order monitor, support drafts, launch checklist) before marketing agents: the store exists; the shortest path to a first sale is knowing exactly what blocks it and protecting margin.
- 2026-12-12 **Persistent DB in the project folder**, copied in/out by `scripts/shift_cycle.py`: cloud sessions are wiped; SQLite must not run on a network mount; $0 until orders justify a server.
