# Commerce AI HQ store launch playbook

Built from the Kindwater launch, 2026-12-13. Shareable version: https://claude.ai/artifact/H7aKuRRaGghHaaZfYJrpoE

## Feedback on December 12

In one day we went from an empty GitHub repo to a public store that takes card payments. It took 3 hours 45 minutes, from 10:25 AM to 2:09 PM ET. By 3:45 PM ET it was also listed free on Google and the Shop app. There are no sales yet. Roughly three hours went to setup back-and-forth and rework that a better order of steps would have avoided.

### What went well

- **Speed to a working store.** Repo, cloud environment, Shopify app, brand, theme, policies, payments and checkout were all done the same day.
- **Money rules held.** Research turned down six products that would lose money once ads are paid for. The price guard caught refills priced below the $8 profit floor before anyone bought one.
- **Honesty rules held.** We wrote no fake reviews and made no health claims. Six supplier photos were left out because they had an Amazon logo or health claims. Every claim in the videos names its source.
- **Many AI workers at once.** 23 threads ran research, store, marketing, supplier and video work side by side.
- **Your Chrome extension prompts worked.** A pasted task with clear "STOP and let me do it" points handled policies, Google Merchant Center and Pinterest safely.
- **Free sales channels are live.** Google approved all 4 products for free listings, plus the Shop app and a creator program at 10% per sale.

### What wasted time

| Problem | Time lost (approx.) | Fix for next store |
| --- | --- | --- |
| Cloud setup took four rounds. The secret key failed to save twice, website addresses dropped off the allowed list, and the default environment didn't stick. | 45 min | One setup checklist at the start, with every allowed website listed once and a check after each save |
| Five research passes looked for products that survive paid ads before we decided to sell without ads | 45 min | Decide ads or no ads first, then search |
| The store was built for a "shower head", then the supplier check showed the item is a filter that goes between the arm and the head. All the text was rewritten. | 20 min | Confirm the exact supplier item before writing any store text |
| We kept the store "sold out" waiting for a sample, then a hidden US market setting kept it sold out | 1 hour | Decide at the start whether we sell before the sample. Test "Add to cart" right after opening. |
| We set prices before the competitor check, which found a rival at $29.95 with 2 to 5 day delivery | Prices changed twice | Check competitor prices before setting prices and choosing the supplier |
| Three separate video sets were made: plain text, 12 seconds, then the edited set you chose | 2 extra sets | Agree on the quality bar (real product shots, edited, captions) before the first video |
| Many one-tap cards (publish, price, merge, scheduled task), often one at a time | Many interruptions | Batch your taps into one list per phase |
| 10 pull requests are still open (11 and 13 to 21), so the main code is behind the live store | Still open | Merge at the end of every phase |

### Do differently next time

1. Do setup in one sitting with one checklist.
2. Choose the sales channel (ads or free) and the profit floor before researching products.
3. Confirm the supplier, then check competitors, then set prices, then build the store.
4. Order the sample on day one, even if you start selling before it arrives.
5. Open the store and test a real "Add to cart" the same hour the design is published.
6. Merge each phase's work before starting the next.

## Where Kindwater stands tonight

The store is open, buyable and listed for free on Google, with 0 orders and $0 in sales so far (evening check, Dec 12, 6:15 PM ET).

**Live now**

- Store: Kindwater, wnejeq-hg.myshopify.com, Shopify Basic plan, public, card payments on, free US shipping, all 5 policies saved.
- Product: an inline 20-stage vitamin C shower filter. It screws on between the shower arm and the customer's own head. There are 4 options: filter, starter set, 1 refill and 2 refills.
- Prices: matched to the market until the supplier's sale ends ($29.99 / $44.99 / $14.99 / $24.99).
- Free channels: Google free listings (4 products accepted, shown as "Limited" because there is no barcode), Shop app, Shopify Collabs creators at 10% per sale, Pinterest app, 9 guide pages, a TikTok landing page at /pages/start.
- Videos: 3 edited TikTok videos ready, with captions. TikTok is installed on your phone. A first post has not been confirmed.
- Daily shift: morning run at 7:47 AM ET and evening check at 6:13 PM ET. One evening run has completed.

**Not verified yet**

- The sample has not been ordered, so the thread size, the material and what comes in the box are unconfirmed.
- The supplier's cost roughly doubles when its sale ends tomorrow, Dec 13 at 11:59 PM ET. Our margins only hold at the higher list prices after that.
- The automatic checkout reminder email is still in French.
- The Telegram alerts are built but have never been tested.

