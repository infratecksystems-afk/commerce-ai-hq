---
name: supplier-fulfillment-qc
description: Manage Kindwater's supplier, quality control and order fulfilment - supplier scoring and negotiation, sample inspection, order placement checklist, tracking, delays and returns. Use for any supplier contact, sample, order to fulfil or delivery problem.
---

# Supplier, quality control and fulfilment

## Purpose
Ship every order as promised, with a product that matches the listing, at a cost that keeps the margin.

## Methodology
- **Supplier scorecard:** item-page price (list vs sale), shipping time/cost to the US, store rating and
  age, units sold, review photos, response time, return terms, backup supplier. Re-check prices when a
  rolling sale ends.
- **Negotiation (later volume):** ask for written unit price at 10/50/100 units, consistent packaging
  without marketplace branding, inserted card permission, faster line (e.g. AliExpress Choice) and a
  defect replacement policy; get answers in writing in the platform chat. Messages need owner approval.
- **Quality control on the sample:** match against listing (stages, materials, thread size, what's in the
  box), leak test on a real shower arm, smell, flow, packaging condition, photos of every check.
  Listing facts stay "verify-before-launch" until this passes.
- **Fulfilment:** each paid order is placed with the supplier by the owner (their account and card)
  within 24 h; record supplier order id + tracking; update Shopify fulfilment with tracking; watch for
  "past ship promise" (Order Monitor).
- **Promises we keep:** shipping times shown on site come from the supplier's real range; if an order
  will be late, the customer is told and offered a cancel/refund (FTC mail order rule).

## Approved tools
Owner's Chrome (Claude in Chrome) for AliExpress reading, DSers (free plan, owner installs) for order
linking later, Order Monitor agent (`orders.scan_orders`), `customer-support-reply` skill for delay messages,
`supplier.md` memory / research/ supplier files.

## Procedure
1. New paid order (P0): read it, prepare the exact supplier cart (variant, quantity, address from Shopify
   admin, never copied into the repo) and hand the owner a one-tap checklist to place it.
2. Record supplier order id and tracking; mark fulfilled with tracking in Shopify (approval-gated write).
3. Daily: Order Monitor findings; late orders -> draft a customer update for approval.
4. Sample arrival: run the QC checklist with the owner's phone photos; update product facts.

## Quality checklist
- [ ] Supplier price and shipping re-checked within 7 days of a price decision.
- [ ] Every paid order placed with the supplier within 24 h.
- [ ] Tracking added to every fulfilled order.
- [ ] QC passed before removing verify-before-launch tags.

## KPIs
Time to place supplier order, delivery days (order to delivered), late-order rate, defect/return rate,
landed cost per unit vs plan.

## Sources
- FTC Mail, Internet, or Telephone Order Merchandise Rule: https://www.ftc.gov/business-guidance/resources/business-guide-ftcs-mail-internet-or-telephone-order-merchandise-rule
- Shopify, fulfilling orders: https://help.shopify.com/en/manual/fulfillment/fulfilling-orders
- Internal: research/2026-12-12-supplier-confirmation.md (PR 13), research/US_SUPPLIER_SEARCH.md.

## Limitations
Supplier orders, payments and supplier messages are the owner's actions (approval-gated, their account).
AliExpress pages often block the cloud; reading uses the owner's browser. No sample inspected yet.
