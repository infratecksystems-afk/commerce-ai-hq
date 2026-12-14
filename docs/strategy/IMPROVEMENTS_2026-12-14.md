# What would most improve Kindwater's first sale (2026-12-14, ~11:20 PM ET Dec 13)

Data read tonight (Shopify Admin API + ShopifyQL, 04:16 UTC Dec 14): 0 orders all time. Sessions Dec 12: 36, Dec 13: 23.
Every session is "direct" or unknown; 0 from Google, TikTok or Pinterest. Dec 13: 17 US desktop, 3 US mobile, 2 abroad.
Cart adds Dec 13: 0. Live prices $39.99 / $69.99 / $74.99 (2 filters) / $24.99 / $38.99.
Reading: real outside shoppers are still about zero. Price and page can't be judged yet.

## Ranked (profit per sale in mind)

1. **Turn TikTok views into clicks.** ~162 views produced no visible store visits. A new TikTok account's bio link is not
   clickable unless it is a Business account (some sources say business registration is needed under 1,000 followers:
   shopify.com/blog/how-to-add-link-to-tiktok-bio, buffer.com/library/how-to-put-a-link-in-tiktok-bio). Until then the
   only clickable path is Promote with the "website visits" goal (approved $30 test). Owner's phone.
2. **Supplier price check (Mon 9 AM ET).** Decides whether each filter sale earns about $9 (list cost) or about $22
   (sale cost) at $39.99. Already scheduled.
3. **Answer buyer worries on the product page.** DONE tonight ($0, operating policy s4): "Common questions" block for
   leaks, pressure, cloudy first water, chloramine/hard water (no claim), cartridge change. Read back 04:18 UTC.
4. **Google traffic.** Search Console and free listings already set up (thread "Run Kindwater daily operations").
   Nothing more to add tonight; wait for indexing.
5. **Real photos and footage (sample).** Biggest trust gap; needs about $17-19.

## Free tools looked at

| Tool | Verdict | Why |
|---|---|---|
| PageSpeed Insights API (Google, free) | not usable tonight | keyless shared quota exhausted (HTTP 429); a free API key needs a Google Cloud login (owner) |
| Lighthouse CLI (GoogleChrome/lighthouse, Apache-2.0) | adopt later | can't reach the store: wnejeq-hg.myshopify.com is not in this environment's allowlist |
| Shopify Theme Check (in Shopify CLI, official) | suggest to store thread | free Liquid/accessibility lint on theme files, no owner credentials |
| Shopify Inbox (free Shopify app) | worth it, owner tap | lets shoppers ask "will it fit?" in chat; app install needs the owner |
| Bing Webmaster Tools import from Search Console | worth it, owner browser | free second search engine, one-click import |
| TikTok auto-posters / unofficial TikTok APIs (GitHub) | reject | need the owner's login, break TikTok terms, risk the account |
| AliExpress review importers | reject | supplier reviews shown as Kindwater reviews would mislead buyers |
| Traffic bots, follower/view sellers, backlink blasters | reject | fake traffic, against operating policy s5 |
| Amazon review scrapers | reject | blocked here and against Amazon terms |

## AI features on store sites: what has evidence, and what matters for us now

Bottom line: these tools improve the share of visitors who buy. We have about zero outside visitors, so none of
them can make money yet. Traffic first; then the cheap ones below.

| Feature | Evidence (source; who says it) | Free and safe for us? | Matters now? |
|---|---|---|---|
| AI chat / shopping assistant | Shoppers who use AI chat convert 12.3% vs 3.1% (envive.ai roundup citing Rep AI; **vendor claims, correlation**: shoppers who chat are already keener). No independent controlled study found. | **Shopify Inbox** is free, with AI suggested replies built from store info, English only, on by default (help.shopify.com/manual/inbox/chat-settings-and-appearance/shopify-magic; Shopify Magic "free regardless of plan", help.shopify.com/manual/ai-powered-tools/shopify-magic). Needs the owner to install the app. Paid bots (Rep AI, Envive, Tidio AI): money. | Small: useful for "will it fit?" questions once visitors come. Owner tap. |
| Abandoned-checkout email | Klaviyo 2026 benchmark (110,000+ of its customers): $6.77 revenue per recipient, top 10% $13.70 (klaviyo.com/blog/abandoned-cart-benchmarks; **vendor's own customer data**). | Shopify's built-in abandoned-checkout email is free and already Active (memory: its text was French; English rewrite handed to the owner's Chrome extension). | Yes, cheapest win once carts exist. Verify the English text (store/lifecycle thread). |
| AI-driven shoppers (ChatGPT, Perplexity etc.) | Adobe: AI-referred traffic converted ~42% more than other traffic, March 2026 (via agencypartner.com summary; **secondary**). | Already done: store knowledge base published for agentic channels; Shopify Catalog says ineligible until order history. | Later; needs orders first. |
| Product recommendations | Mostly vendor claims; no independent number found in this pass. | Shopify Search & Discovery (free) | No: we sell 2 products. |
| AI site search | Vendor claims only. | Theme search is enough | No: 2 products. |
| Open-source bots from GitHub (Chatwoot, Typebot, Rasa and similar) | n/a | Free code, but need hosting, upkeep and connecting to the store's data/credentials | **Reject for now**: cost and risk with nothing to gain at zero traffic. |
