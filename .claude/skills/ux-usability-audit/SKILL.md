---
name: ux-usability-audit
description: Audit the live Kindwater store's purchase journey on phone, tablet and desktop - product page clarity, speed (Core Web Vitals), accessibility (WCAG 2.2 AA), cart and checkout friction - with before/after screenshots. Use before and after any storefront change.
---

# UX, usability and conversion audit

## Purpose
Find and fix what stops a visitor from understanding, trusting and buying, using research-backed
checks and measurements rather than taste.

## Methodology
- **Product page must answer in the first screen or one scroll:** what it is, what it does (verified
  facts only), why buy, does it fit my shower, how to install, what is in the box, price, when it
  arrives, how returns work (Baymard product-page research themes).
- **Measure speed** with PageSpeed Insights / Lighthouse (mobile first). Targets (75th percentile,
  web.dev): LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1. Lab scores are diagnostics; field data wins.
- **Accessibility** to WCAG 2.2 AA where feasible: contrast 4.5:1 text, alt text, focus visible,
  target size (2.5.8), labels, no keyboard traps.
- **Change discipline:** material changes go to an unpublished theme copy, are screenshotted before
  and after, and published only with the owner's tap; no repeated live tweaks without a reason, no
  popups/animations/apps that slow the page.
- **Heuristic + task testing:** walk the tasks "find the filter, check fit, add starter set, reach
  checkout" on each device size and log friction points with severity.

## Approved tools
Playwright + pre-installed Chromium (screenshots at 390x844, 820x1180, 1440x900), Lighthouse CLI
(`npx lighthouse --chrome-flags="--headless --no-sandbox"` with `CHROME_PATH=/opt/pw-browsers/chromium`)
when the store host is reachable, PageSpeed Insights web UI via the owner's browser otherwise,
Shopify connector theme tools (`theme_screenshot`, `editing-themes` skill), `cro` and `frontend-design` skills.

## Procedure
1. Capture "before" screenshots for home, product, cart on the three sizes.
2. Run the task walk-through; list issues with severity (blocker / major / minor) and evidence.
3. Measure CWV/Lighthouse; note LCP element and biggest blocking resources.
4. Run accessibility checks (Lighthouse a11y + manual contrast/focus/target size).
5. Propose fixes ranked by impact/effort; implement on an unpublished theme; capture "after".
6. Ask the owner to publish (one card); re-measure after publish.

## Quality checklist
- [ ] All nine product-page questions answered with verified facts.
- [ ] Before/after screenshots saved under store-preview/<date>/.
- [ ] No new app, popup or animation without a measured reason.
- [ ] Mobile LCP and CLS checked after the change.

## KPIs
Conversion rate, add-to-cart rate, checkout reach rate (ShopifyQL), mobile LCP/INP/CLS,
Lighthouse accessibility score, number of open blocker issues.

## Sources
- Baymard Institute product page research: https://baymard.com/research/product-page ; checkout: https://baymard.com/research/checkout-usability
- Core Web Vitals thresholds: https://web.dev/articles/defining-core-web-vitals-thresholds
- WCAG 2.2: https://www.w3.org/TR/WCAG22/
- Shopify theme performance best practices: https://shopify.dev/docs/storefronts/themes/best-practices/performance
- PageSpeed Insights: https://pagespeed.web.dev/

## Limitations
This cloud session cannot reach wnejeq-hg.myshopify.com directly (network policy); use the Shopify
connector screenshots or the owner's browser. Most Baymard guidelines are paywalled; we use the
public summaries. Small traffic means A/B tests will not reach significance; use before/after with care.
Guardrail: anything that publishes, changes a live price, spends money or messages customers/suppliers needs an approved row in `approvals` (docs/APPROVAL_POLICIES.md).
