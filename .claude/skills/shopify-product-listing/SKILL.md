---
name: shopify-product-listing
description: Turn an approved product candidate into a Shopify DRAFT listing (title, description, SEO, alt text, variants, price proposal). Use when a product has passed scoring and needs a product page.
---

# Shopify product listing (draft only)

## Purpose
Create accurate, sourced Shopify product pages as drafts so nothing goes live without QA and the owner.

## Methodology
Facts-only copy mapped to supplier/spec URLs; buyer-language titles; price proposals from the finance model; DRAFT status as the safety boundary.

## Approved tools
Shopify connector (load its `admin-graphql` skill and `references/products.md` first), `marketing:content-creation` for copy, `marketing:brand-review` for a final pass, Canva for images.


## Inputs (stop if any is missing)
- Product record from `products` / research JSON with a supplier source URL, landed cost and shipping time.
- Decision agent verdict `go` or owner instruction. No verdict -> do not list.

## Procedure
1. Read the product's facts only from its sources. Every claim on the page (material, size, weight,
   shipping time, compatibility) must map to a supplier/spec URL. Unknown stays out of the copy.
2. Write: title (<= 70 chars, buyer words, no brand names you don't own), 3 benefit bullets,
   short description (80-150 words), specs table, care/what's included, FAQ (3 questions),
   SEO title (<= 60) and meta description (<= 155), image alt text per image.
3. No invented reviews, ratings, "best seller", fake scarcity, fake discounts or medical/safety claims.
   No copied competitor text or images; use supplier images only where the supplier allows resale use.
4. Price: propose from `finance_model.py` (target margin after fees, shipping, ad CAC). Record it as a
   proposal; a live price is a price change and needs an `approvals` record.
5. Create the product with `status: DRAFT` only (allowed by APPROVAL_POLICIES after QA pass).
   Publishing, ACTIVE status, or adding to sales channels needs an approved `approvals` row and
   `commercial_launch_authorized = true`.
6. Log the change in `catalog_changes` with the source URLs and post the admin link for review.

## Output
Draft product admin URL + a short sourced fact sheet. Status word: implemented-untested until the
owner has reviewed the page.

## Quality checklist
- [ ] Every claim maps to a source URL
- [ ] Status is DRAFT
- [ ] SEO title <= 60, meta <= 155 chars
- [ ] Alt text on every image
- [ ] Price shown as a proposal with contribution vs the $8/15% floor

## KPIs
Drafts passing QA first time, product-page conversion after publish, Merchant Center disapprovals (0).

## Sources
- Shopify product admin docs: https://help.shopify.com/en/manual/products/add-update-products
- Google product structured data: https://developers.google.com/search/docs/appearance/structured-data/product
- FTC Health Products Compliance Guidance: https://www.ftc.gov/business-guidance/resources/health-products-compliance-guidance

## Limitations
Cannot publish or change live prices (approval-gated). Supplier facts stay unverified until a sample is inspected.