**Needs your tap before Dec 13, 11:40 PM ET**

- The task that puts prices back up ($39.99 / $69.99 / $24.99 / $38.99) is still switched OFF. I checked it just now. Press **Allow** on its card in [Analyze shower filter competitors](#cmsg_01LfRYUy8qCvoKaHaTrMohmBEcDeHb8t4G3njTpkio9Bim). Without it, refill orders lose money from Dec 14.

## The AI team

Thirteen roles did the work, each as its own thread with one clear job. A new store reuses the same roles. Only the product facts inside each role change.

| Role | What it did for Kindwater | Owner taps it needed | Reuse for a new store |
| --- | --- | --- | --- |
| Coordinator | Talked with you, started threads, passed findings between them, kept project memory | None | As is |
| Systems engineer | Repo, cloud environment, 15 agents in code, command center, approval rules, tests | Create the repo, add keys, allow websites, merge taps | As is. Add one store record per store. |
| Product researcher | Screened products against demand, supplier cost, ad cost and price; rejected 6, picked the filter | None | Process as is. Redo the search for the new niche. |
| Finance and pricing guard | Profit per order after costs, an 8% refund reserve and $1 handling; floor of $8 and 15% per order | Tap to change a live price | Rules as is. Redo the costs. |
| Supplier scout | Read AliExpress in your Chrome, confirmed the exact item, price, shipping and a backup; searched for a US warehouse | Pick which Chrome to use | Process as is. Redo the item. |
| Competitor analyst | Rival prices, delivery times, reviews and video formats; recommended the market price match | Tap on price decision | Process as is. Redo the research. |
| Store builder | Brand name, theme, product pages, FAQ, policy texts, product records | Publish the theme, rename the store | Theme sections and page layout reused. All copy redone. |
| Store opener | Switched on buying, fixed the hidden US market setting, checked checkout and payments | Payments (bank), paste policies, tap to switch on buying | Checklist as is |
| Conversion and store check | Starter set pick box, trust line, fit guide, landing page, footer help menu, SEO titles | Publish the theme | Checklist as is. Redo the copy. |
| Free traffic | Google & YouTube app and Merchant Center, Shop app, Collabs at 10%, Pinterest, guide pages, social kit | Google sign-in, Collabs terms and Activate, Pinterest sign-up | Steps as is. Redo the guides and pins. |
| Video maker | Code-rendered videos, then edited videos with real product shots, captions and sources | Post from phone, AI label in TikTok | Render scripts reused. Redo the scripts and footage. |
| Photo editor | Put supplier photos on the brand background, made a close-up, never drew the product with AI | None | Edit script reused |
| Daily shift | Morning and evening runs: check store and orders, run agents, update the overview page, log | Allow tap on each scheduled task | Playbook reused. Change the store and product names. |

One more thread made your one-page overview, [Kindwater at a glance](https://claude.ai/artifact/HXeV3uQqJru6ewse67zYVx). The daily shift keeps it up to date.

## The playbook, phase by phase

These are the phases in the order a new store should follow them. Each one says what happened for Kindwater, what the AI does, what you tap, and which Chrome steps were involved. "Your Chrome" means Claude working in your Chrome browser. "Extension" means you pasting a prompt into the Claude extension.

### Phase 0. Setup (systems engineer)

- **Kindwater:** 10:25 to 11:27 AM ET. The repo, the foundation code (PR 1), the cloud environment, the Shopify app and a live connection test (PR 6).
- **AI does:** builds or reuses the code; creates the Shopify app and installs it on the store **in your Chrome**; tests the connection with a hidden test product that it deletes afterwards.
- **You tap:**
  1. Create an empty private GitHub repo and press Add on the repo card.
  2. Create the Shopify store with your email.
  3. Add three variables in the cloud environment: `SHOPIFY_CLIENT_ID`, `SHOPIFY_CLIENT_SECRET` (copied from the app page, never pasted in chat), `SHOPIFY_SHOP`.
  4. Add every allowed website in one go (see "Owner-only steps and tool limits").
  5. Make the store's environment the project default.
  6. Sign in again to the Shopify connector if it asks.
- **Reuse:** the code, the approval rules and the setup checklist. **Redo:** a new store, app, keys and environment for each store, kept separate.

### Phase 1. Money rules and sales channel (finance)

- **Kindwater:** we only learned after five research passes that paid ads cost about $35 to $40 per sale. That kills any product under about $72. We then chose to sell without ads.
- **AI does:** writes down the profit floor ($8 and 15% per order after costs, refund reserve and handling) and the channel: ads or free traffic.
- **You tap:** a yes or no on an ad budget, with its amount. No budget means free channels only.
- **Reuse:** the floor and the margin model. **Redo:** nothing, unless you change the rules.

### Phase 2. Find the product (product researcher)

- **Kindwater:** 6 products screened and rejected, including the seat cushion set, cat window perch, cable tray, paw cup and arch cuddle pillow. Vitamin C shower filter picked for free-traffic selling (PRs 2, 5, 7, 8).
- **AI does:** checks demand, supplier price, shipping, competitor price and profit after costs. Every number needs a source link.
- **You tap:** nothing. The AI picks.
- **Redo** the search for each store. Don't repeat products already ruled out (they are in the shift log).

### Phase 3. Confirm the supplier (supplier scout)

- **Kindwater:** AliExpress item 3256809230136700, chosen after reading pages **in your Chrome** with ship-to set to Virginia (PR 13). One backup seller saved. A search for a US warehouse found nothing better (PR 20).
- **AI does:** reads the exact listing, the variant, the sale and list prices, delivery time and rating. Uses the list price, not a new-shopper or sale price, for profit math.
- **You tap:** pick which Chrome to use (one card). Order the sample (about $17 to $19 for Kindwater). The extension prompt stops on the payment page so you press Pay yourself.
- **Redo** for each product.

### Phase 4. Competitors and price (competitor analyst, pricing guard)

- **Kindwater:** done after opening (PR 17). It found a rival at $29.95 with 2 to 5 day delivery and 1,200 reviews, so we matched the market until the supplier sale ends.
- **AI does:** checks the top rivals' prices, delivery and reviews, and their video formats. Then it sets launch prices that clear the floor at the supplier's list price.
- **You tap:** one card to approve the live prices.
- **Redo** for each product, **before** building the store.

### Phase 5. Brand and store build (store builder)

- **Kindwater:** name, Horizon theme with custom sections, product pages, FAQ, guides, policy texts (PR 10, PR 14).
- **AI does:** picks the name, writes all copy from confirmed supplier facts only, builds the theme on an unpublished copy, adds Google product data.
- **You tap:** publish the theme (Shopify requires your own tap); rename the store; set the language to English (an extension prompt did this).
- **Reuse:** theme sections and page layout. **Redo:** name, copy, colors and photos.

### Phase 6. Open the store (store opener)

- **Kindwater:** opened at 2:09 PM ET (PR 16). Stock was set to keep selling at 0 (the supplier ships each order). A hidden US market setting kept it "Sold out" until fixed.
- **AI does:** switches on buying, checks free shipping, then tests "Add to cart" and checkout on the live store.
- **You tap:**
  1. Turn on Shopify Payments with your bank (a photo of the settings page confirms it).
  2. Paste the policies: refund by hand, then shipping, terms and contact with one **extension** prompt.
  3. One card to switch on buying.
- **Reuse:** the opening checklist and the policy prompt (change the store name, email and product rules).

### Phase 7. Photos (photo editor)

- **Kindwater:** 2 clean supplier photos used; 6 left out (Amazon logo, health claims). Real photos put on the brand background, plus a close-up.
- **AI does:** picks clean supplier photos, edits them, writes alt text. Never draws the product with AI. Lifestyle images without the product can be AI-made, for example from a ChatGPT prompt you run.
- **You tap:** nothing, or drop the ChatGPT images in chat.
- **Reuse:** the edit script. **Redo:** the photos.

### Phase 8. Free sales channels (free traffic)

- **Kindwater:** about 2:20 to 3:45 PM ET (PR 18).
- **AI does, in your Chrome:** installs Google & YouTube and Shopify Collabs and fills in their setup forms; checks Merchant Center. Writes guide pages and a Pinterest, TikTok and Instagram kit.
- **You tap:**
  1. Connect your Google account (sign-in only you can do).
  2. Paste the Merchant Center **extension** prompt: free listings on, no ads, shipping and returns filled in.
  3. Collabs: tick the terms box, press Finish setup, then press Activate (it agrees to commission payments).
  4. Paste the Pinterest **extension** prompt.
- **Skip:** the Microsoft Channel app. It refuses stores with market-based shipping.

### Phase 9. Videos and social (video maker)

- **Kindwater:** first a plain set, then an edited set you liked better: real product shots, zooms, captions, water sound, end card (PR 19).
- **AI does:** studies competitor videos (the install swap was the strongest format), writes scripts with sourced claims, renders the edited set, writes captions and the bio link.
- **You tap:** create the TikTok account on your phone, set the profile, switch it to Business, post each video, and turn on the AI label for videos with AI footage.
- **Reuse:** the render scripts and the claim rules. **Redo:** the scripts and footage.

### Phase 10. Daily shift (daily shift)

- **Kindwater:** morning 7:47 AM and evening 6:13 PM ET, set up in PR 9.
- **AI does:** each run checks the store, orders and prices, runs the agents, updates the overview page and writes the log.
- **You tap:** Allow on each scheduled task card. Any change to a task's text needs a new Allow.
- **Reuse:** the playbook file. Change the store and product names.

### Phase 11. Store check and conversion (conversion and store check)

- **Kindwater:** two passes, at 6:28 PM and 7:28 PM ET (PR 21): Starter set pick box, trust line, landing page /pages/start, footer help menu, SEO titles, real hero photo.
- **AI does:** looks at the store on a phone as a shopper and fixes what blocks a sale.
- **You tap:** publish the theme.
- Repeat this weekly.

## Lessons from live operation

Folded in from docs/ops/LEARNING_LOG.md by the Sunday executive meeting. Only lessons marked proven, or measured
on real store data, go here. Newest on top.

- (2026-12-20, measured on Kindwater) Set week-one traffic goals only on channels that need no outside step. Kindwater's
  goal of 30 outside visits counted on TikTok, Pinterest and creators, all blocked on owner steps; the result was 1.
- (2026-12-18, measured on Kindwater) Search Console property, sitemap and an indexing request on day one brought the
  first Google search visit 4 days later, with no spend.
- (2026-12-17, measured on Kindwater) Report human sessions, not raw sessions: in one week 48 of 62 recorded visits
  were bots (ShopifyQL `human_or_bot_session`).
- (2026-12-13, proven) Live store writes by agents (prices, new variants, inventory policy) need an owner card tap even
  with approved policies. Batch them into one card while the owner is awake; never plan a night write without a tap.
- (2026-12-13, measured on Kindwater) After opening, read Shopify `referrer_source` before any page or price work. Kindwater's
  first 44 sessions were all "direct", mostly our own checks: the problem was reach, not conversion.
- (2026-12-13, measured on Kindwater) Set up Google Search Console and submit the sitemap on launch day. Two days after
  opening, with free listings live, Google still had not discovered the product page.
- (2026-12-13) Approve standing operating policies (price band, discount limit, outreach limit, $0 spend) on day one so
  the owner isn't asked about routine work.

## Owner-only steps and tool limits

Some steps only you can do, even with full access. The tools block the AI from them, or they need your phone, bank or identity. Plan them as one short list per phase.

| Step | Why only you | When |
| --- | --- | --- |
| Create the GitHub repo and add it to the project | Your account | Setup |
| Create the Shopify store and pick a plan | Your account and money | Setup |
| Type the secret key into the cloud environment | The AI may not handle secret keys | Setup |
| Allowed websites and the default environment | Only you can edit project settings | Setup |
| Turn on Shopify Payments | Bank details | Opening |
| Publish a theme, change a live price, merge a pull request | Shopify and auto mode require your own tap on a card | Each time |
| Allow a scheduled task | Tasks save switched off until you tap Allow | Each new or changed task |
| Sign in to Google, Pinterest and other platforms | Identity checks | Free channels |
| Accept terms that agree to payments (Collabs Activate) | Auto mode blocks it | Free channels |
| Create TikTok and Instagram, post videos | Needs your phone | Social |
| Order the sample and every customer order on AliExpress | Your account and card | Each order |
| Pick which Chrome the AI uses | A device choice | First Chrome step |

### Allowed websites for the cloud environment

Add these in one go at setup: the store's `myshopify.com` address, `www.aliexpress.us`, `aliexpress.com`, `frontend.cjdropshipping.com`, `wikimedia.org`, `cdn.shopify.com` and `media.canva.com`. A bare `aliexpress.us` was added first, but the list that works uses the `www.` form, so add the exact host names.

### Tool limits we hit

- The cloud machine could not reach the store's own web address, so store reads went through the Shopify connector instead.
- Many sites block the cloud (Amazon, CDC, EPA, USDA, Wikimedia Commons). Competitor research there came from search results, which is weaker evidence.
- CJ Dropshipping shows a robot check. Spocket and Zendrop need a login.
- Canva's AI video and image credits ran out after one clip (they reset Jan 1).
- A brand-new store can't send Shopify marketing emails until it has orders.
- The app's Shopify key can't read payment or policy settings. A photo from you confirmed payments.
- Your two Chrome profiles swapped names (Browser 1 and Browser 2) during the day. Check by the device, not the name.
- The Claude extension in Chrome is a separate chat. It can't see the project, so it only does what you paste into it.

### Rules that never change

- No fake reviews and no health claims. Every claim has a source.
- No AI picture of the product itself. No competitor logos or photos.
- Never paste keys in chat.
- Each store keeps its own repo, data and keys, separate from InfraTeck AI HQ.
- Any spend is named with its amount before you tap.

## The fastest order for the next store

Following this order should take the next store from empty to open in one working session, with about 15 taps from you, grouped into four sittings.

1. **Sitting 1, setup (you, about 20 minutes):** repo, Shopify store, app keys, allowed websites, default environment, connector sign-in. The AI creates and installs the Shopify app in your Chrome while you watch.
2. **AI, in parallel:** money rules and channel, then product research, then supplier confirmation in your Chrome, then competitor prices. Nothing is built until the product, the exact supplier item and the price are fixed.
3. **Sitting 2, money (you, about 10 minutes):** approve the product and prices on one card; order the sample with the extension prompt; set up payments with your bank.
4. **AI:** brand, theme, copy, photos, policies, landing page. Copy uses only facts from the supplier listing.
5. **Sitting 3, opening (you, about 10 minutes):** publish the theme, paste the policy prompt into the extension, tap to switch on buying, Allow the daily shift tasks. The AI then tests "Add to cart" and checkout on the live store.
6. **AI, in parallel:** free channels in your Chrome, guide pages, videos, store check. All finished work is merged into the main code.
7. **Sitting 4, logins (you, about 15 minutes):** Google sign-in, Collabs terms and Activate, Pinterest prompt, TikTok account and first post from your phone.
8. **Every day after:** the shift runs morning and evening. You only answer money cards and post videos.

The minutes above are targets for the next store, not measured times.

## Starter brief for a new store

To start the next store, create a new project, then paste the brief below as your first message. Fill in the parts in square brackets, or leave the product blank and let the AI choose.

```markdown
Commerce AI HQ, store #[2]. Build and run a new Shopify store the same way we built Kindwater on Dec 12, 2026.

FIRST: read docs/STORE_LAUNCH_PLAYBOOK.md in the repo infratecksystems-afk/commerce-ai-hq.
Follow its phases in the "fastest order".

Product: [leave blank to let the AI choose, or name a niche].
Sales channel: [free traffic only | ad test budget of $___].
Profit floor: $8 and 15% per order after supplier cost, shipping, 8% refund reserve and $1 handling.
Country: United States. Language: English.

Team: one thread per role from the playbook. Roles: coordinator, systems engineer,
product researcher, finance and pricing guard, supplier scout, competitor analyst,
store builder, store opener, conversion and store check, free traffic, video maker,
photo editor, daily shift. Adapt each role to the new product.

How I work:
- I'm not technical. Give me one small step at a time, with links. Photos of my screen help.
- Make every routine choice yourself (name, design, copy, product, tools).
- Ask me only for money, bank, identity, phone and the taps the tools require.
  Group those taps into one list per phase.
- For Chrome work, either use my Chrome, or give me a prompt to paste into the Claude extension
  that stops before sign-in, terms and payment.
- Order the sample on day one. Decide with me on day one whether we sell before it arrives.
- Merge each phase's work before starting the next.

Rules: no fake reviews, no health claims, sources for every claim and number, no AI picture of
the product, no competitor branding, keys never in chat, keep this store separate from
InfraTeck AI HQ and from other stores' data and keys.
```

### Where the full record of Kindwater lives

- Repo [infratecksystems-afk/commerce-ai-hq](https://github.com/infratecksystems-afk/commerce-ai-hq): pull requests 1 to 21, `docs/`, `research/`, and this playbook as `docs/STORE_LAUNCH_PLAYBOOK.md`.
- Project files `commerce-ai-hq/`: daily shift playbook and log (`shift/`), extension prompts (`store-policies/EXTENSION_PROMPT.md`, `marketing/CLAUDE_EXTENSION_STEPS.md`), marketing kits and videos (`marketing/`), supplier research (`research/`), edited photos (`photos/edited/`), and a copy of this playbook in `playbook/`.
- Owner overview page: [Kindwater at a glance](https://claude.ai/artifact/HXeV3uQqJru6ewse67zYVx).
