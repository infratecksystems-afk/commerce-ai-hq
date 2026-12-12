# Financial model

Contribution per order = price - product cost - supplier shipping - customs - payment fees - fulfillment - refund reserve - CAC.

- Scenarios: pessimistic (price -8%, costs +10%, refunds x1.6, CAC x1.5), expected, optimistic.
- Defaults are labelled assumptions: payment 2.9% + $0.30, fulfillment $1/order, refund 8%, customs 0 until known, fixed costs $79/month.
- Verdict: viable only if expected contribution >= $8 and >= 15% of price AND pessimistic contribution > 0. No CAC = insufficient_data.
- Break-even CAC and ROAS, break-even orders per month, test budget (30 orders at break-even CAC, capped by `max_test_budget_usd`).
- Actual results are tracked separately from estimates; actual = 0 until a store is live.
