# Agents

Only agents with executable workflows are operational. The dashboard shows the rest as **planned**.

| # | Agent | Status | Workflows |
|---|---|---|---|
| 01 | Master | operational | dispatch_schedule, advance_pipeline, health_check, executive_report |
| 02 | Strategy & Decision | operational | evaluate_opportunity, rank_opportunities |
| 03 | Market Intelligence (+04 trend logic) | operational; Wikimedia source verified live 2026-12-12 (429 retry + spacing added) | scan_demand, import_signals, add_topic |
| 05 | Product Discovery | operational | discover_from_trend, add_candidate, add_evidence, add_supplier_quote |
| 06 | Competitor Intelligence | operational | observe_page, record_observation, summarize |
| 09 | Financial Intelligence | operational | analyze_opportunity, finance_summary |
| 10 | Shopify Development | operational; real store verified live (PR 6); `sync_store` implemented-untested from Python (store host not allowed in build sessions) | sync_store, capability_check, sync_catalog, create_draft, archive_product |
| 12 | Product Management | operational; verified on the real store snapshot | audit_catalog |
| 13 | Pricing Guard | operational; checks verified on the real snapshot; apply_price approval-gated, mock-tested | check_prices, propose_price, apply_price |
| 14 | Order & Fulfilment Monitor | implemented-untested (no real orders yet); alerts only | scan_orders |
| 15 | Customer Support Drafts | implemented-untested (no inbox connected); drafts only, never sends | draft_reply |
| 22 | Independent QA | operational in code; 0 tasks in the persistent DB (never called in practice, 2026-12-13) | verify_decision |
| 04,07,08,11,16-21 | others | planned | see `commerce_hq/agents/__init__.py` |

Performance evaluation from real task history: docs/SKILLS_MATRIX.md. Daily operations: docs/OPERATIONS.md.

Telegram command center (`commerce_hq/telegram.py`) is an owner interface, not an agent: implemented-untested, needs a bot token.

Each agent declares mission, responsibilities, permissions (policy action classes), KPIs and limits in its `SPEC`.
All are Level 1 (deterministic code, $0 AI cost) today.
