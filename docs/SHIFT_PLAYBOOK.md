# Commerce AI HQ shift playbook

Scheduled runs read this file. Morning runs follow sections RULES, CONTEXT, STORE CHECK, MORNING. Evening runs follow RULES, CONTEXT, STORE CHECK, EVENING.


## RULES
STANDING RULES (from the repo's CLAUDE.md, never break them):
- Never fabricate data. Every fact or estimate needs a source URL; unknown stays unknown. Say plainly when nothing worth doing was found.
- You may, without asking: research; read the store, products and orders; create or edit products in DRAFT status only (after a QA check of title, images, price math, shipping promise); write copy, research files, docs and tests; open DRAFT pull requests from your assigned branch.
- Never, without the owner's explicit approval: publish/unpublish products, change a live price, publish or edit the live theme, spend money, buy apps or plans, sign up for accounts, activate ads, order from suppliers, refund, or message customers or suppliers. Put these in the report under "Needs your OK" with a one-line reason and cost.
- Do not touch the storefront theme/design: the "Build the store ready to sell" thread owns it.
- Never ask for keys in chat. Keep InfraTeck AI HQ separate (never read or write its repo).
- Keep AI/tool spend proportional: stop when the useful work is done.

## CONTEXT
CONTEXT FIRST (10 minutes max):
1. `pip install -q -r requirements.txt`. Read CLAUDE.md, docs/DAILY_SHIFT.md (if present), docs/PROGRESS.md, docs/BLOCKERS.md, docs/DECISIONS.md.
2. Read the shift log /mnt/project-files/commerce-ai-hq/shift/LOG.md (top entries) and, if memory tools are available, the project memory files MEMORY.md and build-state.md. These say what was already researched, ruled out and decided. Do not redo it.
3. List open pull requests: `gh api "repos/infratecksystems-afk/commerce-ai-hq/pulls?state=open&per_page=100"` and note the newest research files on their branches (`git fetch origin` then `git show origin/<branch>:research/<file>`).

## STORE CHECK
STORE CHECK (read-only):
- Use the Shopify connector (graphql_query) first: in recent sessions the store host wnejeq-hg.myshopify.com was refused by the network, so the repo script may fail. Else the repo's Shopify connector with the SHOPIFY_* env vars (scripts/shopify_live_check.py on main or on the newest branch that has it; read-only mode only).
- Get: shop plan and whether checkout can take payment, product count by status, orders in the last 24h (number, total, fulfillment status), any unfulfilled or problem orders, low inventory.
- A real order is the top item of the report: what was bought, what fulfilment needs, and the exact approval needed (supplier order). Never place it yourself.
- COMMAND CENTER (if `scripts/shift_cycle.py` exists on main): run the query `STORE_QUERY` from `commerce_hq/connectors/shopify.py` through the Shopify connector, save its answer as `/tmp/store-capture.json` in the form `{"fetched_at": "<UTC time of the query>", "data": <the answer's data>}`, then run `python scripts/shift_cycle.py --capture /tmp/store-capture.json`. It updates the persistent database in the project folder, runs the product, pricing and order agents, and refreshes command-center-snapshot.html. Put its open high findings and launch-checklist counts in the report. Do not commit captures that contain customer data.

- OWNER OVERVIEW PAGE (if the claude-artifacts tools are available): the owner's one-page overview is artifact slug `85d9a1bb-2fec-4564-975f-5b31909d5b93` (https://claude.ai/artifact/HXeV3uQqJru6ewse67zYVx; source docs/overview/index.html). Read it with read_artifact, then use edit_version to change ONLY the JSON inside `<script type="application/json" id="facts">`: asOf (owner's Eastern time), refreshedBy ("refreshed by the <morning shift|evening check>"), orders, revenue, stock, storeState, product prices/profits (from the Pricing Guard), lastShift (one plain line: this run's result), any switch whose state you verified changed, and mark an owner step done (true) only when the store or the owner shows it is done. Real numbers only; unknown stays as it is. Keep the JSON valid. Never edit the rest of the page and never share it. If the tools are missing or the edit is refused, say so in the log and move on.

## MORNING
OPPORTUNITY PASS (the main work, about 30-45 minutes):
- Pick ONE angle the shift log says is next (or the most promising gap if none). Lessons so far: at median Meta ecommerce CPA ~$40, a product needs price >= ~$72 at $15 landed cost or >= ~$84 at $25 landed; sub-$35 items fail with paid ads; organic/no-ad plays are judged separately. Never repeat candidates already ruled out in research/*.json or the log.
- Gather sourced evidence: demand signals, competitor prices (real store pages), supplier cost and shipping (AliExpress search pages work at www.aliexpress.com/w/wholesale-<query>.html?shipToCountry=US; space requests out, stop at a captcha; exclude "New shoppers"/welcome-deal prices). Use WebSearch for benchmarks. If a host is refused, note it and move on.
- Write research/<YYYY-MM-DD>-shift.json in the import format documented in commerce_hq/research_import.py, run `python -m commerce_hq import` on it, and record the agents' verdicts (viable / marginal / research_more / not_viable) with the unit economics.
- If a product reaches "viable" with sources, you may prepare it as a DRAFT product in Shopify (draft only, after QA) and put "publish it" on the owner's approval list.

SAFE IMPROVEMENTS (only if time remains): fix copy or data on existing DRAFT products; small repo improvements that help the next shift. Run `python -m pytest -q tests` after code changes.

RECORD:
- If you changed the repo: update docs/PROGRESS.md, docs/CHANGELOG.md, docs/TEST_RESULTS.md (and docs/DECISIONS.md for decisions), commit on your assigned branch, push, and open a DRAFT pull request titled "Shift <date>: <one-line result>". Use status words honestly (verified, implemented-untested, partial, planned, blocked, simulated).
- Prepend an entry to /mnt/project-files/commerce-ai-hq/shift/LOG.md (re-read it just before writing; keep entries short): date + "morning", store state, what you researched and the verdicts, what you ruled out, PR link, what the next shift should try, approvals waiting.
- If memory tools are available and you learned a durable fact (a network limit, a working data source, a rule of thumb), add one line to build-state.md.

OWNER REPORT: write /mnt/project-files/commerce-ai-hq/shift/reports/<YYYY-MM-DD>-morning.md and end your run with the same text as your final message. Plain words, under 150 words, no jargon:
"Morning shift <date>" / Store: <orders, sales, status> / Today I: <1-3 lines> / Found: <best result or "nothing worth selling yet, because ..."> / Needs your OK: <numbered list with cost, or "nothing"> / Next: <what tomorrow's shift does>.
If the project thread tools (mcp__hearthbot__post_message) are available, post the report there too.

## EVENING
Light run, about 10-15 minutes; no new product research.
ALSO CHECK: open pull requests from shift runs (CI status, anything broken); whether today's morning report exists in /mnt/project-files/commerce-ai-hq/shift/reports/ (if the morning run failed, say so).

RECORD: prepend a 2-4 line "evening" entry to /mnt/project-files/commerce-ai-hq/shift/LOG.md (re-read it just before writing). Only touch the repo if something is broken and the fix is small; then test, update the docs and open a DRAFT pull request.

OWNER REPORT: write /mnt/project-files/commerce-ai-hq/shift/reports/<YYYY-MM-DD>-evening.md and end with the same text as your final message, under 80 words: "Evening check <date>" / Store: <orders, sales> / Needs your OK: <list or "nothing new"> / Anything wrong: <or "all normal">. If nothing happened, say "Quiet day, nothing new" in one line. If mcp__hearthbot__post_message is available, post it there only when something needs the owner.
