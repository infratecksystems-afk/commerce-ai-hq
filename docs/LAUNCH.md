# Opening Kindwater for real orders (2026-12-12)

Owner's words (18:55 UTC): "I told you to find profitable store that can start running I told you to think and do it."
Read as: stop waiting for the sample, make the store take real orders now.

## What blocks a purchase (checked 18:58 UTC via the Shopify connector)

| Item | Status | Notes |
|---|---|---|
| Plan | verified | Basic, `setupRequired: false`, checkout API supported |
| Storefront password | verified off | `onlineStore.passwordProtection.enabled = false` |
| US shipping | verified | General profile, Domestic (US): "Free standard shipping" $0, active |
| Products | verified ACTIVE | both online; 4 variants, stock 0, `inventoryPolicy: DENY` -> "Unavailable" |
| Buy button | verified 19:01 UTC | all 4 variants `inventoryPolicy: CONTINUE` after the owner said "Do whatever ur ai agent says" (18:59 UTC); unit costs recorded; prices set to the safe list below |
| Payments | unknown | owner says activated (18:08 UTC). App lacks `read_shopify_payments`; browser pane not available to this thread. Checkout offers Shop Pay / Apple Pay / Google Pay wallets (supported list only, not proof of activation) |
| Policies | partial | only Privacy policy exists. Refund, shipping, terms, contact: texts in `store/policies/`, owner pastes (connector cannot write legal policies) |
| Supplier ordering | owner | each order must be bought on AliExpress (owner's account) or via DSers |

## Margin at the supplier's list price (sale ends Dec 13 23:59 ET)

Project model (`finance_model.unit_economics`): 2.9% + $0.30 fees, $1 handling, 8% refund reserve, no ads. Costs: `store/costs.json`.

| SKU | Price | Contribution at list cost | Floor ($8 & 15%) | Safe price |
|---|---|---|---|---|
| Filter | $39.99 | $9.18 (23%) | ok | $39.99 |
| Starter set | $64.99 | $6.96 (11%) | below | $69.99 |
| 1 refill | $22.99 | $6.93 (30%) | below | $24.99 |
| 2 refills | $31.99 | $2.70 (8%) | below | $38.99 |

At sale cost every SKU clears the floor ($13 to $33 per order).

## Unverified without a sample (say so, don't claim)
Thread size (listing says universal 1/2 inch, not confirmed), box contents, materials. No chloramine claims.

## Applied 19:01 UTC
Filter $39.99 (unchanged), starter set $69.99, 1 refill $24.99, 2 refills $38.99. Read back from Shopify after the write.
