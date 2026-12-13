# Kindwater customer lifecycle messages (English)

Status: **planned** (copy ready, nothing switched on, nothing sent). Owner step needed for each switch-on:
the Shopify connector cannot create or edit email automations or notification templates.
Builds on `marketing/EMAILS.md` in project files (welcome, order follow-ups, refill reminder). Written 2026-12-13.

Store language check (2026-12-13 01:10 UTC, Admin API `shopLocales`): primary locale is now **en**, the only one.
Shopify's built-in notifications (order confirmation, shipping confirmation, delivery) use the store language, so
they should now go out in English unless a template was customised in French. Not verifiable through the API:
owner checks Settings > Notifications > "Order confirmation" > Preview once.

The French message is the **abandoned checkout** automation in Shopify Messaging (subject "Finaliser votre
commande"): its text was saved while the store was French and does not switch language by itself.

Rules for every message: English only; no discounts (price change = owner decision); no health, skin or hair claims;
vitamin C claim covers chlorine only; no invented reviews, urgency or countdowns; marketing emails only to people who
gave email-marketing consent (Shopify enforces this for marketing automations; abandoned checkout and order
emails are transactional/consented at checkout).

| # | Message | Trigger and timing | Status |
|---|---|---|---|
| 1 | Welcome | subscribes to email marketing; right away | copy in EMAILS.md |
| 2 | Abandoned checkout | checkout started, not completed; 1 email after 10 hours (Shopify default) | **copy below; replaces the French one** |
| 3 | Order confirmation | Shopify notification, instant | Shopify default (English now) |
| 4 | What happens next | 1 day after order | copy in EMAILS.md (2a) |
| 5 | Shipping confirmation | Shopify notification when fulfilled with tracking | Shopify default |
| 6 | Fitted it? (install help + satisfaction check) | 18 days after order, or 3 days after delivery | copy in EMAILS.md (2b) |
| 7 | Genuine review request | 30 days after delivery, only after a review app is approved; no incentive; every buyer asked, no filtering | on hold: no review app installed |
| 8 | Refill reminder | see timing note | copy in EMAILS.md (3), timing corrected |

## 2. Abandoned checkout (English, replaces "Finaliser votre commande")

- **Subject:** `Your Kindwater order isn't finished yet`
- **Preview text:** `Your cart is saved. Free US shipping and 30-day returns.`
- **Heading:** `Still thinking it over?`
- **Body:**

> Hi {{ customer.first_name | default: "there" }},
>
> You started an order with Kindwater but didn't finish it. Your cart is saved, so you can pick up where you left off.
>
> Free US shipping, and 30-day returns if it isn't right for you.
>
> Not sure it will fit your shower? Reply with a photo of your shower arm and shower head, and a real person will
> tell you before you buy.

- **Button:** `Finish my order` (keeps Shopify's checkout link)
- No discount code, no "only X left", no deadline.

## Refill reminder timing (corrected)

Source: the maker's listing rates each cartridge for about **4 to 6 months** (AliExpress 3256809230136700,
recorded in research/2026-12-12-supplier-confirmation.md). Unverified on our sample; adjust once real customers
report how long theirs lasted.

The reminder should count from **delivery**, not from the order: most orders arrive 10 to 20 days after ordering.
- If the automation can start from fulfilment/delivery: send **120 days after delivery** (4 months, short end of the
  maker's range).
- If it can only start from the order: send **135 days after the order** (120 days + ~15 days typical transit).
- Exit if the customer buys a refill in between. One optional follow-up 40 days later, then stop. No automatic
  repeat purchases, no subscription.

## Owner steps (laptop, about 5 minutes; or paste into the Claude extension)
1. Shopify admin > Marketing > Automations > open the abandoned checkout automation > edit the email.
2. Replace subject, preview, heading and body with section 2 above. Keep the cart button; label it `Finish my order`.
3. Send a test to yourself, check it reads in English, save.
Note: in December 2026 the Shopify Messaging app showed "store currently ineligible"; if it still does, the
automation may not send at all until Shopify lifts that (re-check after the first orders).

## Day-0 install email (replaces 2a "what happens next"; brief from docs/strategy/CUSTOMER_LANGUAGE.md)

- **Trigger:** order placed. **Send:** right away (or 1 day after). **Subject:** `Your Kindwater order: fitting tips and what's next`
- **Body:**

> Hi {{first_name}},
>
> Thanks for your order. Most orders arrive 10 to 20 days after you order; we'll email tracking when it ships.
>
> Three things that make fitting easy:
> 1. **No drips:** check the rubber washer sits flat in each end, wrap the arm's thread 3 or 4 times clockwise with
>    the plumber's tape from the box, then tighten by hand plus a quarter turn. Still a drip? Reply and we'll help.
> 2. **Flush it:** run the shower for a minute or two after fitting. A little coloured water at first is loose
>    carbon from the new cartridge and clears quickly.
> 3. **Note the date:** the maker rates each cartridge for about 4 to 6 months. We'll send one reminder about
>    4 months after it arrives. That's the only reminder.
>
> Install guide: {{store}}/blogs/guides/how-to-install-a-shower-filter
>
> Kindwater

Never mention softening hard water: vitamin C does not soften water (CUSTOMER_LANGUAGE.md section 1).
