---
name: store-launch-readiness
description: Check whether the Shopify store can take a real order and list exactly what is missing, with admin links. Use before the first launch and after any settings change.
---

# Store launch readiness

## Purpose
Prove the store can take and fulfil a real order, and list exactly what is missing with admin links.

## Methodology
Read-only checklist across plan, payments, shipping, policies, taxes, theme, domain and tracking; every item verified / missing / blocked with evidence.

## Approved tools
Shopify connector (`store_info`, then its `admin-pages` skill for exact admin links, and `editing-themes` for storefront checks), `marketing:seo-audit` for the homepage and product pages.


## Procedure (read-only)
1. Plan and "ready to sell" state (`store_info`). A paid plan is a subscription: owner decision.
2. Payments provider active, test order possible.
3. Shipping zones and rates match supplier shipping times in the product record.
4. Policies present: refund, privacy, terms, shipping, contact info. Draft them with
   `marketing:content-creation` from the real supplier terms; never promise faster shipping or
   longer returns than the supplier gives.
5. Taxes configured for the selling country.
6. Theme: product page shows price, shipping time, returns, trust info; mobile layout works
   (`theme_screenshot`). Storefront password removed only at launch, after approval.
7. Domain, favicon, logo, contact email.
8. Tracking for later ads: Shopify analytics on; pixels only when an ad account is approved.

## Output
A checklist with verified / missing / blocked per item and the admin link for each missing one.
Changes to settings that cost money or go live (plan, payments, password removal) go to the owner.
Theme edits go to an unpublished theme copy first.

## Quality checklist
- [ ] Each item has evidence (screenshot, query, admin page)
- [ ] Money/go-live settings left to the owner
- [ ] Re-run after any settings change

## KPIs
Launch checklist items done / total (launch.py), time from blocker found to fixed.

## Sources
- Shopify Help Center (setup, payments, shipping, policies): https://help.shopify.com/en/manual
- Shopify test orders: https://help.shopify.com/en/manual/checkout-settings/test-orders

## Limitations
Some settings (payments, policies) are only visible in the owner's admin; the app lacks the policy scope.
