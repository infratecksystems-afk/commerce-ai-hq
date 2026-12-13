# Browser task queue (shared record)

Who reads it: daily shifts, every thread that uses the owner's Chrome, and the owner's Claude Chrome extension.
Live copy: /mnt/project-files/commerce-ai-hq/ops/BROWSER_QUEUE.md (repo mirror docs/ops/BROWSER_QUEUE.md).
Connection status (tested 2026-12-13): cloud threads drive the owner's Chrome directly through Claude in Chrome when
the owner's computer is on. The separate Chrome extension chat is NOT connected to cloud threads; for it, paste the
"Extension prompt" of a task. Re-read this file before writing; newest task at the bottom of its section.

Status words: queued, in-progress, done (verified), blocked, cancelled.
Every task: objective, site, account, allowed, not allowed, expected result, verification, status, blockers.

## Open

### BQ-002 Google Search Console: re-check sitemap and indexing
- Site / account: search.google.com/search-console, owner's Google account (already signed in in Chrome)
- Allowed: read reports; re-submit sitemap.xml; "Request indexing" for up to 10 store URLs a day
- Not allowed: adding users, removing the property, changing settings
- Expected: sitemap status "Success"; /products/shower-filter "URL is on Google"
- Verify: Sitemaps page status; URL inspection result; ShopifyQL referrer_source shows google
- Due: Dec 16 morning shift. Status: queued

### BQ-003 Merchant Center free listings check
- Site / account: merchants.google.com, Merchant Center 5931981797 (owner's Google account)
- Allowed: read product status, diagnostics, clicks/impressions
- Not allowed: Google Ads, paid campaigns, accepting new terms, adding GTINs we don't have
- Expected: 4 variants approved; any "Limited" reason written down
- Verify: screenshot of the Products > Needs attention page saved to ops/evidence/
- Due: Dec 16. Status: queued

### BQ-004 TikTok analytics read (after first posts)
- Owner: thread "Make AI marketing videos". This queue only records it. Status: owned elsewhere

### BQ-005 AliExpress supplier price check (sale ended?)
- Owner: coordinator check Dec 14 9 AM ET (trig_01QR1X88R7t6gtV9w9bnkBzo). Result goes to docs/OPERATING_POLICIES.md
  price band and store/costs.json. Status: owned elsewhere

### BQ-006 Pinterest: confirm a Kindwater business account exists, then post the 5 ready pins
- Site / account: pinterest.com; Shopify Pinterest app (installed Dec 12)
- Allowed (policy s5): post the 5 pins in marketing/pins/PINS.md with their exact titles, descriptions and UTM links
- Not allowed: ads, ads credit, Pinterest tag changes, following/commenting in bulk, creating a new account
  (needs the owner's email/phone: owner step)
- Expected: 5 pins live, links resolve to the store with utm_source=pinterest
- Verify: pin URLs listed here; ShopifyQL referrer_source shows pinterest within 7 days
- Status: queued (blocked if no account: then one owner step, "create Pinterest business account")

## Done

### BQ-001 Google Search Console property + sitemap + index request (2026-12-13)
- Property https://wnejeq-hg.myshopify.com/ created; verified automatically (HTML tag already on the store, from the
  Google & YouTube app). Sitemap /sitemap.xml submitted (first read: "Couldn't fetch", normal for a new property; recheck
  BQ-002). Product page inspection: "URL is unknown to Google" -> indexing requested. Status: done (see log for guides).
