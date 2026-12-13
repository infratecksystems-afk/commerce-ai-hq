# Capability inventory

Taken 2026-12-13 01:00-01:40 UTC by the "Build skills library and operations" thread. Evidence for agent activity comes
from the persistent database (`/mnt/project-files/commerce-ai-hq/data/hq.db`, copied and read 2026-12-13 ~01:10 UTC).
Status words follow CLAUDE.md. Kindwater is the only commercial priority (owner directive 2026-12-13).

## 1. Agents in the code (`commerce_hq/agents/`)

| # | Agent | Task history (done / dead) | Last success (UTC) | Verdict |
|---|---|---|---|---|
| 1 | Master | 8 / 0 | 2026-12-12 23:16 | verified: dispatch, health check, report run in shifts |
| 2 | Decision | 13 / 0 | 2026-12-12 23:16 | verified, but its product-ranking work is no longer needed (single product) |
| 3 | Market Intelligence | 2 / 0 (+1 cancelled) | 2026-12-12 23:16 | verified; demand scan is for new products: paused (see SKILLS_MATRIX) |
| 5 | Product Discovery | 82 / 0 | 2026-12-12 17:19 | verified on 5 research passes; idle since Kindwater was chosen |
| 6 | Competitor Intelligence | 15 / 0 | 2026-12-12 17:19 | verified (research imports); Kindwater competitor work now lives in research files/PR 17 |
| 9 | Financial Intelligence | 12 / 0 | 2026-12-12 23:16 | verified |
| 10 | Shopify Development | 1 / 2 | 2026-12-12 23:16 | **failing**: direct Admin API sync is refused by the network (store host not allowed); shifts use the Shopify connector capture instead |
| QA | Independent QA | 0 / 0 | never | **never ran**: registered, no workflow calls it |
| 12 | Product Management | 5 / 0 | 2026-12-12 23:16 | verified (catalog audit findings) |
| 13 | Pricing Guard | 5 / 0 | 2026-12-12 23:16 | runs, but **judges with stale snippet costs** on main; PR 13 and PR 16 each fix `store/costs.json` differently and neither is merged |
| 14 | Order Monitor | 5 / 0 | 2026-12-12 23:16 | verified on 0 orders; now skips Shopify test orders |
| 15 | Support Drafts | 0 / 0 | never | never ran: no customer message yet (expected) |

Planned agents (no code, shown only as planned): Emerging Trends, Consumer Behavior, Supplier Intelligence, Branding,
Marketing & Growth, Social Media, Experimentation, Cybersecurity, DevOps, AI R&D (`agents/__init__.py`).
In practice that work is done by project threads using skills, which is cheaper than new agents.

## 2. Skills in the repo (`.claude/skills/`, loaded by every session on this repo)

- Our own (16): 4 from PR 3 (`shopify-product-listing`, `store-launch-readiness`, `ad-creative-pack`, `customer-support-reply`)
  and 12 added 2026-12-13 (see docs/SKILLS_MATRIX.md). Each has Purpose, Methodology, Approved tools, Procedure, Sources,
  Quality checklist, KPIs, Limitations (enforced by `tests/test_skills.py`).
- Vendored, Markdown only (15): 14 from coreyhaines31/marketingskills (MIT) + `frontend-design` from anthropics/skills
  (Apache-2.0); pinned in `.claude/skills/VENDORED.md`, reviewed in docs/AI_TOOLING.md.

## 3. Account plugins and skills available to sessions (not in the repo)

Marketing plugin (campaign-plan, content-creation, competitive-brief, email-sequence, seo-audit, brand-review,
performance-report), Sales plugin (customer-voice, competitive-intelligence, ...), Engineering plugin (code-review,
testing-strategy, incident-response, documentation), Superpowers (planning, TDD, debugging, verification), skill-creator,
document skills (docx, xlsx, pptx, pdf), dataviz, deep-research, Cloudflare `web-perf`, Shopify connector skills
(admin-graphql incl. analytics/ShopifyQL, editing-themes, admin-pages). Databricks, Neon, Cloudflare app skills: not relevant
to Kindwater; not used.

## 4. Connectors and tools

| Tool | Used for | Status |
|---|---|---|
| Shopify connector | products, orders, ShopifyQL analytics (sessions, conversion, referrers), themes | verified 2026-12-13 (ShopifyQL sessions query returned data) |
| Shopify Admin API app "Commerce AI HQ" | Python sync | blocked from cloud sessions: wnejeq-hg.myshopify.com not on the network allowlist |
| Canva | layouts, images | implemented; AI credits ran out 2026-12-12 |
| Claude in Chrome (owner's browser) | AliExpress reading, Shopify admin pages | verified (owner's computer only) |
| Claude Docs / Artifacts | owner docs, overview page | verified |
| Gmail, Zoho Mail | support drafts | implemented-untested |
| Google Drive, Zapier, Figma | not used yet | available |
| Neon, ThunderPhone | not needed (SQLite is enough; phone agents bill per call) | rejected for now |
| Telegram bot (`commerce_hq/telegram.py`) | owner alerts and commands | **blocked**: no TELEGRAM_BOT_TOKEN / TELEGRAM_OWNER_CHAT_ID, and api.telegram.org is not allowed by the network |
| Playwright + Chromium | screenshots, Lighthouse | available; store host blocked, so screenshots go through the connector or owner's browser |

## 5. Scheduled work

| Task | When (ET) | State |
|---|---|---|
| Commerce morning shift | daily 7:47 AM | on; reads shift/PLAYBOOK.md |
| Commerce evening check | daily 6:13 PM | on |
| Price revert before supplier sale ends | Dec 13 11:40 PM | needed the owner's Allow tap (last known: off) |

## 6. Gaps found

1. No working owner alert channel (Telegram blocked) -> alerts appear in the shift report until the owner sets it up.
2. Pricing Guard runs on stale costs because two open PRs disagree on costs (see SKILLS_MATRIX "Duplicate and stalled work").
3. No measured business figures before today -> `commerce_hq/bi.py` + ShopifyQL capture added.
4. Morning shift was still told to hunt new products -> playbook now runs a Kindwater P0-P3 queue.
5. Shopify hourly sync jobs fail every shift -> network-policy failures are no longer retried; jobs paused.
