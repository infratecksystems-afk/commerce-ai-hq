# Commerce AI HQ shift playbook

Scheduled runs read this file. Morning runs follow sections RULES, CONTEXT, STORE CHECK, MORNING. Midday runs follow RULES, CONTEXT, MIDDAY. Scout runs follow RULES and SCOUT only. Evening runs follow RULES, CONTEXT, STORE CHECK, EVENING. Where a scheduled task prompt is stricter or older than this file, this file and docs/OPERATING_POLICIES.md win (owner-approved 2026-12-13).


## RULES
STANDING RULES (from the repo's CLAUDE.md, never break them):
- Never fabricate data. Every fact or estimate needs a source URL; unknown stays unknown. Say plainly when nothing worth doing was found.
- You may, without asking: research; read the store, products and orders; create or edit products in DRAFT status only (after a QA check of title, images, price math, shipping promise); write copy, research files, docs and tests; open DRAFT pull requests from your assigned branch.
- Standing operating policies (APPROVED by the owner 2026-12-13): /mnt/project-files/commerce-ai-hq/ops/OPERATING_POLICIES.md (repo docs/OPERATING_POLICIES.md). Inside them act without asking (prices within the band and floor, discounts up to 15% that keep the floor, live store content edits, up to 10 creator messages a day). Spend stays $0 except approved budgets.
- Never, outside those policies: spend money, buy apps or plans, sign up for accounts, activate ads, order from suppliers, refund, publish a theme (owner tap), change bank/payment settings. Put these in the report under "Needs your OK" with a one-line reason and cost; group them in ONE card.
- Theme design changes go on an unpublished theme copy and need the owner's publish tap; content edits are allowed by policy s4.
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
- METRICS + OPERATIONS REVIEW (when `python scripts/shift_cycle.py --help` lists `--metrics`): run each query in `METRICS_QUERIES` in `commerce_hq/bi.py` through the Shopify connector as `{ shopifyqlQuery(query: "<text>") { parseErrors tableData { columns { name } rows } } }` (check parseErrors), save `{"fetched_at": "<UTC>", "period": "last 7 days", "results": {"<name>": <tableData>, ...}}` to `/tmp/metrics-capture.json`, and add `--metrics /tmp/metrics-capture.json --slot <YYYY-MM-DD>-<morning|evening>` to the shift_cycle command. Its output has `ops` (P0-P3 alert counts, `top` P0/P1 lines, stalled/duplicate tasks, agent states) and `bi` (verified figures; everything else is unavailable, never guessed). P0/P1 lines go first in the owner report. Priorities and rules: docs/OPERATIONS.md, skill `ai-workforce-ops`.

- OWNER OVERVIEW PAGE (if the claude-artifacts tools are available): the owner's one-page overview is artifact slug `85d9a1bb-2fec-4564-975f-5b31909d5b93` (https://claude.ai/artifact/HXeV3uQqJru6ewse67zYVx; source docs/overview/index.html). Read it with read_artifact, then use edit_version to change ONLY the JSON inside `<script type="application/json" id="facts">`: asOf (owner's Eastern time), refreshedBy ("refreshed by the <morning shift|evening check>"), orders, revenue, stock, storeState, product prices/profits (from the Pricing Guard), lastShift (one plain line: this run's result), any switch whose state you verified changed, and mark an owner step done (true) only when the store or the owner shows it is done. Real numbers only; unknown stays as it is. Keep the JSON valid. Never edit the rest of the page and never share it. If the tools are missing or the edit is refused, say so in the log and move on.

## MORNING
KINDWATER WORK QUEUE (the main work, about 30-45 minutes). Kindwater is the ONLY commercial priority (owner directive 2026-12-13): no new-product research, no other stores.
- P0 first: a real order (prepare the exact supplier order for the owner; skill `supplier-fulfillment-qc`), checkout/payments broken, live price under cost.
- P1 next: failing automation, below-margin price (propose a fix as an approval), owner steps overdue (batch them into one short list).
- Then at most ONE P2 growth task that no open thread or open PR already owns (check `gh api .../pulls?state=open` titles and the shift log; hand findings to the owning thread instead of redoing its work). Use the matching skill from docs/SKILLS_MATRIX.md (e.g. `ux-usability-audit`, `merchant-center-feed`, `customer-voice-research`, `creator-affiliate`).
- BROWSER QUEUE: read /mnt/project-files/commerce-ai-hq/ops/BROWSER_QUEUE.md. If Claude in Chrome tools work (owner's computer on), do due "queued" tasks in your own new tab (never touch other threads' tabs), verify, and move them to Done with evidence. If Chrome is off, leave them queued.
- REFERRERS: run `FROM sessions SHOW sessions GROUP BY referrer_source SINCE -1d UNTIL today` and log any non-direct source. The 7-day goal (ops/EXEC_MEETING_2026-12-13.md): 30+ outside sessions by Dec 20, product page indexed in Google.
- P3 only if nothing above is open. Record evidence for each item (store read, task id, PR, file); say "nothing needed" when that is true.

SAFE IMPROVEMENTS (only if time remains): fix copy or data on existing DRAFT products; small repo improvements that help the next shift. Run `python -m pytest -q tests` after code changes.

RECORD:
- LEARN: add or update entries in /mnt/project-files/commerce-ai-hq/ops/LEARNING_LOG.md for decisions made or results seen this run.
- If you changed the repo: update docs/PROGRESS.md, docs/CHANGELOG.md, docs/TEST_RESULTS.md (and docs/DECISIONS.md for decisions), commit on your assigned branch, push, and open a DRAFT pull request titled "Shift <date>: <one-line result>". Use status words honestly (verified, implemented-untested, partial, planned, blocked, simulated).
- Prepend an entry to /mnt/project-files/commerce-ai-hq/shift/LOG.md (re-read it just before writing; keep entries short): date + "morning", store state, what you researched and the verdicts, what you ruled out, PR link, what the next shift should try, approvals waiting.
- If memory tools are available and you learned a durable fact (a network limit, a working data source, a rule of thumb), add one line to build-state.md.

OWNER REPORT: write /mnt/project-files/commerce-ai-hq/shift/reports/<YYYY-MM-DD>-morning.md and end your run with the same text as your final message. Plain words, under 150 words, no jargon:
"Morning shift <date>" / Store: <orders, sales, status> / Visitors: <sessions yesterday, by source; real vs our own> / Today I: <1-3 lines> / Found: <best result or "nothing worth selling yet, because ..."> / Needs your OK: <numbered list with cost, or "nothing"> / Next: <what tomorrow's shift does>.
If the project thread tools (mcp__hearthbot__post_message) are available, post the report there too.

## EVENING
Light run, about 10-15 minutes; no new product research.
ALSO CHECK: open pull requests from shift runs (CI status, anything broken); whether today's morning report exists in /mnt/project-files/commerce-ai-hq/shift/reports/ (if the morning run failed, say so).

RECORD: prepend a 2-4 line "evening" entry to /mnt/project-files/commerce-ai-hq/shift/LOG.md (re-read it just before writing). Only touch the repo if something is broken and the fix is small; then test, update the docs and open a DRAFT pull request.

OWNER REPORT: write /mnt/project-files/commerce-ai-hq/shift/reports/<YYYY-MM-DD>-evening.md and end with the same text as your final message, under 80 words: "Evening check <date>" / Store: <orders, sales> / Needs your OK: <list or "nothing new"> / Anything wrong: <or "all normal">. If nothing happened, say "Quiet day, nothing new" in one line. If mcp__hearthbot__post_message is available, post it there only when something needs the owner.

## MIDDAY
GROWTH RUN (about 30-45 minutes). Nobody hands out tasks: pick your own from this list, do it, verify it, log it.
1. Read ops/EXEC_MEETING_*.md (newest), ops/BROWSER_QUEUE.md and the top of shift/LOG.md. Skip anything another open thread owns (check `list_threads` if available, and open PR titles); send that thread a short message instead of redoing it.
2. Do TODAY'S CHECK (rotation by weekday, US Eastern). Every number needs a source URL or a tool read; record results in the named file:
   - Mon: competitor prices and offers for vitamin C / inline shower filters (marketing/COMPETITOR_ANALYSIS.md, research/ in repo).
   - Tue: supplier price and delivery for our AliExpress listing and one alternative (owner's Chrome if on; else note blocked) -> store/costs.json proposal + docs/OPERATING_POLICIES.md price band.
   - Wed: customer voice + operator learning: (a) new public buyer reviews/questions about shower filters -> strategy/CUSTOMER_LANGUAGE.md; (b) one or two e-commerce operator community sources (e.g. Shopify Community forum, r/shopify or r/ecommerce threads, Shopify blog/case studies) on starting and running a small store; record each takeaway in ops/LEARNING_LOG.md with its source URL, marked hypothesis. Apply at most one, only if it clears the $8/15% floor and the policies (e.g. a FAQ/copy fix, allowed live by policy s4).
   - Thu: search: Search Console (BQ-002), Merchant Center (BQ-003), product/guide SEO; request indexing for new pages. Run `python -m commerce_hq.catalog_readiness` on a fresh Shopify read of products (save it under research/catalog/) and fix gaps policy s4 allows; never add invented GTINs.
   - Fri: re-score experiments (`python -m commerce_hq.experiments`), close finished ones with results. Judge any A/B result with `readout()` in commerce_hq/experiments.py: "too early" means keep running, don't call a winner.
   - Sat: content performance: content-log.csv, ShopifyQL referrers by source; tell the video thread what to make more of.
   - Sun: weekly executive meeting: write ops/EXEC_MEETING_<date>.md in the same format (state, diagnosis, options, decisions, owners, 7-day goals), reviewing last week's goals against real numbers.
3. PROFIT FIRST: every change is judged by contribution per order after supplier cost, fees, handling and refund reserve (`python -m commerce_hq.offers`); before repeating an approach, check ops/LEARNING_LOG.md for past results and don't repeat a failed one without a reason.
4. EXECUTE one improvement the approved policies allow (docs/OPERATING_POLICIES.md): e.g. a store copy/FAQ fix, a guide page, a price inside the band when cost evidence supports it, a discount that keeps the floor, up to 10 creator messages. Read it back to verify. Anything outside policy goes to ONE grouped owner card.
5. Skills/libraries: if a free, reputable tool or skill would clearly help, review it with skill `security-privacy-review` first; add it only to the repo on your branch with tests, never paid.
LEARN: for each decision or experiment you made or closed, add or update an entry in /mnt/project-files/commerce-ai-hq/ops/LEARNING_LOG.md (problem, evidence, alternatives, action, expected, actual, lesson, status). On Sunday, the executive meeting also copies lessons now marked proven into docs/STORE_LAUNCH_PLAYBOOK.md section "Lessons from live operation", its project copy playbook/STORE_LAUNCH_PLAYBOOK.md, and its Claude Doc https://claude.ai/artifact/H7aKuRRaGghHaaZfYJrpoE (if the Docs tools are available; else note it in the log). No new-store work until the owner's gate is met.
RECORD: prepend a short "midday" entry to shift/LOG.md (what you checked, what you changed with evidence, what's next). Post to the owner only if you changed something live or need them; keep it under 80 words.

## SCOUT
SHORT SCOUT RUN (5-10 minutes, many times a day). Read RULES first, then only this section. Pick the topic by the run's start time:
take the current hour (US Eastern, 0-23) modulo 5:
- 0: new FREE tools, Shopify apps, MCP connectors, open-source e-commerce projects that could help Kindwater (skip anything the thread "Learn from open-source store projects" or ops/LEARNING_LOG.md already covers, and read docs/strategy/OPEN_SOURCE_REVIEW_2026-12-14.md (project copy strategy/) first: it lists what was adopted, rejected and the connectors to re-check; anything to install goes through skill `security-privacy-review` and is never paid).
- 1: competitor moves (prices, bundles, new offers) on the vitamin C / inline shower filter sites already listed in marketing/COMPETITOR_ANALYSIS.md.
- 2: buyer questions and complaints (public reviews, Q&A, forums) -> strategy/CUSTOMER_LANGUAGE.md if new.
- 3: search gaps: ShopifyQL `FROM sessions SHOW sessions GROUP BY referrer_source SINCE -1d UNTIL today`, and one Google query a buyer might type; note missing pages or questions.
- 4: creator leads: one or two new US home/renter/cleaning creators with public business contact -> marketing/CREATORS.md (no messages from a scout run).
Rules: $0 spend. Polite reading only: respect robots.txt, site terms and rate limits, one page at a time, never work around a login, robot check or block (log it and move on). TikTok: read-only, one page at a time, never in another thread's tab.
ACT only if docs/OPERATING_POLICIES.md allows it and it clears the profit floor; otherwise note it for the midday run.
RECORD: one line at the top of shift/LOG.md under a heading "## <date> scout" (create it once per day, then add lines under it): time, topic, finding or "nothing new". A real lesson or decision -> ops/LEARNING_LOG.md.
Stay silent: message the owner only for something worth their attention (a real order, a broken store, a big competitor move), under 60 words. If nothing new, end quietly.
