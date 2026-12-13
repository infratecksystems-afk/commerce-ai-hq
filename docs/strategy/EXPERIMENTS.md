# Kindwater experiment register

Source of truth: `research/strategy/experiments.json`. Rank with `python -m commerce_hq.experiments`.
ICE = average of Impact, Confidence, Ease (1-10 each). Scores are judgement calls made 2026-12-13 and must be
re-scored with real data every Friday. An experiment that spends money, changes prices, adds an offer with obligations
or changes the live store is `needs_approval` and does not start without the owner's OK.

Every experiment states: hypothesis, metric, target, the owner step it needs, and its evidence (or "hypothesis").
Close each one with the result and a link to the data, then status `done` or `stopped`.

## Ranking on 2026-12-13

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
