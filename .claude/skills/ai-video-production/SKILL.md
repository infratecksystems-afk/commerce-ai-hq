---
name: ai-video-production
description: Produce photorealistic AI product clips for Kindwater (install, in use, refill swap) from the real product photos - tool and credit check, start frame, image-to-video, finishing, product-accuracy gate, library and TikTok hand-off. Use whenever a marketing agent needs new generated footage.
---

# AI video production

## Purpose
Make short 9:16 product clips that look like real phone footage and show the product exactly as it is, so
marketing agents can produce content without the owner filming.

## Methodology
Truth before looks: the product reference is the real Shopify photo, and a clip that draws the filter wrong is
rejected however good it looks. Spend cheap credits first (a start frame), expensive ones second (video).
Full steps and the tool table: `docs/marketing/AI_VIDEO_WORKFLOW.md`.

## Approved tools
Figma connector `weave_find_model` / `weave_run_model` (after the owner links Weave and pays for a plan),
Canva `create-video` (when its AI limit allows), ffmpeg, `marketing_video/ai_clips/qc.py`, Shopify connector
(read product media only). Any new tool goes through `security-privacy-review` first.

## Procedure
1. Add or edit the shot in `marketing_video/ai_clips/shots.json`.
2. Check tools and credits; if every free route is out, bring the owner one decision card with the exact price
   (approval required for any spend; never sign up with payment details yourself).
3. Start frame from the product photo; compare against `product.must_match`.
4. Image to video, 2 takes, 10 s, 9:16, with the negative prompt.
5. `qc.py finish`, then `qc.py check`; review the contact sheet and the clip; set pass or reject.
6. Save passing clips to project files `marketing/videos/ai-real/`, log them in `content-log.csv`, message the
   TikTok thread for the draft. Posting needs the owner (approval).

## Sources
Product photos: Shopify product `shower-filter` media (supplier photos). Prices: https://weave.figma.com/pricing and other vendor pages, dated in
the workflow doc. Claim rules: `.claude/product-marketing.md`.

## Quality checklist
- One filter, matte black, ribbed two-part housing, between arm and head.
- Water only from the shower head; nothing passes through solid parts; no object appears or vanishes.
- Hands natural; no faces, text, logos, watermarks; real speed, handheld feel.
- 1080x1920, 8-12 s, 30 fps, H.264; `qc.json` status `pass` with a reviewer note.
- TikTok AI label on; no chloramine, softening or before/after claims.

## KPIs
Share of takes that pass the gate (target 50%+), credits per passing clip, and after posting the TikTok 2-second
hold and shares against the account median (from `content-log.csv`).

## Limitations
Generated hands and threads often fail; the cartridge swap is the hardest shot. Credits cost money and each
Weave run needs the owner's tap on its cost card. AI clips are not evidence of product performance and are never
used as such.
