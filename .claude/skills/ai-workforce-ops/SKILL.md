---
name: ai-workforce-ops
description: Run Commerce AI HQ's daily operations - P0-P3 work queue, agent scorecards, stalled or duplicate work, failure alerts, process automation. Use in every scheduled shift and whenever work seems stuck or repeated.
---

# AI workforce operations

## Purpose
Keep the AI team doing the most valuable Kindwater work each day, with evidence of what actually ran,
no duplicated effort, and the owner alerted only when something needs them.

## Methodology
- **Priorities.** P0 money or a customer at risk now (paid order not shipped, checkout/payments broken,
  live price under cost). P1 revenue blocked or automation failing (dead tasks, below-margin price, owner
  step overdue). P2 growth work, or degraded automation with a working fallback. P3 housekeeping.
  Always finish P0 before anything else; never start P3 while a P1 has no owner.
- **One owner per piece of work.** Before starting, check open threads' titles and open PRs; if another
  thread owns it, hand findings to it instead of redoing it.
- **Evidence, not activity.** An agent "works" only if its task history shows done tasks with results.
  Agents that never ran or keep failing are reported as such, never shown as busy.
- **Lean automation.** Automate a step only after it was done by hand at least twice the same way;
  prefer changing the shift playbook file over adding scheduled tasks (task prompt edits need the
  owner's Allow tap).

## Approved tools
`python scripts/shift_cycle.py` (runs agents + `commerce_hq/ops.py` review + BI report),
`python -m commerce_hq ops-review`, `python -m commerce_hq telegram-test`, `gh api` (open PRs),
project memory and `/mnt/project-files/commerce-ai-hq/shift/LOG.md`.

## Procedure
1. Read the shift log top entries and the open PR list (`gh api repos/infratecksystems-afk/commerce-ai-hq/pulls?state=open`).
2. Run the shift cycle with the store capture and the metrics capture (shift playbook STORE CHECK).
3. Read `ops.top` and `ops.agents` in its output: P0/P1 alerts go first in the report.
4. Build today's queue: P0 items, then P1, then at most one P2 task that no open thread owns.
5. After the work, record result + evidence (task ids, PR links, store reads) in the shift log.
6. If an alert repeats for 3 shifts with no progress, say so plainly in the owner report with the one step that unblocks it.

## Quality checklist
- [ ] Every claim of work done points to a task id, PR, file or store read.
- [ ] No duplicate: checked open PRs and threads before starting.
- [ ] Alerts are deduplicated (alerts table key) and P0/P1 only reach the owner.
- [ ] No task retried against a host the network policy refuses.
- [ ] Owner asks are batched, each one tap or one sentence, with cost if any.

## KPIs
Open P0 alerts (target 0, age < 4 h); P1 age (< 24 h); dead tasks per week; share of agents with
state `ok`; open PRs older than 48 h (target 0); shifts that ran vs scheduled (target 100%).

## Sources
- Repo: `commerce_hq/ops.py`, `commerce_hq/taskqueue.py` (idempotency keys, retries, dead letter), docs/OPERATIONS.md.
- Google SRE book, "Being On-Call" and alerting on symptoms: https://sre.google/sre-book/being-on-call/ , https://sre.google/sre-book/monitoring-distributed-systems/

## Limitations
No always-on worker yet: agents run only inside the two daily shifts, so "silent" agents between
shifts are expected. Telegram delivery needs the owner's bot token, chat id and `api.telegram.org`
allowed in the environment; until then alerts appear only in the shift report.
Guardrail: anything that publishes, changes a live price, spends money or messages customers/suppliers needs an approved row in `approvals` (docs/APPROVAL_POLICIES.md).
