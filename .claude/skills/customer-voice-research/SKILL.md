---
name: customer-voice-research
description: Research what shower-filter buyers want, fear and ask - from public reviews, Q&A, forums, search queries and social content - into a sourced customer-language database, plus competitor and social intelligence. Use before writing copy, FAQs, videos or offers.
---

# Customer voice, market and competitor research

## Purpose
Replace guesses about customers with sourced patterns we can quote in our own words: wants,
frustrations, install problems, return reasons, price expectations, trust barriers.

## Methodology
- **Permitted sources only:** public product reviews and Q&A pages, public forums (e.g. Reddit),
  search autocomplete/People-also-ask, public social posts. Respect robots.txt and site terms; no
  logins, no scraping behind walls, no personal data kept.
- **Code, don't copy.** Record each observation as: theme, short paraphrase, source URL, date, rating
  context. Never republish customer text as ours, never invent quotes or personas.
- **Count before concluding.** A theme becomes "evidence" at 3+ independent sources; fewer is a
  hypothesis and labelled so.
- **Jobs and objections.** Group by: reason to buy, desired outcome, install/fit, filter life & refill
  cost, smell/pressure changes, trust in claims, delivery, returns.
- **Competitor intelligence** = price, offer structure, delivery promise, guarantee, review volume
  and top complaints per competitor, dated.

## Approved tools
WebSearch/WebFetch on public pages, Claude in Chrome (owner's browser, read-only) where a site blocks
the cloud, `sales:customer-voice` patterns, `marketing:competitive-brief`. Store results in
`research/customer-voice/*.md` (themes table) and the DB `evidence` table where it fits.

## Procedure
1. Define the question (e.g. "why do people return shower filters?").
2. Collect 20-50 observations across at least 3 source types; log URL + date for each.
3. Code into themes; count sources per theme; mark evidence vs hypothesis.
4. Write implications: copy lines, FAQ answers, video hooks, offer changes, each linked to themes.
5. Hand implications to the owning thread (store CRO, content, offers) instead of editing their work.

## Quality checklist
- [ ] Every theme lists its source URLs and count.
- [ ] No verbatim review text used as marketing copy; no fake personas.
- [ ] Health/efficacy statements reported as "customers say", never as facts.

## KPIs
Themes with 3+ sources; share of product-page FAQ answers backed by a theme; change in conversion
after copy built from themes (via business-intelligence).

## Sources
- Nielsen Norman Group, affinity diagramming: https://www.nngroup.com/articles/affinity-diagram/
- FTC Consumer Reviews and Testimonials Rule (16 CFR 465, effective Oct 21 2024): https://www.ecfr.gov/current/title-16/chapter-I/subchapter-D/part-465
- Internal: marketing/COMPETITOR_ANALYSIS.md, marketing/COMPETITOR_VIDEOS.md.

## Limitations
Amazon and some retailers block automated reading; public reviews skew to extremes; this is
qualitative evidence, not market size. Demand volume needs keyword tools we do not pay for.
Guardrail: anything that publishes, changes a live price, spends money or messages customers/suppliers needs an approved row in `approvals` (docs/APPROVAL_POLICIES.md).
