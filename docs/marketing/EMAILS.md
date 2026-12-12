# Kindwater emails (drafts)

Status: **planned** (drafts only). Nothing is switched on and nothing has been sent. Turning an automation on sends
email to customers, so it needs an approved `approvals` row and the owner's launch authorisation
(docs/APPROVAL_POLICIES.md). Written 2026-12-12 for the confirmed product: inline 20-stage shower filter + refills
(research/2026-12-12-supplier-confirmation.md, PR 13).

## Where these run (free)
Shopify's own email tool (Shopify Email, now shown as **Shopify Messaging**) includes 10,000 emails a month free,
automations included; extra emails are $1 per 1,000
([Shopify help: pricing](https://help.shopify.com/en/manual/promoting-marketing/create-marketing/shopify-email/shopify-email-cost)).
At our volume that is $0. No other email app is needed.

The Shopify connector cannot create email automations, so these are set up in Shopify admin
(Marketing > Automations). The exact menu wording may differ slightly; the settings below are what matters.

Store-wide rules for every email: no discounts (a discount is a price change: owner decision), no health, skin or hair
claims, no invented reviews or urgency, plain text plus the logo, an unsubscribe link (Shopify adds it).

---

## 1. Welcome (new email subscriber)
- **Trigger:** customer subscribes to email marketing (footer form "Guides and refill reminders", or checkout box).
- **Send:** right away. One email only.
- **Subject (pick one):** `Welcome to Kindwater` / `Thanks for signing up` 
- **Preview text:** `What we send, and what we never will.`
- **Body:**

> Hi,
>
> Thanks for signing up. Here's what to expect from us: a new plain-English guide now and then, and, if you buy a
> filter, one reminder when your cartridge is due. That's it.
>
> Kindwater is a 20-stage shower filter with a vitamin C layer. It screws on between your shower arm and the shower
> head you already have, so you keep the spray you like.
>
> Three guides people start with:
> - How to install a shower filter without replacing your shower head: {{store}}/blogs/guides/how-to-install-a-shower-filter
> - Chlorine or chloramine? How to find out what's in your tap water: {{store}}/blogs/guides/chlorine-or-chloramine-in-tap-water
> - Shower filter or water softener: which do you need? {{store}}/blogs/guides/shower-filter-vs-water-softener
>
> Not sure it fits your shower? Reply with a photo of your shower arm and head and we'll tell you.
>
> Kindwater
- **Button:** `See the shower filter` → /products/shower-filter

## 2a. Order follow-up: "what to expect" (after first order)
- **Trigger:** order placed (first purchase or any purchase).
- **Send:** 1 day after the order.
- **Subject:** `Your Kindwater order: what happens next`
- **Preview:** `Delivery time, tracking, and a 2-minute fit check.`
- **Body:**

> Hi {{first_name}},
>
> Thanks for your order. Here's what happens next:
>
> 1. **Tracking:** we email you a tracking number once your parcel ships. It can take a few days to show movement.
> 2. **Delivery:** most orders arrive 10 to 20 days after you order. We'd rather tell you now than surprise you.
> 3. **Fit check while you wait:** look at where your shower head meets the pipe from the wall. If it unscrews from
>    that pipe, the filter fits there and your head screws onto the filter. Not sure? Reply with a photo.
>
> Here's the install guide so you're ready on the day: {{store}}/blogs/guides/how-to-install-a-shower-filter
>
> Kindwater
- Shopify also sends its own order confirmation and shipping emails; this one adds the delivery expectation and fit help.

## 2b. Order follow-up: "fitted it?" (after delivery)
- **Trigger:** order placed. **Send:** 18 days after the order (most orders have arrived by then).
  If Shopify offers a "fulfilled/delivered" trigger, use "3 days after delivery" instead.
- **Condition:** order contains **Kindwater Shower Filter** (either variant).
- **Subject:** `Fitted your filter yet?`
- **Preview:** `Two tips, and a direct line if anything's off.`
- **Body:**

> Hi {{first_name}},
>
> Your filter should have arrived. Two tips for fitting it:
> - Wrap the shower arm's thread 3 or 4 times **clockwise** with the plumber's tape from the box before you screw
>   the filter on.
> - Run the water for a minute or two after fitting. A little dark water from a new cartridge at first is normal.
>
> Full guide: {{store}}/blogs/guides/how-to-install-a-shower-filter
>
> Anything not right (a drip, a part missing, it doesn't fit)? Just reply. A real person answers within 2
> business days, and damaged or faulty items are replaced or refunded at no cost to you.
>
> Kindwater
- Do **not** ask for reviews with any incentive. Product reviews come later, from real buyers, through a review app
  the owner approves.

## 3. Refill reminder
- **Trigger:** order placed. **Condition:** order contains Kindwater Shower Filter or Kindwater Refill Cartridge.
- **Send:** **120 days** after the order (4 months: the short end of the maker's 4-6 month rating).
  **Stop** the automation for this customer if they buy a refill in the meantime (Shopify's "exit if customer places
  another order" setting, or a condition on the next step).
- **Subject (pick one):** `Time to check your shower filter cartridge` / `Your cartridge is about 4 months old`
- **Preview:** `The maker rates it for 4 to 6 months.`
- **Body:**

> Hi {{first_name}},
>
> It's been about 4 months since your order. The maker rates each Kindwater cartridge for about 4 to 6 months,
> so now is a good time to check yours: change it sooner if the flow has dropped, several people shower every day,
> or you notice the chlorine smell you had before.
>
> Swapping takes about a minute: unscrew the housing, drop in the new cartridge, close it, and run the water for a
> minute. {{store}}/blogs/guides/how-often-to-change-shower-filter-cartridge
>
> If you bought the Starter set, you already have spares. If not, refills ship free in the US (most arrive 10 to 20
> days after you order, so order a little early).
>
> Kindwater
- **Button:** `Get a refill` → /products/refill-cartridge
- **Optional second reminder:** 160 days after the order, same condition and exit rule, subject
  `Last nudge about your filter cartridge`, a two-line version of the same email. Then stop.

## Owner switch-on checklist (after launch authorisation)
1. Shopify admin > Marketing > Automations: create the four automations above from the "welcome", "thank customer
   after purchase" or custom templates; paste the subject and body; replace `{{store}}` with the store address.
2. Leave each one **off** until the store is open and the first test order (your own) has gone through.
3. Send each one to yourself as a test first.
