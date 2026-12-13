---
name: offer-economics
description: Design and price Kindwater offers (good-better-best, starter and refill bundles, cross-sells, subscriptions, guarantees) and prove each keeps the owner's $8 and 15% contribution floor. Use before proposing any price, bundle or offer.
---

# Offer engineering and unit economics

## Purpose
Make offers more attractive without discounts that lose money, and show the profit of every offer
before anyone proposes it.

## Methodology
- **Contribution per order** = price - product cost - shipping cost - payment fees
  (Shopify Payments online rate for the plan) - other variable costs (packaging, app % fees,
  affiliate commission when applicable). Floor: >= $8.00 AND >= 15% of price. Use list (not sale)
  supplier prices unless the sale is confirmed for the selling period.
- **Good / better / best:** single filter, starter set (filter + refills), refill packs. The middle
  option should be the best value per month of use, stated honestly.
- **Bundles and refills** carry the repeat purchase: price refills so a customer's yearly cost is
  clear (cartridge life only from the supplier spec, labelled as such).
- **Subscriptions** only when: refill interval is known from the supplier spec, a subscription app's
  fees are counted, and the owner approves (financial obligation). Shopify Subscriptions app first.
- **Guarantees** only if we can honor them from margin and supplier terms (e.g. return window vs
  AliExpress shipping time); price the expected refund cost into contribution.
- **Honest pricing:** no fake "compare at" prices, no countdown timers, no invented scarcity.

## Approved tools
Pricing Guard (`commerce_hq/agents/operations.py`, `store/costs.json`), `commerce_hq/finance_model.py`,
`offers` and `marketing-psychology` skills (vendored), Shopify connector (read).

## Procedure
1. Pull current prices (store), supplier list prices and shipping (supplier record), fee rates (source).
2. For each offer variant compute contribution $ and %; flag any under the floor.
3. Compare against competitor offers (customer-voice-research / competitor files).
4. Write the proposal: offer, price, contribution, risk, what the customer sees, approval needed.
5. Live price or offer changes go through an approval card; never write them directly.

## Quality checklist
- [ ] All costs sourced and dated; estimates marked.
- [ ] Floor checked on every variant, including after affiliate commission.
- [ ] No compare-at price unless the item really sold at that price recently.
- [ ] Subscription/guarantee proposals list the obligation and the owner approval needed.

## KPIs
Contribution per order, AOV, starter-set share of orders, refill attach rate, refund rate.

## Sources
- Shopify Subscriptions app: https://help.shopify.com/en/manual/products/purchase-options/shopify-subscriptions
- Shopify Payments rates by plan: https://www.shopify.com/pricing
- FTC Guides Against Deceptive Pricing (16 CFR 233): https://www.ecfr.gov/current/title-16/chapter-I/subchapter-B/part-233
- FTC Mail, Internet, or Telephone Order Merchandise Rule (shipping promises): https://www.ftc.gov/business-guidance/resources/business-guide-ftcs-mail-internet-or-telephone-order-merchandise-rule

## Limitations
Supplier prices on AliExpress change with rolling sales; re-check before each price decision. Duty and
returns cost are estimates until real orders. Price and offer changes are approval-gated.
