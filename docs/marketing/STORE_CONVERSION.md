# Kindwater: store ready to convert (no-ads plan), 2026-12-12

Status: **implemented-untested** with buyers (no traffic yet; the store is password-locked with zero stock).
Store data changes are **live in Shopify** (verified by API reads). Theme changes are **committed but not published**
(theme Horizon gid 191913951386, commit `9974c178`): visitors see them only after the owner's publish tap.
Prices, stock, password, payments and anything paid were **not touched**.

Product facts come from the supplier confirmation (research/2026-12-12-supplier-confirmation.md, PR 13):
inline 20-stage filter with a vitamin C layer, fits between the shower arm and the customer's own head, box =
housing with cartridge + plumber's tape + 2 washers, cartridge life 4-6 months (maker), free delivery 9-16 days.

## What changed

### Store data (live now)
| Item | Change |
|---|---|
| Shower filter product | Handle `filtered-shower-head` -> **`shower-filter`** (Shopify redirect kept, so old links still work). New description built for buying decisions: why people choose it, what's in the box, inside the cartridge (with USDA source), will it fit, shipping and returns, good to know. SEO title "Vitamin C Shower Filter, 20-Stage Inline \| Kindwater". Shopify category: Shower Water Filters. |
| Refill product | Rewritten: when to change it (4-6 months, maker), how to swap, 2-pack saving, hygiene return rule. SEO title/description. Category Shower Water Filters. |
| Both products | Google channel metafields `mm-google-shopping.custom_product = true` (no GTIN; we're the brand) and `condition = new`, so the Google & YouTube app can submit them without barcodes. Tag `verify-before-launch` kept. |
| Shipping page | Old "7 to 15 business days after they ship" replaced with the supplier's real window: hand-off in 1-2 business days, delivery 9-16 days, **most orders arrive 10 to 20 days after you order**. Late-order rule now 30 days after ordering. Meta description added. |
| Returns page | "shower head" -> "shower filter"; new "Doesn't fit your shower?" paragraph; meta description. |
| Contact page | Fit help now asks for a photo of the shower arm with the head on it; meta description. |
| Collection | New **"Shower filter & refills"** (`/collections/shower-filters`), both products, SEO text, on Online Store + Shop. Hidden homepage collection renamed from French "Page d'accueil" to "Home page". |
| Blog | French "Actualités" renamed **Guides** (`/blogs/guides`, redirect kept, comments closed) with 4 original articles (copies in `store/content/articles/`): install without replacing your head; how often to change a cartridge; chlorine or chloramine (how to read your water report); shower filter vs water softener. |
| Menus | Main: Shower filter, Refills, Guides, Shipping, Contact. Footer: Shop all, Guides, Shipping, Returns & refunds, Contact, Search, Your privacy choices. |

### Theme (committed, waiting for the owner's publish tap)
| Area | Change |
|---|---|
| Homepage hero | "Filter your shower. Keep your shower head." + what it is and where it goes; button to the filter. |
| Promise bar | Free US shipping · 30-day returns · Keep your own shower head · Real people answer your email (the stale "Refill cartridges $16.99" removed). |
| Steps | Unscrew your head → add the filter (tape is in the box) → swap the cartridge every 4-6 months (was "handle", "2-3 months"). |
| Diagram | Redrawn: shower arm → filter (vitamin C, KDF, carbon; 20 layers) → **your own shower head** (was a handheld head). |
| Product cards | Fixed: the filter card had vanished after the handle change; blurbs rewritten. |
| New "What's in the box" section | Housing + cartridge, tape, 2 washers, plus a Starter set card (3 cartridges in total; costs less than buying refills one by one at today's prices: $64.99 vs $39.99 + $31.99). |
| FAQ (homepage and product page) | 10 real objections: fit, keep my head, will it sit lower, handheld heads, cartridge life, what vitamin C does (chlorine only, USDA source), water pressure, hard water, shipping time (10-20 days), returns. |
| Footer signup | "Guides and refill reminders" with honest copy (was a promise of reminders with no automation behind it). |
| Structured data | Organization now carries a `MerchantReturnPolicy` (US, 30 days, by mail, customer pays change-of-mind return shipping, full refund) per [Google's return policy markup](https://developers.google.com/search/docs/appearance/structured-data/return-policy). Product and Article JSON-LD already come from the theme (`structured_data`). FAQPage markup skipped: Google limits FAQ rich results to authoritative government and health sites. |

### Repo
`store/policies/` shipping, refund and terms texts updated to match (owner still pastes them in Settings > Policies);
`.claude/product-marketing.md` updated to the confirmed product; email drafts in `docs/marketing/EMAILS.md`.

## Claim sources used on the site
- Vitamin C reacts with chlorine / used to dechlorinate water: USDA Forest Service tech tip,
  https://www.fs.usda.gov/t-d/pubs/html/05231301/05231301.html (search result 2026-12-12; host blocked from our network).
  It covers **chlorine only**: the old FAQ's "chlorine and chloramine" was corrected. Chloramine claims appear only in
  vitamin C product vendors' literature, so we don't make them.
- Utilities disinfect with chlorine or chloramine: CDC, https://www.cdc.gov/drinking-water/about/about-water-disinfection-with-chlorine-and-chloramine.html
- Chloraminated water meeting standards is safe for bathing: EPA, https://www.epa.gov/dwreginfo/chloramines-drinking-water
- Annual water quality report (CCR) by July 1: EPA, https://www.epa.gov/ccr
- Hardness classes (calcium/magnesium, mg/L): USGS, https://www.usgs.gov/water-science-school/science/hardness-water
- Product facts: supplier listing AliExpress 3256809230136700 (PR 13).

## Still to confirm on the sample (before the password comes off)
- Thread fits a US 1/2-inch arm by hand (site says "US arms use 1/2-inch; maker lists universal fit").
- Box contents match (housing + cartridge, tape, 2 washers). Material (spec sheet says stainless, photos show plastic):
  the site doesn't name a material.
- Length of the filter (for the "sits lower" FAQ, add the measurement).
- Real install time (site says "a few minutes").
- Then: product photos from the sample, remove `verify-before-launch`.

## Free Google listings (organic Shopping tab)
Products synced through Shopify's free **Google & YouTube** app can show free on Google's Shopping tab in the US;
accounts created through the app are opted in automatically
([Google help](https://support.google.com/merchants/answer/13692890), [Shopify help](https://help.shopify.com/en/manual/online-sales-channels/google/getting-setup/connect)).
Ready on our side: product category, no-GTIN flag, condition, SEO titles/descriptions, shipping and return pages,
contact page, return-policy markup. Google needs product photos and an open store to approve listings, so this goes
right after the sample photos and the password removal.

**Owner step (needs your Google sign-in):** install Google & YouTube (https://apps.shopify.com/search?q=google%20youtube),
sign in with the Google account you want to own the listings, let the app **create a new Merchant Center account**,
choose United States, and accept Google's terms. Then tell us; we check the product feed and fix any warnings.
Do not connect Google Ads or add a payment method: ads are not approved.

## Video scripts (docs/marketing/VIDEO_WEEK_1.md)
**Done 2026-12-12 18:30 UTC:** the changes below are applied in this PR's copy of VIDEO_WEEK_1.md (supersedes PR 11's
version) and in the project folder copy. Prices were taken off the on-screen text: check them in the store on posting day.

Original flags (PR 11 was written for a handheld head):
| Script | Change needed |
|---|---|
| Bio (owner step 3) | "Vitamin C filtered shower heads" -> "Vitamin C shower filters. Keep your own shower head." |
| Video 1 | Last card: "at the shower head" -> "before it reaches your shower head". Otherwise fine. |
| Video 2 | Shot 4: "vitamin C filtered shower head and refills" -> "vitamin C shower filter and refills". Ending price line: check the store first. |
| Video 3 | Shot 4 fine ("cartridge"). Keep the "no chloramine" rule. OK as is. |
| Video 4 (unboxing) | Rewrite: hook "$39.99 shower head" -> "$39.99 shower filter"; contents are housing with cartridge, plumber's tape, 2 washers (no head, hose or holder); "Refills are $16.99" -> current refill price ($22.99 single, $31.99 for 2 today). |
| Video 5 (install) | Rewrite: the old head goes **back on**. New flow: unscrew head → tape the arm clockwise → screw on filter → tape filter outlet → screw your head back on → run water. Hook "Renters: no tools" only if true on the sample. Title: "Filter your shower without changing your shower head". |
| Video 6 (cartridge) | "Twist the head open" -> "unscrew the housing"; "every 2-3 months" -> "about every 4 to 6 months (maker's rating)"; prices -> $22.99 / 2 for $31.99 (check first). |
| Video 7 | Fine; add "It DOESN'T: replace your shower head. You keep yours." as a positive line. |

## How we'll know it's working (no ads)
Weekly from the daily shift: Shopify sessions by source (organic search, social, direct), product page conversion,
add-to-cart rate, Google Search Console impressions for the 4 guides (Search Console needs the owner's Google sign-in
too; optional), refill reorder rate from 4 months after the first orders.
