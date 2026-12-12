# Fifth pass: does any product survive ad costs? (2026-12-12)

**Verdict: no product we can source today makes money with paid ads at typical costs.** The only candidate the
finance agent rates `viable` is a vitamin C filtered shower head sold **without ads** (free Google listings,
organic short video), and its sales volume is unknown. Every supplier figure is a search snippet (unverified).

## Network check (2026-12-12 ~16:35 UTC, commerce-ai-hq environment)
| Host | Result |
|---|---|
| www.aliexpress.us | Home page opens, but every search and item page redirects through **login.aliexpress.com**, which is not allowed. |
| www.aliexpress.com | Now refused (it worked in the third pass). |
| frontend.cjdropshipping.com | Reachable (404 at root); CJ product pages still sit behind a bot check, so CJ needs an account + API key. |
| wikimedia.org | Reachable, but answers 429 "too many requests" (shared network address). |
| apps.shopify.com, www.shopify.com, wnejeq-hg.myshopify.com | Not allowed in this session. |
| Claude's built-in browser on the owner's computer | Not available to this thread. |

## Ad cost per sale used
| Channel | Cost per sale | Source |
|---|---|---|
| Meta (Facebook/Instagram) | $40.10 median (Dec 2025-Nov 2026) | https://triplewhale.com/blog/facebook-ads-benchmarks |
| Google Shopping | ~$34.55 derived ($0.66 CPC / 1.91% conversion), estimate | https://dev.to/rogozano/average-cpc-ecommerce-google-ads-2026-shopping-ads-benchmarks-conversion-rate-data-7dg |

## Finance and decision run (`python -m commerce_hq import research/2026-12-12-fifth-pass.json`, decision agent)
| Candidate | Price | Most we could pay per sale | Profit per order (expected) | Bad case / good case | Verdict |
|---|---|---|---|---|---|
| Vitamin C shower head, Meta ads | $44.99 | $22.97 | -$17.13 | -$43.96 / -$3.18 | not_viable, reject |
| Shower kit (head + 2 refills), Google Shopping | $64.99 | $24.71 | -$9.84 | -$37.81 / +$4.92 | not_viable, reject |
| Vitamin C shower head, no ad spend | $39.99 | n/a | +$18.51 | +$12.31 / +$22.09 | viable, research_more (volume unknown) |
| Fulton Classic Insole via Shopify Collective, no ads | $48.00 | n/a | +$7.87 | -$1.03 / +$12.90 | marginal, research_more |

Assumptions (repo defaults): card fee 2.9% + $0.30, $1 handling, 8% refund reserve. AliExpress shipping $3-4 is an
assumption (snippets showed none). Collective margin 30% is an assumption inside Shopify's stated 20-40% range.

## Why paid ads fail here
To pay $40 per sale and still keep $8, a product needs about $49 left after fees and product cost. With a $15 landed
cost that means a price of about $72 or more, and with $25 landed about $84 or more. Six screened products plus these
four all sell at $28-65 in the market, so the price would not be believable.

## Sources for prices
- AquaBliss vitamin C filter $36.99, cartridge $17.99 (Walmart, snippet): https://www.walmart.com/ip/Voesh-Vitamin-C-Shower-Filter-Aromatherapy-Shower-Head-Filter-Blossom-Bliss/1397076909
- Jolie replacement filter $36, replace every 90 days: https://www.urbanoutfitters.com/shop/jolie-the-replacement-showerhead-filter
- AliExpress vitamin C filters from $12.82 (snippet): https://www.aliexpress.us/w/wholesale-vitamin-c-shower-filter.html
- AliExpress 15-stage cartridge $7.54 (snippet): https://www.aliexpress.us/item/3256812634571650.html
- Cartridge 4-packs $21.95-$64.92: https://www.homedepot.com/p/Lukvuzo-20-Stage-Shower-Filter-Replacement-Water-Filter-Cartridge-with-Vitamin-C-4-Pack-HSPH007FS153/330752657
- Collective margins usually 20-40%: https://changelog.shopify.com/posts/collective-retailer-margins-now-support-decimal-points ; free for eligible US stores: https://help.shopify.com/en/manual/online-sales-channels/shopify-collective/retailers/installation
- Collective listings (Fulton $48, 4.5 from 2,089; Crystal Quest $44.95; Sentry H2O $109.99): Shopify connector search, 2026-12-12.
- Acupressure mat sets checked and dropped: $14.99-$45.91 at Walmart/Target: https://www.walmart.com/ip/50997720

## Recommendation
Do not spend on ads yet. Run a **no-ad-spend test** of the vitamin C shower head (with refill cartridges as a repeat
item) and, in parallel and free, install Shopify Collective to see real US-brand margins. Wording must avoid health or
"removes fluoride" claims unless a supplier shows certification.

## What a first small test needs the owner to approve
| Item | Current price | Source |
|---|---|---|
| Shopify Basic plan (store cannot take payments without it) | $39/month monthly, or $29/month yearly; card rate 2.9% + $0.30. Confirm at checkout (shopify.com not reachable here). | https://www.websitebuilderexpert.com/ecommerce-website-builders/shopify-pricing/ |
| One sample shower head + one cartridge to check quality and delivery time | about $20.36 + shipping (snippets, unverified) | AliExpress links above |
| Supplier access: allow login.aliexpress.com in the environment, or open a free CJ account and add its API key as an environment variable | $0 | - |
| Install Shopify Collective (free for eligible US stores) to see real margins | $0 | Shopify help link above |
| Ad budget | $0 for this test | - |
