# Store build: Kindwater (2026-12-12)

Status: **partial**. Storefront built in Shopify (theme committed, not yet published); not able to take orders by design.

## Decisions (made by the build thread under the owner's delegation, 2026-12-12)
| Decision | Choice | Why |
|---|---|---|
| Product direction | Vitamin C filtered shower head + refill cartridge, no paid ads | Only `viable` candidate in research pass 5 (`research/2026-12-12-fifth-pass-verdict.md`, PR 8) |
| Supplier and product form (2026-12-12 18:15 UTC) | Inline 20-stage shower filter (fits the customer's own shower head) + refill cartridge from AliExpress 3256809230136700 | Only listing with matching refills and margins over the floor; handheld vitamin C heads failed the floor at repeatable prices (`research/2026-12-12-supplier-confirmation.md`) |
| Brand name | **Kindwater** | Web search 2026-12-12 found no shower/bath brand using it ("Tidewell" collides with a Florida hospice; "Rinsewell" is a registered LLC in the same class). Not a USPTO check: do one before buying a domain or packaging. |
| Look | Warm cream `#F6F1E9`, deep green `#1F2A26`, sage `#7C8F7A`; Fraunces headings, Karla body | Category leaders (Jolie, Canopy) use calm, warm-neutral, editorial layouts; ours is original in name, copy, palette and art |
| Prices | Head $39.99; Starter set (head + 2 cartridges) $64.99; Refill $22.99; 2 refills $31.99 (raised from $16.99 / $29.99 on 2026-12-12 17:35 UTC to clear the margin floor, owner approved; see DECISIONS.md) | Research: AquaBliss head $36.99 / cartridge $17.99 (Walmart). Unit costs still estimates (head ~$12.82, cartridge ~$7.54, AliExpress snippets, unverified). |
| Shipping | Free US standard, "7 to 15 business days"; Express removed | Supplier ship window 7-15 days (research estimate); we cannot honour express |
| Returns | 30 days; used cartridges excluded unless faulty; damaged items replaced free | Common in category; hygiene exception |

## What is in the store (verified by API reads and theme screenshots, 2026-12-12)
- Products `filtered-shower-head` (id 15634729402522) and `refill-cartridge` (id 15634730254490): ACTIVE, published to Online Store + Shop, tagged `verify-before-launch`, **inventory tracked at 0 with "deny" so they show Sold out and cannot be bought**. No photos yet.
- Pages: Shipping (`/pages/shipping`), Returns & refunds (`/pages/returns`), Contact us (rewritten in English), Your privacy choices (renamed).
- Menus: main = Shower head, Refills, Shipping, Contact; footer = Shipping, Returns & refunds, Contact, Search, Your privacy choices.
- Shipping: US market now has one rate, "Free standard shipping" $0 (old $8 Standard and $15 Express deleted). The store uses market-driven shipping, so the change was made with `marketUpdate`.
- Theme "Horizon" (gid 191913951386, the live theme) commit `5d1fbd79`: new sections `kw-hero`, `kw-promises`, `kw-steps`, `kw-split`, `kw-products`, `kw-faq`; snippets `kw-styles`, `kw-diagram` (original SVG of the cartridge); header text-logo setting; new palette/fonts; homepage and product templates. **Waiting for the owner's yes to publish.**
- Hero image: AI-generated with Canva for this store (no third-party photo), file `kindwater-hero.jpg`.
- Policy texts in `store/policies/*.html`. They could not be saved as Shopify policies: the Shopify connector lacks `write_legal_policies`.

## Claims rules applied
No health or skin claims, no removal percentages, no certifications, reviews, badges or scarcity. Category facts used:
- US utilities disinfect with chlorine or chloramine: https://www.cdc.gov/drinking-water/about/about-water-disinfection-with-chlorine-and-chloramine.html (URL from memory, not opened from this network: re-check)
- Ascorbic acid (vitamin C) neutralises chlorine and chloramine: https://www.fs.usda.gov/t-d/pubs/htmlpubs/htm00232854/ (URL from memory, not opened from this network: re-check)
- NSF/ANSI 177 is the shower-filter chlorine standard (brands cite it): https://www.nbcnews.com/select/shopping/best-filtered-showerheads-rcna153901
Product-specific facts to confirm on the supplier's own page before launch (tag `verify-before-launch`): handheld with hose and bracket, vitamin C + KDF cartridge, fits US 1/2-inch arm, cartridge life 2-3 months, ship time 7-15 business days.

## Go-live steps (owner unless noted)
1. Publish the Kindwater theme (owner yes, then Claude publishes).
2. Settings > General: store name "Ma boutique" -> "Kindwater".
3. Settings > Languages: add English and make it the default (store is French today; buttons say "Épuisé").
4. Settings > Policies: paste the five texts from `store/policies/`.
5. Settings > Payments: turn on Shopify Payments (bank details: owner only).
6. Order one sample (about $20 + shipping, estimate) from a confirmed supplier; Claude checks the listing, takes product photos from it, then sets stock tracking off and removes the `verify-before-launch` tag.
7. Remove the store password (Online Store > Preferences).
