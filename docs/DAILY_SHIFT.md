# Daily shift

Status: implemented-untested (both scheduled tasks created 2026-12-12, switched off until the owner taps Allow; no run yet).

Commerce AI HQ works on a schedule, not only when the owner opens a thread. Two scheduled tasks in the
Claude project each start a new thread in the project (project's default environment, `commerce-ai-hq`). Each run is
self-contained: it rebuilds its picture of the business from the repo, the shift log and the store, does
one day's worth of useful work, writes down what it decided, and reports to the owner.

| Run | When (US Eastern) | Job |
|---|---|---|
| Morning shift | every day 7:47 AM | store health + orders, one focused product-opportunity pass, safe store improvements, owner report with approvals needed |
| Evening check | every day 6:13 PM | orders, store health, open pull requests; short report, says "nothing new" when nothing happened |

The scheduled task prompts are short (the platform caps them at 2000 bytes). Each run reads the full
playbook at `/mnt/project-files/commerce-ai-hq/shift/PLAYBOOK.md`, mirrored in `docs/SHIFT_PLAYBOOK.md`.
Edit both together.

## Where state lives

- **Shift log**: `/mnt/project-files/commerce-ai-hq/shift/LOG.md` (newest entry on top) and one report per run in
  `/mnt/project-files/commerce-ai-hq/shift/reports/`. Every run reads the log first so it never redoes yesterday's work.
- **Research**: `research/*.json` on `main` and on open pull-request branches (each pass names what it ruled out).
- **Decisions**: `docs/DECISIONS.md`; run results in `docs/PROGRESS.md`, `docs/CHANGELOG.md`, `docs/TEST_RESULTS.md`.
- **Project memory**: `build-state.md` holds hard-won facts (network limits, Shopify auth, research lessons).

## What a run may do without asking

Research; read the store and orders; create or edit products in **DRAFT** status after a QA check; write
copy, docs, research files and tests; open draft pull requests.

## What a run never does (needs the owner)

Publish or unpublish products, change live prices, publish a theme, spend money, buy apps or plans, sign up
for accounts, activate ads, place supplier orders, issue refunds, or message customers or suppliers.
These go into the report's "Needs your OK" list. The storefront theme belongs to the "Build the store ready
to sell" thread; shift runs don't touch it.

## Pausing

Tell Claude "pause the daily shift" (or "pause the evening check") in the project, or turn the scheduled
task off in the Claude app's scheduled tasks list. Resuming is the same in reverse.

## Always-on workers

The repo's `worker` loop is not deployed; with no live orders yet, two scheduled runs a day cover the work.
When orders flow, the cheapest sound host is a small VPS (e.g. Hetzner CX22, about EUR 4.35-4.51/month
before VAT per third-party price lists, unconfirmed on hetzner.com) running the existing Dockerfile. Not
bought; needs owner approval.
