# Kindwater SEO and product-discovery audit

Date: 2026-12-13. Store: wnejeq-hg.myshopify.com (primary domain is still the myshopify.com host).
Live theme read: `gid://shopify/OnlineStoreTheme/191926403226` (role MAIN; its name still says "unpublished", which is stale).
Method: Shopify Admin GraphQL (reads + content-only writes, every write read back), theme files read with theme_bash (no theme writes, nothing published), WebSearch.
Rules applied: no health/skin/hair claims; vitamin C = chlorine only; no thread-size or universal-fit claims; no competitor names in store copy.

Status words: verified = read back from Shopify or seen in theme files; hypothesis = reasoned, not confirmed; unknown = no data.

---

## 1. Keyword and intent map

**Search volumes: unknown.** There is no keyword tool connected (Keyword Planner, Search Console or a paid tool). Google autocomplete (suggestqueries.google.com) is blocked from this container (proxy 403). So the table ranks queries by intent, not by volume. Intent is a hypothesis drawn from what currently ranks for each query (sources below the table).

| Query (US) | Intent | What ranks now (observed) | Target page on Kindwater | Status |
|---|---|---|---|---|
| vitamin c shower filter | buy | Retail product pages and marketplace listings [S1] | `/products/shower-filter` (primary), `/blogs/guides/how-vitamin-c-shower-filter-works` (learn variant) | covered |
| how does a vitamin c shower filter work / do vitamin c shower filters work | learn | Brand help pages and blogs [S1] | `/blogs/guides/how-vitamin-c-shower-filter-works` | covered |
| inline shower filter | buy / compare | Brand landing pages and comparison guides [S4] | `/products/shower-filter`; `/pages/start` should NOT target the same words (see gap 3) | covered |
| inline shower filter vs filtered shower head | compare | Comparison guides [S4] | `/blogs/guides/inline-shower-filter-vs-filtered-shower-head` | covered |
| shower filter for chlorine / best shower filter for chlorine | compare then buy | Listicles, test sites and brand blogs [S2] | `/blogs/guides/how-to-choose-a-shower-filter` (compare), product (buy) | partial: no page has "for chlorine" in its title |
| shower filter cartridge replacement / vitamin c shower filter refill | buy (repeat) | Retail listings [S1] | `/products/refill-cartridge` | covered, but only for Kindwater housings (no compatibility claims for other brands) |
| how often to change shower filter | learn | Guides | `/blogs/guides/how-often-to-change-shower-filter-cartridge` | covered |
| renter shower filter / shower filter for apartment | compare | Renter guides and retail pages [S3] | `/blogs/guides/best-shower-filter-for-renters` | covered |
| shower filter without replacing shower head / keep your shower head | buy / learn | Comparison guides [S4] | `/blogs/guides/how-to-install-a-shower-filter` (learn), `/pages/start` (buy, ads) | covered |
| how to install a shower filter | learn | Install guides [S4] | `/blogs/guides/how-to-install-a-shower-filter` | covered |
| shower filter vs water softener / shower filter hard water | learn | Guides | `/blogs/guides/shower-filter-vs-water-softener` | covered |
| chlorine or chloramine in my water | learn | Government and utility pages | `/blogs/guides/chlorine-or-chloramine-in-tap-water` | covered |
| shower filter gift | buy (seasonal) | Gift guides | `/blogs/guides/shower-filter-gift-guide` | covered |

### Gaps
1. **No "shower filter for chlorine" page title.** The best-fit page is the choose guide. Option: a guide titled around chlorine smell in the shower (chlorine only, sourced to USDA FS / CDC / NSF 177 as the existing guides are). Planned, not written.
2. **No volume data.** Needs Search Console (owner sign-in) or Keyword Planner (Google Ads account). Unknown until then.
3. **`/pages/start` vs the product page.** Both carry "Kindwater Shower Filter" in the SEO title and the same promise. If `/pages/start` is an ad landing page, two pages compete for the same queries. Recommendation: owner decides either (a) keep `/pages/start` indexable but retitle it to the "keep your shower head" angle only, or (b) hide it from search (`seo.hidden` metafield = 1) and use it for ads only. Not changed here, because another thread owns that page.
4. **Handheld shower and "shower filter for handheld shower head".** Covered only as a bullet inside guides. A short guide is possible (fit caveats only, no universal-fit wording). Planned.
5. **Homepage has no meta description** (`shop.description` is null). Owner setting (Online Store > Preferences), not changed by agents.

