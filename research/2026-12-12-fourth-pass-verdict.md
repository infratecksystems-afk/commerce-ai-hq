# Seat cushion + lumbar set: fourth pass verdict (2026-12-12)

**Verdict: not yet.** The repo's finance agent rates the set `not_viable` and the decision agent `reject`
(score 26/100, confidence 0.37) at both $59.99 and $44.99, once a public Meta ecommerce cost per purchase
($38.99) is used as the ad cost per order. Status of every supplier figure: **unverified** (search-card only).

## What was checked
| Item | Result | Source |
|---|---|---|
| AliExpress item page 3256808474127348 | Not opened: www.aliexpress.com/item/... redirects (302) to **www.aliexpress.us**, which the session network refuses. Bare `aliexpress.us` is allowed but also redirects to www. | https://www.aliexpress.com/item/3256808474127348.html |
| Search-card quote (third pass) | $15.33, free shipping, "fastest delivery in 7 days", 1K+ sold, 4.9 from 146 reviews. Variant, shipping method, delivery window and store rating still unconfirmed. Search page returned a captcha on the re-check; stopped. | https://www.aliexpress.com/w/wholesale-seat-cushion-lumbar-pillow-set.html?shipToCountry=US&SortType=total_tranpro_desc |
| CJ Dropshipping | Every page redirects to a bot-validation page on **frontend.cjdropshipping.com** (not allowed). Even if allowed, a validation page is a bot check: realistic route is a CJ account + API key. | https://www.cjdropshipping.com/ |
| Alternative supplier | Alibaba (HaoMian) memory-foam seat cushion, $5/piece at 1+ piece, seat only (no lumbar), US shipping not quoted. Bulk/branded option, not a dropship test supplier. | https://www.alibaba.com/product-introduction/Home-office-chair-sedentary-memory-foam_1601009589644.html |
| Demand | Wikimedia page views blocked (**wikimedia.org** not allowed). Secondary write-up says "memory foam seat cushion" search interest peaks June/August. | https://www.accio.com/business/seat-cushions-trends |
| Market price | Comparable seat+lumbar sets about $28-40 at Walmart/Target in search snippets; FORTEM combo $34.99 (reg $44.99); Everlasting Comfort combo $69.99 (22.2K ratings). | https://www.walmart.com/ip/864657727 , https://www.dealmoon.com/en/34-fortem-memory-foam-seat-cushion-lumbar-support-washable/5807667.html , https://www.walmart.com/ip/499929040 |
| Ad cost per order | Meta ecommerce 2026: CPA $38.99, ROAS 1.88, CVR 1.53%. Other trackers: $28.40, ~$34.34. | https://blog.coupler.io/facebook-ads-statistics/ , https://www.superads.ai/facebook-ads-costs/cost-per-purchase/e-commerce |

## Finance run (`python -m commerce_hq import research/2026-12-12-fourth-pass.json`, then decision agent)
| Price | Break-even ad cost/order | Profit/order at $38.99 ads | Optimistic | Pessimistic | Verdict |
|---|---|---|---|---|---|
| $59.99 | $36.82 | -$2.17 | +$12.53 | -$30.12 | not_viable / reject |
| $44.99 | $23.46 | -$15.53 | -$1.88 | -$41.76 | not_viable / reject |

Assumptions (repo defaults): card fee 2.9% + $0.30, $1 handling, 8% refund reserve, $0 customs.

## Why not yet
1. At a typical Meta cost per sale the set loses about $2 per order even at $59.99, and $59.99 is well above the $28-40 most sets sell for.
2. Supplier figures are still search-card numbers; the item page (variant price, shipping method, seller rating) is unconfirmed.
3. No direct demand series yet.

## What would change the verdict
- Seller page confirms the set at <= $15 delivered in <= 12 days, AND either a cheaper traffic source (organic TikTok/short video, no ad spend) or a bundle that lifts order value (e.g. 2-pack at $79.99).

## What a first small test would need the owner to approve (nothing spent, nothing signed up)
| Item | Current price | Source |
|---|---|---|
| Shopify Basic plan | $39/month billed monthly, or $29/month billed yearly; card rate 2.9% + $0.30; review sites also report a $1/month promo for up to 3 months (check at sign-up) | https://www.websitebuilderexpert.com/ecommerce-website-builders/shopify-pricing/ , https://demandsage.com/shopify-pricing |
| Ad test budget (repo rule: 30 orders at break-even) | $1,104.60 (30 x $36.82) | finance_model.test_budget |
| Smaller signal test | $300 would buy about 8 sales at $38.99 per sale (benchmark) | https://blog.coupler.io/facebook-ads-statistics/ |
| One sample order to check quality | about $15.33 (unverified) | AliExpress search above |

shopify.com itself was not reachable from this session, so the plan prices come from review sites and must be confirmed on the Shopify checkout page.
