# What open-source store projects can teach Kindwater (2026-12-14)

Asked by the owner (voice call, Dec 13 evening ET): study public e-commerce projects on GitHub, reuse what is proven and safe,
and keep looking for new AI tools and connectors. Builds on PR 29 (`docs/strategy/IMPROVEMENTS_2026-12-14.md`), which already
rejected Chatwoot, Typebot, TikTok auto-posters, review importers and traffic sellers; those are not repeated here.

Stars, licences and last-update dates: GitHub search API, read 2026-12-14 ~04:30 UTC. **Stars show popularity, not that a
project makes anyone money.** None of these projects publishes sales results; where evidence exists it is named below.

## Bottom line

Our store has about zero outside visitors, so no tool here can earn money on its own yet. The useful lessons are small and
cheap: keep the product data clean so Google and AI shopping assistants can read it, and don't call experiment winners on
tiny numbers. Both are now in the repo. Everything big (other store platforms, self-hosted analytics, chat bots) costs
hosting or logins and gives us nothing at our size.

## Adopted in the repo (free, no owner credentials, licence respected)

| Idea | From (licence) | What we built (our own code) | Status |
|---|---|---|---|
| Score whether shoppers, Google and AI assistants can read each product, list each gap with its fix | [40RTY-ai/shopify-admin-skills](https://github.com/40RTY-ai/shopify-admin-skills) "agentic readiness audit" (MIT, 209 stars, updated Dec 13) | `commerce_hq/catalog_readiness.py`; real snapshot `research/catalog/snapshot-2026-12-14.json` | verified on tonight's live read: **96/100**. Only gaps: the internal `verify-before-launch` tag (kept on purpose until the sample, MAIN_PLAN step 4). Categories, alt text, SEO fields, SKUs and all 5 policies are already in place |
| Bayesian "chance B beats A" with a minimum sample before any verdict | [growthbook/growthbook](https://github.com/growthbook/growthbook) stats engine (core MIT; licence file mixed, so no code copied) | `readout()` in `commerce_hq/experiments.py` | verified by tests. Tonight's traffic (20-23 visits a day) returns "too early", which is the honest answer |
| Regular tool and connector check | owner's request | No new job: the existing SCOUT run (topic 0, `shift/PLAYBOOK.md` in project files) now reads this file first; Thursday runs the catalog check, Friday uses `readout()` | implemented-untested |

Two things the 40RTY audit does that we left out on purpose: it suggests an `llms.txt` file (log studies in 2026 found 97% of
llms.txt files got zero requests and AI crawlers rarely read them: [ppc.land summary of Ahrefs/Originality.ai data](https://ppc.land/llms-txt-adoption-rises-8-8x-but-97-of-files-get-zero-ai-requests/);
secondary source), and it suggests backfilling GTIN barcodes (we have none; inventing them is forbidden by operating policy s4).
Also learned: its queries use `ProductVariant.barcode`, which Shopify's current Admin API rejects as deprecated (`barcodes` now).

## Looked at, not adopted

| Project | Licence, stars | What it offers | Why not now |
|---|---|---|---|
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | MIT, 66K | CRO, copywriting, SEO, email skills for agents | **Already in use**: the same skill set (cro, copywriting, seo-audit, emails...) is loaded in our sessions |
| [Shopify/Shopify-AI-Toolkit](https://github.com/Shopify/Shopify-AI-Toolkit) | MIT, 669 | Official Shopify docs, schema checks, store commands for agents | We already have the Shopify connector with the same schema checks; useful later if a Python agent needs CLI store access |
| [Shopify/dawn](https://github.com/Shopify/dawn) | Shopify theme licence, 3.1K | Reference theme | We run Horizon (Shopify's newer theme); no reason to switch |
| [Shopify/shop-chat-agent](https://github.com/Shopify/shop-chat-agent) | no SPDX licence, 151 | Reference AI chat app for a storefront | Needs a hosted app and API key; Shopify Inbox (free, PR 29) covers chat at our size |
| [Universal-Commerce-Protocol/ucp](https://github.com/Universal-Commerce-Protocol/ucp), [agentic-commerce-protocol](https://github.com/agentic-commerce-protocol/agentic-commerce-protocol), [google-agentic-commerce/AP2](https://github.com/google-agentic-commerce/AP2) | Apache-2.0 | Standards for AI assistants to buy from stores | Shopify implements these for its merchants; nothing for us to build. Clean product data (above) is our part |
| [medusajs/medusa](https://github.com/medusajs/medusa), [saleor/saleor](https://github.com/saleor/saleor), [vendure](https://github.com/vendure-ecommerce/vendure) | various, 23-38K | Whole store platforms | Would replace Shopify; hosting and work for no gain |
| [umami](https://github.com/umami-software/umami) (MIT), [plausible](https://github.com/plausible/analytics) (AGPL), [PostHog](https://github.com/PostHog/posthog) | 30-41K | Visitor analytics | Need hosting; Shopify's own analytics (ShopifyQL, already read by `bi.py`) is enough at 20 visits a day |
| [knadh/listmonk](https://github.com/knadh/listmonk) | AGPL-3.0, 25K | Self-hosted email | Needs hosting and a mail sender; Shopify Email is built in |
| [GoogleChrome/lighthouse](https://github.com/GoogleChrome/lighthouse), [unlighthouse](https://github.com/harlan-zw/unlighthouse) | Apache-2.0 / MIT | Speed and SEO audits of every page | Still blocked: the store's domain is not in this environment's network allowlist (PR 29) |
| [nexscope-ai/eCommerce-Skills](https://github.com/nexscope-ai/eCommerce-Skills), [Ryze-AI-Adgent/shopify-mcp](https://github.com/Ryze-AI-Adgent/shopify-mcp) | MIT / Apache-2.0 | Prompt skills for growth plans and order analytics | Mostly general advice that funnels to paid products; our own skills already cover it, and order analytics needs orders |

## New connectors and tools (searched 2026-12-14 in the Claude connector directory)

None is worth connecting tonight. What exists, for the SCOUT run to re-check:

- **Already connected and unused for Kindwater: Zapier.** Could deliver shift alerts by email instead of the blocked Telegram
  route. Not set up: it sends messages, so it needs a written owner OK first.
- **Search traffic reporting** (Windsor.ai, Supermetrics, Adspirer, Rampify list Google Search Console): would let shifts read
  Search Console without the owner's browser. Prices not checked; most are paid. Revisit once Google sends real visitors.
- **TikTok for Business** connector: reads ad results. Only useful if paid TikTok ads continue after the $30 Promote test.
- **Klaviyo, Semrush, Ahrefs**: paid at any useful level, or need a new account. Not needed at our size.

Owner steps if any of these is later chosen (one grouped line, nothing to do now): sign in to the tool once on claude.ai and
approve the connection; we never ask for keys in chat.