---

## 2. On-page audit and fixes (GraphQL, content only)

No prices, variants, handles, statuses or publications were changed. Each write was read back with a query.

### SEO titles (<60 chars) and meta descriptions (<155 chars)

| Resource | Before | After | Read back |
|---|---|---|---|
| Product `shower-filter` meta description | 161 chars: "Kindwater inline 20-stage shower filter with a vitamin C layer. Keep your own shower head. Starter set adds 2 extra cartridges. Free US shipping, 30-day returns." | 145 chars: "Inline 20-stage shower filter with a vitamin C layer. Keep your own shower head. Starter set adds 2 cartridges. Free US shipping, 30-day returns." | verified |
| Product `refill-cartridge` SEO title | 60 chars: "Kindwater Vitamin C Shower Filter Cartridge, 20-Stage Refill" | 50 chars: "Kindwater Vitamin C Shower Filter Refill Cartridge" | verified |
| Article `shower-filter-gift-guide` title tag | 68 chars: "Shower Filter Gift Guide: Who It Suits and What to Check \| Kindwater" | 51 chars: "Shower Filter Gift Guide: What to Check \| Kindwater" | verified |

Already within limits (no change): product `shower-filter` title (50), refill description (142), the other 8 article titles (43 to 57) and descriptions (114 to 146), pages contact / shipping / returns / start, collection `shower-filters` (55 / 152).
Not set: page `data-sharing-opt-out` (Shopify privacy page, low value), homepage (owner setting, see gap 5).
Note: the theme appends " – Kindwater" to `<title>` only when the title tag does not already contain the shop name, so the "| Kindwater" titles are not doubled (verified in `snippets/meta-tags.liquid`).

### Image alt text
- Product media (3 on the filter, 2 on the refill, one image shared): all have descriptive alt text. Verified. No change.
- Article featured images (9): all have alt text. Verified. No change.
- Article bodies contain no inline `<img>` tags. Verified.
- Optional: the first product alt is about 150 characters; it could be trimmed, but it carries an honest "supplier photo" note, so it was left as is.

### Internal links

Rule: each guide links to a product and 1-2 sibling guides; the product description links to the install guide.

| Page | Before | Fix | Read back |
|---|---|---|---|
| Product `shower-filter` | no link to the install guide | added "See the step-by-step install guide" in the "Fits in a few minutes" bullet | verified |
| how-to-install-a-shower-filter | product yes, no sibling guide | added links to how-often and renters guides | verified |
| how-often-to-change-shower-filter-cartridge | refill only, no sibling | added links to vitamin-C and install guides, plus the filter product | verified |
| chlorine-or-chloramine-in-tap-water | no product, no sibling | added links to vitamin-C and choose guides, plus the filter product ("if your water is chlorinated") | verified |
| shower-filter-vs-water-softener | product yes, no sibling | added links to chlorine-or-chloramine and choose guides | verified |
| how-to-choose-a-shower-filter | refill only (siblings yes) | added "The Kindwater shower filter is the inline type." in section 5 | verified |
| inline-vs-filtered-head, vitamin-C, renters, gift | already met the rule | none | verified |

Rollback: the "before" bodies are the same text minus the added sentence or final "Related guides" / "Next" paragraph.

---

## 3. Structured data (theme `191926403226`, read only)

### What exists (verified in theme files)
| Type | Where | Notes |
|---|---|---|
| Product / ProductGroup + Offer | `sections/product-information.liquid`, `featured-product.liquid`, `featured-product-information.liquid` via `{{ product \| structured_data }}` | Shopify outputs Product (no variants) or ProductGroup (variants) with brand, image, offers (price, currency, availability, url) [S9] |
| Article | `sections/main-blog-post.liquid` via `{{ article \| structured_data }}` | Shopify-generated |
| Organization + MerchantReturnPolicy | `sections/header.liquid` | 30 days, US, return by mail, customer pays return shipping, full refund, link to `/pages/returns`. Matches the returns page (verified: "Return shipping for a change of mind is paid by you"). Google accepts a store-wide return policy nested under Organization [S7] |

