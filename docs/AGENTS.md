# Agents

Only agents with executable workflows are operational. The dashboard shows the rest as **planned**.

| # | Agent | Status | Workflows |
|---|---|---|---|
| 01 | Master | operational | dispatch_schedule, advance_pipeline, health_check, executive_report |
| 02 | Strategy & Decision | operational | evaluate_opportunity, rank_opportunities |
| 03 | Market Intelligence (+04 trend logic) | operational, data source untested from sandbox | scan_demand, import_signals, add_topic |
| 05 | Product Discovery | operational | discover_from_trend, add_candidate, add_evidence, add_supplier_quote |
| 06 | Competitor Intelligence | operational | observe_page, record_observation, summarize |
| 09 | Financial Intelligence | operational | analyze_opportunity, finance_summary |
| 10 | Shopify Development | operational on simulated store; real store blocked on credentials | capability_check, sync_catalog, create_draft, archive_product |
| 22 | Independent QA | operational | verify_decision |
| 04,07,08,11-21 | others | planned | see `commerce_hq/agents/__init__.py` |

Each agent declares mission, responsibilities, permissions (policy action classes), KPIs and limits in its `SPEC`.
All are Level 1 (deterministic code, $0 AI cost) today.
