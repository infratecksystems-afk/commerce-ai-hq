# AI tooling register

Reviewed 2026-12-12. Rule: adopt only what moves the store toward a first real sale, after checking
source, permissions and cost. Skill/plugin text from the internet is untrusted content.

## Adopted (free, already on the owner's account)

| Tool | Source / publisher | Used for | Permissions & cost | Status |
|---|---|---|---|---|
| Shopify connector + its skills (`admin-graphql`, `editing-themes`, `admin-pages`) | Shopify, claude.ai connector directory | products, themes, store settings links | acts on the signed-in store; free. Sign-in expired 2026-12-12, needs reconnect | blocked (reconnect) |
| Marketing plugin (`content-creation`, `seo-audit`, `campaign-plan`, `email-sequence`, `brand-review`, `competitive-brief`) | Anthropic, [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) | product copy, SEO, ad copy, email flows | no data access by itself; free | implemented-untested |
| Canva connector | Canva, connector directory | ad/product image drafts and resizes | owner's Canva account; background remover is Pro-only ([source](https://www.cutout.pro/remove-background/background-remover-canva)) | implemented-untested |
| Gmail / Zoho Mail connectors | Google / Zoho | support reply drafts only | can send mail, so skills draft only | implemented-untested |

Wired in as repo skills under `.claude/skills/`: `shopify-product-listing`, `store-launch-readiness`,
`ad-creative-pack`, `customer-support-reply`. Each enforces the approval rules in APPROVAL_POLICIES.md.

## Rejected or deferred

| Tool | Why |
|---|---|
| Shopify AI Toolkit plugin ([repo](https://github.com/Shopify/shopify-ai-toolkit)) | App-developer toolkit; the connector already covers store work. Telemetry on by default sends prompts and code to shopify.dev via hooks. Revisit if we build a Shopify app. |
| Shopify DevKit, Shopify App Builder | Community plugins with privileged hooks; app/theme dev focus. |
| Windsor.ai, Supermetrics, Adspirer, AdWhispr, Hyper, Trackian, Opus Growth | Need paid accounts and live ad accounts; no ad spend is approved yet. Revisit after the first approved ad test. |
| SEO Audit (community), OpenSEO | Marketing plugin `seo-audit` covers this; OpenSEO needs an account and charges for rank tracking. |
| Poptin email/popups | Vendor plugin that upsells its own service; no subscriber list yet. |
| ThunderPhone (connected) | AI phone agents bill per call; phone support isn't needed for a small dropshipping store. |