### What is missing or wrong (recommendations for the store/theme thread)
1. **Shipping details missing.** No `shippingDetails` on Offers and no `hasShippingService` on Organization. Google supports both [S8][S10]. Free US shipping is verified; the 10-20 day window is verified as a total, but the split into handling time and transit time is unknown. Ops must confirm the split before markup is written.
2. **Organization `url` is wrong on most pages.** It is `request.origin | append: page.url`, so on `/pages/x` it outputs that page URL, and elsewhere it relies on `page` being empty. Use `shop.url` (or `request.origin | append: routes.root_url`).
3. **Organization has no `logo`.** `settings.logo` is not set, so the logo line never renders. Upload a logo in theme settings.
4. **No BreadcrumbList anywhere.** Add one for products (Home > Shower filter & refills > product) and articles (Home > Guides > article).
5. **No Offer-level `hasMerchantReturnPolicy`.** Optional because the Organization-level policy exists [S7]. Note that used cartridges cannot be returned (returns page). If the theme thread adds Offer-level policies, keep the refill's policy accurate.
6. **`og:image` uses `http:`.** Use `https:`. The secure_url tag is already correct.
7. **FAQ sections (`kw-faq`) have no FAQPage markup.** Not recommended: since 2023 Google shows FAQ rich results only for well-known government and health sites [S11].
8. **Primary domain.** All canonicals and JSON-LD URLs use the myshopify.com host. Connecting a custom domain before Search Console setup avoids re-verifying later (owner purchase; needs approval).

---

## 4. Sitemap and indexing

- Online Store password protection: **off** (verified, `onlineStore.passwordProtection.enabled = false`). Pages are reachable by crawlers.
- No `templates/robots.txt.liquid` in the theme (verified), so Shopify's default robots.txt applies. No `noindex` in layout, sections, snippets or templates (verified by grep).
- No product, article or page in scope has an `seo.hidden` metafield (verified in the metafield reads).
- Canonical tag: `{{ canonical_url }}` in `snippets/meta-tags.liquid` (verified).
- Both products are published to Online Store, Shop, Google & YouTube and Pinterest (verified).
- Sitemap: Shopify generates `/sitemap.xml` automatically. **Not fetched**: the storefront host is blocked from this container, so its contents are unverified.
- **Search Console: blocked.** It needs the owner's Google sign-in to verify the property and submit `/sitemap.xml`. Chrome is offline tonight. Owner step for later: add the property (domain or URL prefix), verify (HTML tag via the theme thread or DNS), then submit the sitemap.

---

## 5. Merchant Center "Limited"

### What Google says (sources)
- Google flags "Limited performance due to missing identifiers" when GTIN, MPN or brand are missing or not recognised. Products should carry correct identifiers, and `identifier_exists` may be needed [S5].
- `identifier_exists = no` is for products that have no GTIN/MPN/brand, such as custom or one-of-a-kind goods. Do not use it when identifiers exist [S6].
- If you are the manufacturer and have no official brand, use the shop name as the brand plus an MPN you choose. Where there is doubt, do not send an MPN [S6].
- Shopify community threads report that the Google & YouTube app's "custom product" setting (which maps to `identifier_exists = no`) does not always reach Merchant Center or reverts. Merchants work around this with a Merchant Center feed rule. This is anecdotal [S12][S13].

### What our products carry (verified via GraphQL)
| Field | shower-filter | refill-cartridge |
|---|---|---|
| GTIN / barcode | none on any of the 4 variants | none |
| `mm-google-shopping.custom_product` | `true` (product level) | `true` (product level) |
| `mm-google-shopping.condition` | `new` | `new` |
| Brand (vendor) | Kindwater | Kindwater |
| MPN | not set (SKUs exist: KW-HEAD-1, KW-SET-3) | not set (KW-REFILL-1, KW-REFILL-2) |
| Category (Shopify taxonomy) | Hardware > Plumbing > ... > Shower Parts > Shower Water Filters | same |
| Product type | Shower Filter | Shower Filter Cartridge |
| Images | 3 | 2 (one shared with the filter) |
| Variant-level Google metafields | none | none |
| Published to Google & YouTube | yes | yes |

No GTIN was invented, and none should be. A real GTIN comes only from GS1 (paid, owner decision) or from the manufacturer if the supplier's product already has a registered barcode under their brand.

### Verified vs hypothesis
- **Verified:** there is no GTIN; custom_product is `true`; brand, condition, category and images are present; MPN is absent.
- **Hypothesis 1 (most likely):** "Limited" is the missing-GTIN demotion. Kindwater is a private-label version of a supplier product, not a one-of-a-kind item, so Google may treat `identifier_exists = no` as weaker than a real GTIN. Google's guidance for the brand owner is brand + own MPN [S6].
- **Hypothesis 2:** the app may not be passing `identifier_exists = no` [S12][S13]. Check in Merchant Center > Products > item > attributes (owner sign-in needed).
- **Hypothesis 3:** other causes: new account under review, shipping/returns not set in Merchant Center, or the myshopify.com domain. Unconfirmed, because Merchant Center is not visible from here.
- **Unknown:** the exact Merchant Center diagnostic text. No Merchant Center access from this container.

