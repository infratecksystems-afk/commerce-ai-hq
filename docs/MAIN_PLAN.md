# Commerce AI HQ: the main plan (2026-12-12)

Written for the owner. Every line uses the project's status words:
**verified** (tested and run for real), **implemented-untested** (built and unit-tested, never run for real),
**partial**, **planned** (not built), **blocked** (waiting on something outside the code).

## 1. Where the business stands today

| What | Status | Evidence |
|---|---|---|
| Store "Ma boutique" (to be renamed Kindwater), Basic plan | verified | read-only store query 2026-12-12 17:20 UTC (`store/snapshots/2026-12-12T1720Z.json`) |
| Products: shower head ($39.99 / set $64.99), refill ($16.99 / 2-pack $29.99) | verified | same snapshot: 2 products, 4 variants, 0 photos, stock 0, tagged `verify-before-launch` |
| Orders and revenue | verified: **0 orders, $0** | same snapshot. The store cannot take orders yet (by design) |
| Theme, pages, free US shipping | verified by the store-build thread | `docs/STORE_BUILD.md` |
| Policies | **todo**: only a privacy policy exists and it is in French | same snapshot |
| Payments | unknown to the system: owner-only setting | launch checklist |

**The pricing guard found a real problem:** at the estimated supplier cost plus $3 shipping per order, the single refill
($16.99) leaves about **$3.30** profit and the 2-pack ($29.99) about **$7.34**, both under your own floor ($8 and 15%).
The shower head ($18.51 per order) and starter set ($24.71) clear it. Fix options, for the store thread and you:
raise the single refill to about $22.54 / 2-pack to about $31.08, or sell refills only as a 2-pack or with the head.
Costs are still estimates from supplier search listings; the ~$20 sample order would confirm them.

## 2. What the system can do now

| Part | Status |
|---|---|
| Foundation: database, task queue, policy engine with approvals and emergency stop, memory, AI-cost gateway | verified (unit tests) |
| Research agents: market intelligence, product discovery, competitor, finance, decision, QA | verified on recorded research (5 research passes, 12 opportunities, 6 supplier quotes) |
| Live demand data (Wikipedia pageviews) | verified live 2026-12-12: 4 of 32 watchlist topics collected so far, none rising; the free API rate-limits hard, so the rest fill in over the next runs |
| Shopify connection (Python client): token, reads, draft create/archive/delete | verified live earlier today (PR 6) |
| Store mirror (Shopify agent `sync_store`) | implemented-untested from Python: the query is validated against the live store through the Shopify connector, but this build session's network refuses the store host |
| **Product Management agent (12)**: launch checklist per product | verified on the real store snapshot |
| **Pricing Guard (13)**: margin per SKU, floor check, price-change approvals | verified on the real snapshot; applying a price is implemented-untested (approval-gated, mock-tested only) |
| **Order & Fulfilment Monitor (14)**: unpaid, unshipped, late orders | implemented-untested: logic tested with test orders; the store has no real orders yet |
| **Customer Support Drafts (15)**: classify message, draft reply from store policy, flag sensitive cases | implemented-untested: tested on sample messages; no inbox connected, never sends |
| **Launch checklist**: 13 steps from real store facts, owner confirmations | verified on the real snapshot (2 done, 7 to do, 4 need your confirmation) |
| **Command Center pages**: Overview, Launch Checklist, Live Store, Store Operations | verified locally (screenshots, no console errors) |
| **Telegram command center**: /status /launch /approvals /approve /reject /stop /resume /report, owner chat only | implemented-untested: needs a bot token |
| Daily shift (scheduled morning/evening runs) | implemented-untested, awaiting your Allow |
| Video scripts, selling skills | separate threads/PRs |

Not built (planned): Supplier Intelligence agent with a supplier API, Marketing & Growth, Social Media, Experimentation,
Consumer Behavior, Cybersecurity agent, DevOps agent, a second store. No agent exists only as a name: the dashboard lists
these as "planned" with no numbers.

## 3. The path to the first sale (in order)

| # | Step | Who | Cost |
|---|---|---|---|
| 1 | Merge the combined pull request so main has everything | owner taps approve (auto mode blocks me from merging) | $0 |
| 2 | Order a sample of the shower head + cartridge to confirm facts, photos and real cost | owner approves | ~$20 (estimate) |
| 3 | Rename store to Kindwater, switch language to English, paste the four policy texts from `store/policies/` | owner (admin-only settings) | $0 |
| 4 | Fix refill prices per the pricing guard, add photos from the sample, remove `verify-before-launch` | build/store thread, then owner approves price changes | $0 |
| 5 | Pick the supplier route (AliExpress order per sale, or CJdropshipping account) and set stock/overselling | system prepares, owner approves | per order |
| 6 | Turn on payments (bank details) | owner only | Shopify Basic card rate 2.9% + 30¢ per online sale ([Shopify pricing](https://www.shopify.com/pricing)) |
| 7 | Remove the store password and authorise launch in the Command Center | owner | $0 |
| 8 | Free traffic first: Google free listings + the short videos being written in their own thread | system drafts, owner posts | $0 |
| 9 | After the first orders: order monitor + support drafts run daily; any paid ad test needs a budget approval | system + owner | owner sets budget |

## 4. Running it every day (cloud plan)

Today: the scheduled daily shift (two short cloud sessions a day) is the worker. A session's disk is wiped afterwards,
so the database lives in the project folder (`/mnt/project-files/commerce-ai-hq/data/hq.db`) and
`scripts/shift_cycle.py` copies it in, runs one full cycle (store read, operations agents, schedule), exports the
Command Center snapshot and copies it back. Cost: $0 extra. Status: implemented, run once locally; not yet run by a shift.

When orders start (needs your OK, it is a paid service):

| Option | What it gives | Price (check before buying) |
|---|---|---|
| A. Small VPS (e.g. Hetzner CX22: 2 vCPU, 4 GB) running `worker` + `serve` + `telegram` with Docker | 24/7 order checks every 30 min, live dashboard, Telegram | from €3.79/month at launch in 2024 ([Hetzner](https://www.hetzner.com/pressroom/new-cx-plans)); third-party sites report ~€4.35-4.51 in 2026, unconfirmed |
| B. GitHub Actions schedule running `worker --once` | runs without a server; needs an external database | private repos get a free monthly minutes quota by plan ([GitHub docs](https://docs.github.com/billing/managing-billing-for-your-products/managing-billing-for-github-actions)) |

Recommendation: stay on the daily shift until the first order, then option A. Secrets (Shopify, Telegram) go into the
server's environment, never into chat. Telegram also needs `api.telegram.org` allowed wherever the bot runs.

## 5. Blockers right now

- `wnejeq-hg.myshopify.com` is not on this build session's network allowlist, so the Python store sync can't run here (the Shopify connector can).
- Merging pull requests into main: blocked for me by auto mode; needs your approval.
- Telegram: needs a bot (free, made in Telegram with @BotFather) and its token in the `commerce-ai-hq` environment.
