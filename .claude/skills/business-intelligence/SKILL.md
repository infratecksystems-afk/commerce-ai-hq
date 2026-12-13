---
name: business-intelligence
description: Build Kindwater's business and attribution report from real Shopify data - sessions, conversion, orders, channels, tracking checks - marking every missing figure as unavailable. Use for daily/weekly numbers, forecasts and "is it working" questions.
---

# Business intelligence and attribution

## Purpose
Give the owner numbers they can trust: what happened, from which channel, and what we cannot see yet.

## Methodology
- **Shopify is the source of truth** for sessions, orders and sales (ShopifyQL through the Shopify
  connector), not rebuilt totals and never estimates dressed as facts.
- **Exclude noise.** Test orders (`Order.test = true`, Bogus Gateway / test mode) and `simulated=1` rows
  never count. Early session counts include our own visits: say so next to the number.
- **Status on every figure:** verified / estimate / unavailable / not_applicable, with the reason and
  what would make it available (`commerce_hq/bi.py`).
- **Attribution ladder.** 1) UTM-tagged owned links (bio links, Pinterest, emails) -> `referrer_source`
  in sessions; 2) order `sourceName` (web, shop, pos); 3) `customerJourneySummary` on orders once orders
  exist. Never attribute a sale to a channel without one of these.
- **Forecasts** only from at least 4 weeks of our own data, shown as a range with the method;
  before that, report "not enough data" rather than borrowing industry averages as our numbers.

## Approved tools
Shopify connector `graphql_query` with `shopifyqlQuery` (queries in `commerce_hq.bi.METRICS_QUERIES`),
`python -m commerce_hq bi-report --metrics <file> --md`, the Command Center snapshot, `dataviz` skill for charts.

## Procedure
1. Run each query in `METRICS_QUERIES` through the connector; check `parseErrors` first.
2. Save `{"fetched_at", "period", "results": {name: tableData}}` to `/tmp/metrics-capture.json`.
3. Run `python scripts/shift_cycle.py --capture ... --metrics /tmp/metrics-capture.json` (or `bi-report`).
4. Report verified figures with their period; list unavailable ones in one line each with the fix.
5. When a tracking item in `bi.TRACKING` is verified or breaks, update it in code with the evidence.

## Quality checklist
- [ ] Period and store time zone stated (America/New_York).
- [ ] Test orders excluded and counted in the report.
- [ ] No rate averaged across rows; ratios shown as % correctly (0.02 = 2%).
- [ ] Every channel claim traces to UTM, sourceName or journey data.

## KPIs
Sessions, conversion rate, orders, paid revenue, AOV, sessions by referrer, orders by channel; later
contribution profit per order, repeat rate, CAC/ROAS once ads are approved.

## Sources
- ShopifyQL reference: https://shopify.dev/docs/api/shopifyql
- Shopify test orders: https://help.shopify.com/en/manual/checkout-settings/test-orders
- Google Analytics campaign URL parameters (UTM): https://support.google.com/analytics/answer/10917952

## Limitations
The app token lacks `read_pixels` and `read_reports`; pixel status must be checked in Shopify admin.
Order line items and customer ids are not captured yet, so contribution profit and repeat rate are
unavailable. Shopify cannot exclude internal traffic.
Guardrail: anything that publishes, changes a live price, spends money or messages customers/suppliers needs an approved row in `approvals` (docs/APPROVAL_POLICIES.md).
