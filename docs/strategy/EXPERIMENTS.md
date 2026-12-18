# Kindwater experiment register

Source of truth: `research/strategy/experiments.json`. Rank with `python -m commerce_hq.experiments`.
ICE = average of Impact, Confidence, Ease (1-10 each). Scores are judgement calls made 2026-12-13 and must be
re-scored with real data every Friday. An experiment that spends money, changes prices, adds an offer with obligations
or changes the live store is `needs_approval` and does not start without the owner's OK.

Every experiment states: hypothesis, metric, target, the owner step it needs, and its evidence (or "hypothesis").
Close each one with the result and a link to the data, then status `done` or `stopped`.

## Re-score on 2026-12-18 (Friday, real data)

Data: Shopify Admin API and ShopifyQL read 2026-12-18 18:25 UTC. 0 orders. Last 7 days: 65 sessions = 50 bot, 15 human
(ours included); 1 outside human session (Google search, Dec 17). Each experiment's `result` in the register says what was read.

```
 9.0  E01  Price follows supplier cost  (needs owner OK, done)
 8.0  E10  Stop-or-continue gate  (needs owner OK, proposed)
 7.3  E02  Order one sample  (needs owner OK, proposed)
 7.3  E09  Creator commission check  (needs owner OK, done)
 7.0  E05  Objection FAQ and fit block  (needs owner OK, running)
 6.0  E04  Renter angle in videos  (no approval needed, proposed)
 6.0  E11  $30 TikTok Promote test  (needs owner OK, stopped)
 5.3  E06  Refill ladder (1 / 2 / 4) and Year set  (needs owner OK, proposed)
 5.3  E08  Refill reminder email  (no approval needed, proposed)
 5.0  E07  Faster delivery source  (no approval needed, proposed)
 4.0  E03  Lead with 'keep your shower head'  (needs owner OK, proposed)
```

- Closed: **E01** done (prices on the list-cost floor sheet since Dec 13, read back today; 0 orders below floor).
  **E09** done (10% commission breaks the floor at list cost; on hold until the supplier price is read, PR 32).
  **E11** stopped (no sign it ran; the $30 approval covered Dec 14-16 only; a later run needs a new owner OK).
- Running: **E05** (FAQ live under policy s4). Readout: too early (2 human sessions since Dec 14, 0 add-to-carts).
- Re-scored down: E02 ease 7 to 5 (owner has not ordered), E03 ease 7 to 2 (needs 200 sessions per arm, store has 15 a week),
  E06 confidence 5 to 3 (depends on an unverified sale cost).
- Not measurable yet: E04 (needs TikTok analytics), E07 (needs the owner's Chrome), E08 (no orders), E10 (decision Jan 3).

## Ranking on 2026-12-13 (first scoring, judgement only)

```
 9.0  E01  Price follows supplier cost  (needs owner OK, proposed)
 8.0  E02  Order one sample  (needs owner OK, proposed)
 8.0  E10  Stop-or-continue gate  (needs owner OK, proposed)
 7.3  E09  Creator commission check  (needs owner OK, proposed)
 7.0  E05  Objection FAQ and fit block  (needs owner OK, proposed)
 6.0  E04  Renter angle in videos  (no approval needed, proposed)
 6.0  E06  Refill ladder (1 / 2 / 4) and Year set  (needs owner OK, proposed)
 6.0  E11  $30 TikTok Promote test  (needs owner OK, approved)
 5.7  E03  Lead with 'keep your shower head'  (needs owner OK, proposed)
 5.3  E08  Refill reminder email  (no approval needed, proposed)
 5.0  E07  Faster delivery source  (no approval needed, proposed)
```
