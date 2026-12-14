# Supplier price check after the sale (2026-12-14, 9 AM ET run)

Item: AliExpress 3256809230136700 (Bathware Specialty Store). Sale was due to end Dec 13 23:59 ET.

## What could be read today
| Check | Result | Source |
|---|---|---|
| Item page from the cloud (www.aliexpress.us) | **Not read.** HTTP 302 to login.aliexpress.com (rule `AE_GLOBAL_UNLOGIN`), which the network policy blocks. A cookie retry was blocked by auto mode. | curl 2026-12-14 14:01 UTC |
| Owner's Chrome (Claude in Chrome) | **Offline**: no connected browser at 14:02 UTC | list_connected_browsers |
| Sample order placed? | **Unknown** (needs owner's Chrome / AliExpress account) | - |

**No supplier price is confirmed today.** Latest verified figures are from 2026-12-12 (research/2026-12-12-supplier-confirmation.md):
filter $11.89 sale / $25.15 list, cartridge $5.79 sale / $12.25 list, free shipping to VA. Costs in `store/costs.json`
already use the list prices (worst case), so nothing there changes.

## Contribution per order at live prices
Assumptions as in research/strategy/offer_inputs.json: 2.9% + $0.30 card fee, $1 handling, 8% refund reserve, no ads,
import duty unknown (0). Floor = $8 and 15% of revenue.

| Offer (live price) | List cost: contribution | +10% code | +10% commission | Sale cost: contribution | +10% code | +10% commission |
|---|---|---|---|---|---|---|
| Filter $39.99 | $9.18 ok | $5.62 NO | $5.18 NO | $22.44 ok | $18.88 ok | $18.44 ok |
| Starter set $69.99 | $11.41 ok | $5.17 NO | $4.41 NO | $37.59 ok | $31.35 ok | $30.59 ok |
| Two bathrooms $74.99 | $15.22 ok | $8.53 NO | $7.72 NO | $41.74 ok | $35.05 ok | $34.24 ok |
| Refill $24.99 | $8.72 ok | $6.49 NO | $6.22 NO | $15.18 ok | $12.95 ok | $12.68 ok |
| Refill 2-pack $38.99 | $8.94 ok | $5.47 NO | $5.04 NO | $21.86 ok | $18.39 ok | $17.96 ok |

Break-even costs for a 10% commission or 10% code (floor still met): filter housing up to about **$22.33**, cartridge up
to about **$10.47**. When the price is read, compare against these two numbers.

## Decisions (on the worst-case list cost, because today's price is unconfirmed)
1. **Store prices: no change.** Every live price clears the floor even at list cost.
2. **Creator commission: hold at 0% for now.** 10% breaks the floor at list cost on every offer; it is fine if the
   filter costs <= $22.33 and the cartridge <= $10.47. The Collabs program is already set to 10% (owner, Dec 12): do
   not send new creator invitations until the price is confirmed.
3. **10% welcome code: no** until confirmed (breaks the floor at list cost on every offer).
4. **Refill plan:** keep refill $24.99 and 2-pack $38.99 (both clear the floor at list cost); no refill discount or
   subscription discount until the price and the sample are confirmed.

Next: re-read the item page in the owner's Chrome (ship to Abingdon VA) as soon as it is online; also check the sample order.
