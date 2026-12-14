# Learning log (decision records)

Directive section 22. Every important decision or experiment gets one entry; daily runs append, newest on top.
The Sunday executive meeting reviews entries whose result is known and copies **proven** lessons into
docs/STORE_LAUNCH_PLAYBOOK.md ("Lessons from live operation"), its project-files copy and its Claude Doc, so the next
store starts from them. Status of a lesson: hypothesis -> observed once -> proven (seen twice or measured).
Live copy: /mnt/project-files/commerce-ai-hq/ops/LEARNING_LOG.md

Template:
### L-### <date> <short title>
- Problem / evidence / alternatives / action / expected / actual / lesson / next / status

### L-007 2026-12-13 Email signup on home page (no code)
- Action: "Get refill reminders and install tips" signup live on home, 2026-12-13 ~21:40 UTC; signups tagged newsletter,kw-signup. No welcome code (floor).
- Expected: some visitors leave an email; later refill reminders. Actual: pending. Measure: customers tagged kw-signup vs sessions after this time.

### L-006 2026-12-13 30-day fit-trial return
- Problem: fit and leaks are the top buyer worries (strategy/CUSTOMER_LANGUAGE.md); our refund policy was unclear on a wet fit trial.
- Action: decided (operations thread) to allow returning the filter with its included cartridge within 30 days for a full item refund; store thread updates policy + line under price. Return shipping terms unchanged.
- LIVE 2026-12-13 21:40 UTC (4:40 PM ET), verified by the store thread: refund policy paragraph + line under the buy buttons linking to it.
- Cost exposure: inside the 8% refund reserve in the margin model. Expected: fewer fit doubts, more checkouts. Actual: pending.
- Lesson: hypothesis. Next: track refunds for "doesn't fit" vs orders.

### L-005 2026-12-13 Two-bathroom set added
- Problem: one filter per order is our only higher-value choice besides the Starter set; top brands sell multi-bathroom sets (strategy/COMPETITOR_MONEY_MODELS.md).
- Evidence: $74.99 at list cost leaves +$15.22 (20%), floor $69.99 (commerce_hq.offers inputs).
- Alternatives: 10% welcome code (breaks floor at list cost, held); refill subscription (held until sample).
- Action: variant KW-HEAD-2 live at $74.99 after owner tap; read back.
- Expected: some orders choose it; average order value up. Actual: pending (0 outside visitors yet).
- Lesson: hypothesis. Next: compare variant mix once 10+ orders exist.

### L-004 2026-12-13 Google did not know the store existed
- Problem: 0 Google visitors after 2 days open. Evidence: Search Console URL inspection "URL is unknown to Google" for /products/shower-filter; no property existed.
- Action: property created (auto-verified by the Google & YouTube app's tag), sitemap submitted, indexing requested.
- Expected: product page indexed within ~1-2 weeks. Actual: pending (recheck BQ-002, Dec 16).
- Lesson (observed once): set up Search Console + sitemap on launch day; free listings alone do not get pages indexed.

### L-003 2026-12-13 Diagnose traffic before touching page or price
- Evidence: ShopifyQL Dec 7-13: 44 sessions, all direct/null, 37 US desktop (our own checks), 3 cart adds (our tests), 0 checkouts.
- Action: no price cut or redesign; all effort to outside traffic (TikTok, Google, creators).
- Lesson (observed once): before any conversion work, read `referrer_source`; if it is all direct, the problem is reach.

### L-002 2026-12-13 Scheduled price change nearly skipped
- Problem: the 11:40 PM revert task checked for exact prices; the Starter set had been changed to $39.99, so the task would have stopped and left it below cost after the supplier sale ended.
- Action: owner tap; prices reverted early and read back; task told to confirm only.
- Lesson (observed once): scheduled price tasks should check "is every price at or above the floor for the cost that will apply" rather than exact old values, and run while the owner is awake when a tap may be needed.

### L-001 2026-12-13 Agent writes to the live store need an owner tap
- Evidence: auto mode blocked productVariantsBulkCreate even with approved standing policies; the same write went through right after an owner card tap (also seen Dec 12 for prices and CONTINUE).
- Lesson (proven, seen 3+ times): plan one grouped owner card per batch of live writes; never rely on a night-time write without a tap.
