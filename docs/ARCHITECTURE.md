# Architecture

**Choice:** one Python service + one database. Simplest thing that is reliable; no Redis, no Kubernetes.

```
 owner (dashboard / Telegram later)
        |  owner token
   FastAPI Command Center  ── reads ──>  SQLite (Postgres in Phase 7)
        |                                   ^
        | enqueue                           | all state: tasks, signals, opportunities,
        v                                   | evidence, decisions, approvals, ledger
   Worker loop (python -m commerce_hq worker) ┘
     1 heartbeat  2 Master dispatches due schedule (idempotent per time slot)
     3 claim task atomically -> agent handler -> policy guard -> result / retry / dead-letter
```

## Why these pieces
| Need | Choice | Why |
|---|---|---|
| Language | Python 3.13 | analysis-heavy work, matches owner's existing stack |
| API/UI | FastAPI + plain JS | no build step, works on phone and laptop |
| Queue | table-backed queue | survives restarts, transactional with the data, no extra service |
| DB | SQLite (WAL) now, Postgres later | zero ops for dev; schema is portable |
| AI | Anthropic SDK via gateway, off by default | Phase-1 agents are deterministic; AI added only where it adds measurable value |
| Deploy (Phase 7) | one container: worker + API, persistent volume or managed Postgres | runs without the owner's laptop |

## Pipeline
Market scan -> trend analysis -> Product Discovery (opportunity + evidence + missing list) -> research adds supplier quotes,
competitor prices, gate checks -> Finance (3 scenarios) -> Decision (score + gates + justification) -> QA verification ->
(approved) Shopify draft -> controlled test -> learning.

## Safety design
- Every agent action passes `policy.check(action_class)`; unknown actions are denied.
- Modes: development, simulation, supervised, autopilot + emergency stop. Commercial classes need launch authorisation AND an approval record.
- Queue limits stop runaway delegation (depth 4, 25 children per task); idempotency keys stop duplicate work.
- External text is stored as quoted data, scanned for injection patterns, and never becomes instructions.
