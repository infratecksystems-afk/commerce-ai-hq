# Commerce AI HQ

An AI-run e-commerce operating system: specialised agents find product opportunities from real public data,
check them against money and safety rules, and (only with the owner's approval) run Shopify stores.

Completely separate from InfraTeck AI HQ: own repository, database, environment, credentials and memory.

## Status (2026-12-12)
Phase 1 foundation is built and tested. **No live store, no sales, no spend.** See `docs/PROGRESS.md`.

## Quick start
```bash
pip install -r requirements.txt
python -m commerce_hq init                 # create data/commerce_hq.db with safe defaults
python -m commerce_hq worker --once        # one cycle: schedule -> agents -> results
python -m commerce_hq serve                # Command Center on http://127.0.0.1:8040
python -m pytest -q tests                  # test suite
```
Load researched candidates (every item needs a source link): `python -m commerce_hq import research/<file>.json`.

## Layout
| Path | What |
|---|---|
| `commerce_hq/schema.sql`, `db.py` | database (SQLite now, Postgres-ready) |
| `commerce_hq/taskqueue.py` | persistent queue: leases, retries, dead letters, idempotency, dependencies, delegation limits |
| `commerce_hq/policy.py` | operating modes, action classes, approvals, emergency stop |
| `commerce_hq/memory.py` | organisational memory with provenance and prompt-injection quarantine |
| `commerce_hq/ai_gateway.py` | model routing, budgets, cache, cost ledger (AI off by default) |
| `commerce_hq/agents/` | the 8 operational agents |
| `commerce_hq/trends.py`, `scoring.py`, `finance_model.py` | analysis engines (pure functions) |
| `commerce_hq/connectors/` | Wikimedia pageviews, compliant web fetch, Shopify (real + simulated) |
| `commerce_hq/api.py`, `dashboard/` | Command Center API and web dashboard |
| `docs/` | architecture, agents, policies, blockers, progress |
