---
name: merchant-center-feed
description: Keep Kindwater's Google Merchant Center free listings approved and competitive - product data, identifiers, images, shipping/returns, structured data and product-page SEO. Use when listings are limited/disapproved or product data changes.
---

# Google Merchant Center and product SEO

## Purpose
Get every product shown in Google's free listings and organic results with accurate, complete data.

## Methodology
- **Feed comes from Shopify** through the Google & YouTube app; fix data at the source (product title,
  description, images, variants, SKU, brand/vendor, product type), not in Merchant Center by hand.
- **Identifiers:** our products have no GTIN; brand = Kindwater, MPN = our SKU only if it is the
  manufacturer number, otherwise `identifier_exists = false` is correct. Never invent a GTIN or buy
  barcodes without the owner. "Limited" performance from missing GTINs is expected.
- **Titles:** brand + product type + key attribute (e.g. "Kindwater 20-Stage Inline Shower Filter,
  fits 1/2-inch shower arms") using only verified attributes.
- **Policies must match the site:** shipping times/costs and return window in Merchant Center equal the
  store policy pages; mismatches cause misrepresentation flags.
- **Structured data:** Product JSON-LD with price, availability, brand, shipping and return policy
  (theme or `schema` skill); no Review/AggregateRating markup without real reviews.
- **Technical SEO basics:** unique title tag and meta description per page, one H1, descriptive URLs,
  internal links from guides to the product, sitemap submitted, no indexable duplicates.

## Approved tools
Shopify connector (product reads, draft edits), Google & YouTube app in Shopify admin (owner's browser),
Merchant Center (owner's account, view via owner), `seo-audit`, `schema`, `ai-seo` skills.

## Procedure
1. Read product data (connector) and the Merchant Center diagnostics (owner screenshot or browser).
2. List issues by product: disapproved > limited > warnings, with Google's issue text.
3. Fix at source in Shopify drafts / unpublished theme; re-sync; verify status changes in 24-72 h.
4. Check titles/descriptions against claims policy (no health claims) and search intent.

## Quality checklist
- [ ] No disapproved products; reasons for "limited" understood and recorded.
- [ ] Shipping and returns identical on site and in Merchant Center.
- [ ] No GTIN invented; identifier_exists used correctly.
- [ ] Structured data validates (Rich Results Test) with no fake review markup.

## KPIs
Approved products / total, free-listing impressions and clicks (Merchant Center performance), organic
sessions to product pages (ShopifyQL referrer), indexed pages.

## Sources
- Product data specification: https://support.google.com/merchants/answer/7052112
- identifier_exists: https://support.google.com/merchants/answer/6324478
- Misrepresentation policy: https://support.google.com/merchants/answer/6150127
- Product structured data: https://developers.google.com/search/docs/appearance/structured-data/product
- SEO starter guide: https://developers.google.com/search/docs/fundamentals/seo-starter-guide

## Limitations
We cannot read Merchant Center directly (no connector); status comes from the owner's account via
their browser. Free listings performance depends on Google; no ad spend is approved.
Guardrail: anything that publishes, changes a live price, spends money or messages customers/suppliers needs an approved row in `approvals` (docs/APPROVAL_POLICIES.md).
