# Daily operations

How Commerce AI HQ runs Kindwater day to day (owner directive 2026-12-13, sections 11, 14, 15). Skill: `ai-workforce-ops`.

## Rhythm
- **Morning shift 7:47 AM ET** and **evening check 6:13 PM ET** (scheduled tasks) read `/mnt/project-files/commerce-ai-hq/shift/PLAYBOOK.md`
  (mirror: docs/SHIFT_PLAYBOOK.md). There is no always-on server yet; agents run inside these shifts.
- Each shift: store capture + metrics capture through the Shopify connector -> `scripts/shift_cycle.py` -> P0-P3 work queue -> log + owner report.

## Priorities
| Level | Meaning | Examples | Response |
|---|---|---|---|
| P0 | money or a customer at risk now | paid order not placed with supplier / not shipped past promise, checkout or payments broken, live price under cost | first thing this shift; owner told at once |
| P1 | revenue blocked or automation failing | dead tasks, below-margin price, owner step overdue, approval waiting | this shift |
| P2 | growth work, or degraded automation with a fallback | one conversion/content/channel task, blocked Shopify Python sync | if time remains, one task |
| P3 | housekeeping | docs, refactors, stale drafts | only when nothing above is open |

## What the code does (`commerce_hq/ops.py`, `commerce_hq/bi.py`)
- **Real logs:** every task, failure and alert is a row (tasks, activity, alerts); nothing is inserted to look busy.
- **Retries:** failed tasks retry with exponential backoff (60 s, 120 s, ...) up to `max_attempts`, then go to the dead-letter
  state. Failures caused by the network policy (host not allowed) are not retried: they would fail the same way.
- **Duplicate prevention:** idempotency keys per shift run (`shift:<slot>:<agent>.<type>`), schedule slots per interval, and
  `cancel_duplicates()` cancels exact repeats still queued. Alerts are one row per key (counted, not re-sent).
- **Stalled work:** queued tasks ready for over 12 h, running tasks past their lease, and scheduled agents silent for 48 h.
- **Agent scorecards:** done / dead / success rate / last success / open findings per agent -> state ok, failing, silent, never_ran.
- **Failure alerts:** P0/P1 alerts are sent once by Telegram when configured; otherwise the shift report lists them.
- **Business report:** test orders and simulated rows excluded; every metric marked verified / estimate / unavailable /
  not_applicable with the reason (`python -m commerce_hq bi-report --metrics /tmp/metrics-capture.json --md`).

## First run on real data (2026-12-13 ~01:15 UTC, copy of the persistent DB)
- Alerts: 0 P0, 7 P1 (5 Pricing Guard / product findings on stale costs, 2 network-blocked Shopify jobs, since lowered to P2).
- Business: 20 sessions in the last 7 days, all "direct" (includes our own visits), conversion 0%, 0 orders, $0. 5 figures
  verified, 6 unavailable (UTM orders, contribution profit, repeat rate, subscribers...), 3 not applicable (no ads).
- Agents: 9 ok, Shopify failing (network), QA and Support never ran.

## Paused jobs (2026-12-13)
`catalog_sync`, `store_sync` (Shopify host blocked; connector capture replaces them), `demand_scan`, `rank`, `advance_pipeline`
(new-product pipeline; Kindwater is the only product). Switch back with `python -m commerce_hq schedule <job> on`.

## Telegram alerts: set-up (owner, at a laptop, ~5 minutes)
1. In Telegram, open @BotFather, send `/newbot`, pick a name (e.g. Kindwater HQ). It replies with a token.
2. Open your new bot and press **Start** (a bot cannot message you before that).
3. Get your chat id: message @userinfobot; it replies with your numeric id.
4. In claude.ai project settings -> Cloud environment `commerce-ai-hq` -> environment variables, add
   `TELEGRAM_BOT_TOKEN=<token>` and `TELEGRAM_OWNER_CHAT_ID=<id>`; under Network access add `api.telegram.org` to allowed domains.
   Never paste the token in chat.
5. Next session: `python -m commerce_hq telegram-test` must print `"status": "verified"` and you get one test message.
Until then status is **blocked** (checked 2026-12-13: variables missing, host refused).
