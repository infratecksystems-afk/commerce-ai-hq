# Executive meeting 2: week one scored (2026-12-20, ~1:30 PM ET)

Chair: midday growth run (Sunday rotation). Evidence only; every number below was read today through the Shopify
connector (Admin API + ShopifyQL, 18:24 UTC) unless another source is named.

## 1. Business state (verified)
| Measure | Value | Source |
|---|---|---|
| Orders / revenue, all time | 0 / $0 | Admin API `ordersCount` |
| Sessions Dec 14-20 | 6 = 4 bot, 2 human | ShopifyQL `FROM sessions ... GROUP BY day, human_or_bot_session` |
| Human sessions by source | 1 direct (Dec 14, /), 1 Google search (Dec 17, /products/shower-filter) | ShopifyQL `GROUP BY human_or_bot_session, referrer_source, referrer_name, landing_page_path` |
| Sessions with a utm_source | 0 (tiktok 0, pinterest 0) | ShopifyQL `GROUP BY utm_source, utm_campaign` |
| Human cart adds / checkouts | 0 / 0 (the 2 cart adds and 2 checkouts in the period are bot sessions) | ShopifyQL `sessions_with_cart_additions, sessions_that_reached_checkout` |
| Live prices | $39.99 / $69.99 / $74.99 / $24.99 / $38.99, unchanged since Dec 13 | Admin API products read |
| Guides live | 13, all published | Admin API articles read |
| Spend | $0 (the approved $30 TikTok test did not run and is closed, PR 33) | strategy/EXPERIMENTS.md |

## 2. Last week's goals against real numbers
| Goal (to Dec 20) | Result | Verdict |
|---|---|---|
| 30+ sessions from outside sources | 1 (Google, Dec 17) | MISSED |
| Product page indexed in Google | A Google search visit landed on it Dec 17, so it is findable; Search Console itself not re-read (BQ-002 queued, needs Chrome) | MET (indirect evidence) |
| First real order | 0 | MISSED |
| Zero unauthorized spend, prices inside the band | $0 spent; all 5 prices inside the band | MET |

Last week's action items: 1, 2, 8, 9 done. 3 done (Google referrer > 0). 4 not confirmed: videos 01-03 handed over,
posting unknown, 0 TikTok sessions. 5 not done (supplier price unread: login wall from the cloud, Chrome offline).
6 on hold (depends on 5). 7 did not run (closed as stopped).

## 3. Diagnosis
- Still a reach problem. Two people visited in seven days; nobody has seen the price and left, so price and page
  remain unjudged (policy s2: no price cut without evidence).
- Every channel except search is waiting on a step only the owner can do (TikTok Business switch and posting on the
  phone; laptop with Chrome for Pinterest pins, creator messages, supplier price, Search Console). The owner has been
  told and has been silent since Dec 16; repeating it changes nothing.
- Search is the only channel that (a) produced an outside visitor and (b) we can work on alone from the cloud at $0.
  It is slow: one visit in the first week after the indexing request. It will not reach 30 visits a week soon.
- Human traffic fell week over week (earlier 7-day reads counted our own Dec 12-13 checks). We no longer inflate it.

## 4. Options considered
| Option | Cost | Needs owner | Decision |
|---|---|---|---|
| Keep building search: internal links, guides answering real buyer questions | $0 | no | GO (the only unblocked channel) |
| New guides every day | $0 | no | NO: 13 guides and 1 search visit; more pages without Search Console data is guessing. At most one new guide a week, on a question with evidence in CUSTOMER_LANGUAGE.md |
| TikTok posting, Pinterest pins, creator messages | $0 | yes (phone / Chrome) | WAIT, unchanged |
| Paid test (TikTok Promote) | $30 | yes, new OK | NOT asked: before-ads contribution is $9-15 per order and the store has no proof of conversion |
| Price cut or welcome code | - | - | NO: breaks the floor at list cost; no evidence price is the obstacle |
| Reddit / forum self-promotion | $0 | no | NO (spam rules, unchanged) |

## 5. Decisions and owners
| # | Action | Owner | Measure | Due |
|---|---|---|---|---|
| 1 | Every guide reachable from at least 2 other pages; done today for the Dec 18 guide (now 4 inbound links) | midday runs | link audit | done Dec 20 |
| 2 | Remove the Christmas delivery notes (gift guide, Shipping page) | morning shift | read-back | Dec 26 |
| 3 | Thursday search run: at most one new guide, only on a sourced buyer question; link it from 2-3 pages the same run | Thu midday | guide live + links | Dec 24 |
| 4 | When Chrome is on: BQ-002 (Search Console queries, indexing for the new guide) first, then supplier price, then pins and creator messages | first run with Chrome | queue items moved to Done | when available |
| 5 | Stop-or-continue gate stays Jan 3 (E10): bring the owner the honest numbers then, in one message | Jan 3 meeting | decision recorded | Jan 3 |

## 6. Objectives to Dec 27
- At least 3 human sessions from search (ShopifyQL referrer_source = search). Modest on purpose: last week was 1.
- Every published guide has 2+ inbound links.
- $0 spend; every price inside the band.
- First real order stays the target, not a promise.

## 7. Review at the next meeting
Did search sessions grow from 1? Which landing pages? Any human cart add? If search is still at 0-1 and the owner
steps are still open on Jan 3, the gate discussion is whether to keep the store idle at $0 or stop.
