---
name: ad-creative-pack
description: Produce a ready-to-review ad and social creative pack (hooks, ad copy, image briefs, Canva drafts) for one listed product. Use when a product page exists and the owner wants marketing assets. Never spends money.
---

# Ad creative pack (no spend)

## Purpose
Ready-to-review hooks, copy and visuals for one product, with no spend and no posting.

## Methodology
Facts from the product fact sheet only; several angles per pack; claims review before anything leaves drafts.

## Approved tools
`marketing:campaign-plan`, `marketing:content-creation`, `marketing:brand-review`, Canva connector (`generate-image`, `create-design`, `resize-design`, `export-design`).


## Procedure
1. Read the product's sourced fact sheet and the draft page. Facts only from those.
2. Write 5 hooks (pain, outcome, curiosity, social-use, gift angle), 3 primary texts (<= 125 chars
   first line), 3 headlines, and a 15-second UGC-style script for TikTok/Reels.
3. Make Canva drafts: 1080x1080, 1080x1920, 1200x628. Generated images must be labelled as
   illustrations in our records; never present an AI image as a real customer photo or the real
   product if it differs from the supplier item.
4. Run `marketing:brand-review` for unsupported claims (health, safety, "#1", fake urgency).
5. Store assets and copy under the product's record with `simulated=0` only for real facts.

## Hard limits
- No ad account creation, no budget, no boosting, no posting. Those are ad spend / external messages:
  each needs an approved `approvals` row and `commercial_launch_authorized = true`.
- Canva Pro-only features (e.g. background remover) cost money; if the account is free, say so and
  skip them instead of upgrading.

## Quality checklist
- [ ] No unsupported health/safety/#1 claims
- [ ] AI images labelled as illustrations internally
- [ ] Sizes 1080x1080, 1080x1920, 1200x628

## KPIs
Packs approved without rework; once ads are approved: hook rate, CTR, cost per order vs contribution.

## Sources
- Meta ad specs: https://www.facebook.com/business/ads-guide
- FTC advertising and marketing basics: https://www.ftc.gov/business-guidance/advertising-marketing

## Limitations
No ad account, budget, boosting or posting (approval-gated). Canva Pro features may cost money.