### Options (owner decisions; no change made)
1. Do nothing: products stay eligible with limited reach.
2. Set MPN = own SKU (KW-HEAD-1 etc.) with brand Kindwater, per Google's own-brand guidance [S6]. This is a content change, but it affects the ads feed, so it needs an approval record.
3. Buy GS1 US GTINs for the 4 variants (paid; needs approval and owner launch authorisation).
4. If the app is dropping the flag: add a Merchant Center feed rule `identifier_exists = no` (owner sign-in).

---

## Theme recommendations (for the theme/store thread; nothing written here)
1. Add `shippingDetails` (OfferShippingDetails) or Organization `hasShippingService`: free US shipping, with handling/transit days once ops confirm the split.
2. Fix Organization JSON-LD `url`: use `shop.url`, not `request.origin | append: page.url`.
3. Upload a logo so Organization `logo` renders.
4. Add BreadcrumbList JSON-LD for product and article templates.
5. Optional: Offer-level `hasMerchantReturnPolicy`, accurate for the refill (used cartridges not returnable).
6. Change `og:image` from `http:` to `https:`.
7. Do not add FAQPage markup (no rich-result benefit for this site type).
8. Decide `/pages/start` intent: retitle it to the "keep your shower head" angle, or hide it from search if it is ads-only.
9. Owner settings: homepage meta description (Preferences), custom domain, Search Console verification and sitemap submission.

## Other flag (not SEO, outside this thread's scope)
- `/pages/returns` lists the return contact email as an InfraTeck address. CLAUDE.md keeps Commerce AI HQ separate from InfraTeck. The store thread should confirm whether this is intended.

---

## Sources
- [S1] Vitamin C shower filter retail listings (WebSearch 2026-12-13): https://www.ulta.com/p/glow-shower-filter-with-vitamin-c-hyaluronic-acid-pimprod2057854 , https://www.walmart.com/ip/1291935306 , https://pickiniki-oumnalxwgjk-copy.gorgias.help/en-US/what-are-the-benefits-of-the-vitamin-c-filter-in-your-showerhead-1152770
- [S2] "best shower filter for chlorine" results: https://waterfilterguru.com/best-shower-water-filter-reviews/ , https://inspectandtest.net/guides/best-shower-filter/ , https://www.tapwaterdata.com/filters/contaminant/chlorine
- [S3] Renter results: https://filterbaby.com/blogs/experts/the-renters-guide-to-better-shower-water , https://theeverygirl.com/sproos-shower-filter-review/
- [S4] Inline vs filtered head results: https://naorbrown.github.io/the-clean-pantry/guides/water/shower-filters , https://aquabliss.com/pages/inline-shower-filter , https://dgfloors.com/shower-filter-installation/
- [S5] Google Merchant Center Help, missing identifiers: https://support.google.com/merchants/answer/6098295
- [S6] Google Merchant Center Help, identifier_exists: https://support.google.com/merchants/answer/6324478 ; MPN: https://support.google.com/merchants/answer/6324482 ; UPI: https://support.google.com/merchants/answer/160161
- [S7] Google Search Central, MerchantReturnPolicy: https://developers.google.com/search/docs/appearance/structured-data/return-policy
- [S8] Google Search Central, merchant listing (Product, Offer): https://developers.google.com/search/docs/appearance/structured-data/merchant-listing
- [S9] Shopify Liquid `structured_data` filter: https://shopify.dev/docs/api/liquid/filters/structured_data
- [S10] Google Search Central, shipping policy (ShippingService): https://developers.google.com/search/docs/appearance/structured-data/shipping-policy
- [S11] Google Search Central blog, HowTo/FAQ rich result changes (Aug 2023): https://developers.google.com/search/blog/2023/08/howto-faq-changes
- [S12] Shopify Community, Google channel custom identifier issue: https://community.shopify.com/t/google-channel-product-custom-identifier-issue/49849
- [S13] Shopify Community, missing GTIN threads: https://community.shopify.com/t/limited-performance-due-to-missing-value-gtin/83539 , https://community.shopify.com/t/how-to-fix-the-missing-gtin-value-error-in-google-merchant-center/71591
