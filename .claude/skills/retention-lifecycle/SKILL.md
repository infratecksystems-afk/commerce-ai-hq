---
name: retention-lifecycle
description: Plan Kindwater's customer lifecycle - order confirmation to refill reminders, win-back, consent and CRM fields - to raise repeat purchases and lifetime value honestly. Use when designing emails/SMS, refill timing, customer records or LTV estimates.
---

# Retention, lifecycle email and CRM

## Purpose
Turn first buyers into refill buyers with useful, consented messages at the right time.

## Methodology
- **Lifecycle map:** order confirmation -> shipping updates (realistic AliExpress times) -> delivery +
  install help -> first-use check-in -> refill reminder at the supplier-stated cartridge life ->
  refill re-order -> win-back. Each message has one job and one action.
- **Consent and law:** marketing email only to customers who opted in (Shopify marketing consent);
  every marketing email has sender identity, physical address and a working unsubscribe (CAN-SPAM).
  Transactional messages stay transactional.
- **Deliverability:** authenticated sending domain (SPF, DKIM, DMARC), low complaint rate, plain
  clear subject lines (Google sender guidelines).
- **CRM minimalism:** keep in Shopify (customer, orders, tags like `refill-due-YYYY-MM`), not in our DB.
- **LTV honestly:** LTV = avg contribution per order x expected orders per customer; until we have
  repeat data, show it as a scenario table, not a number.

## Approved tools
Shopify Email / Shopify Flow (free on our plan, check before use), `emails` and `copywriting` skills
(vendored), marketing/EMAILS.md drafts, Shopify connector (customer counts, consent stats: needs
`read_customers`).

## Procedure
1. Draft the lifecycle map with timing from real shipping and supplier cartridge-life data.
2. Write each message (subject, preview, body, CTA) under the claims policy.
3. Owner approves the flow before any automation is switched on (customer messaging is approval-gated).
4. After launch, read opens/clicks/orders per message (Shopify marketing reports) monthly.

## Quality checklist
- [ ] Only opted-in customers get marketing messages; unsubscribe works.
- [ ] Delivery times in messages match the shipping policy.
- [ ] Refill timing comes from the supplier spec, labelled as guidance.
- [ ] No fake urgency, no fake "Re:" subjects.

## KPIs
Repeat purchase rate (90/180 days), refill attach rate, email opt-in rate at checkout, unsubscribe and
complaint rates, revenue per recipient.

## Sources
- FTC CAN-SPAM Act compliance guide: https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business
- Google email sender guidelines: https://support.google.com/a/answer/81126
- Shopify Email: https://help.shopify.com/en/manual/promoting-marketing/create-marketing/shopify-email

## Limitations
No customers yet, so nothing can be measured; SMS needs separate consent rules (TCPA) and is not in
scope. Turning on automated customer messages needs the owner's approval.
