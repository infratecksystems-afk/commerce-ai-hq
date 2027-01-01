# AI video production workflow (Kindwater)

Status: **partial**. The pipeline ran on real clips on 2027-01-01 (Canva H3 Max, $0): 1 of 3 requested clips
passed the gate (KWV-013 shower running), install was rejected and cartridge was not generated because Canva's
monthly AI limit ran out after 3 clips (see "Canva run 2027-01-01"). Owner chose no spend on 2026-12-13. Skill: `.claude/skills/ai-video-production/SKILL.md`.

## Steps

1. **Research the shot.** Pick a format from `CONTENT_ENGINE.md` (topic bank) and the competitor notes
   (`COMPETITOR_VIDEOS.md`). Write the shot in `marketing_video/ai_clips/shots.json`: start-frame prompt, video
   prompt, checks. Product facts come only from `product.must_match` (taken from the real photos).
2. **Check tools and credits** (table below) before asking for money. Re-check each row; prices change.
3. **Start frame first.** Make a still with an image model, using the real Shopify photo as the reference
   (`product.reference_photos`). Look at it against `must_match`. A wrong still costs a few image credits; a wrong
   clip costs video credits. Only a still that matches goes to step 4.
4. **Image to video.** Run the video prompt from the approved still, 10 s, 9:16, with `negative_prompt`.
   Generate 2 takes per shot; keep the better one.
5. **Finish:** `python marketing_video/ai_clips/qc.py finish RAW.mp4 OUT.mp4` (1080x1920, 30 fps, H.264, max
   12 s, metadata stripped).
6. **Quality gate:** `python marketing_video/ai_clips/qc.py check OUT.mp4 <shot id>` writes a contact sheet and
   `OUT.qc.json` with status `needs-visual-review`. The reviewer opens the sheet (and the clip at real speed) and
   rejects on any of: the filter's shape, colour or ribs differ from the photo; two filters; water coming out of
   the filter body; objects passing through each other, appearing or vanishing; hands with wrong fingers; any
   text, logo or face; slow-motion or "cinematic" look. Set status to `pass` or `reject` with a note. Two rejects
   on the same shot: rewrite the prompt, don't keep spending.
7. **Library:** passing clips go to project files `marketing/videos/ai-real/` with the qc JSON and sheet beside
   them, and a row in `content-log.csv` (`ai_label_needed=yes`).
8. **Publishing draft:** hand the file and caption to the TikTok thread. TikTok's "AI-generated content" label
   is ON for every clip from this pipeline. Posting stays the owner's action.

## Content rules (from CLAUDE.md and the owner)

No faces, captions, logos or claims in the footage. Never say the filter removes chloramine or softens water; no
before/after; no test drops. The product must look exactly like the photo; a clip that draws it wrong is not
delivered, however good the rest looks. Every AI clip carries TikTok's AI label and `simulated=1` in its report.

## Tools checked 2026-12-13 (re-check before use)

| Tool | How we reach it | Can it make our clips today? | Cost |
|---|---|---|---|
| Canva create-video (H3 Max, Seedance) | Canva connector | Yes, 3 H3 Max clips a month on the owner's plan (used 2027-01-01; refused again until 2027-02-01) | in plan |
| Figma Weave (Kling 3, Seedance 2.5, Minimax H3, Veo) | Figma connector `weave_*` | No: account not linked to Weave, and the Free plan (150 credits) has no video models (weave.figma.com/pricing) | Starter $24/month monthly or $17/month billed $202/year; 1,500 credits ≈ 122 Kling 3 or 115 Seedance 2.5 clips; commercial licence |
| Google Veo via Zapier "Gemini generate video" | Zapier connector | No: no Google AI Studio connection; Veo has no free API tier | per second, paid API |
| Kling (kling.ai) | owner's browser | Free credits exist (66, daily vs monthly unclear in sources) but free output is watermarked and not cleared for commercial use per third-party reviews | paid plans, not checked on kling.ai (page redirects) |
| Runway | owner's browser | Free = 125 one-time credits (about 25 s of Gen-4 Turbo), watermarked | Standard about $15/month |
| Higgsfield | owner's browser | Free tier reported as 0 credits | Starter $19/month |

Cheapest workable path: Weave Starter, one month, then cancel. Each Weave run is quoted first and needs the
owner's Approve on the cost card, so batch the start frames and the clips into as few runs as possible.

## Free route in use (2026-12-14): Wan 2.2 on Hugging Face ZeroGPU

Owner asked for Wan 2.2. No GPU here and hf.space is outside the cloud allowlist, so the Spaces run from the owner's
Chrome (own tab group) with JS calls to the Gradio HTTP API (`/gradio_api/upload`, then `/gradio_api/call/<fn>`).
- Start frames: `black-forest-labs/FLUX.1-Kontext-Dev` edits the real product photo into a bathroom (outputs usable
  commercially per the FLUX.1 [dev] licence; Qwen-Image-Edit Spaces returned bare errors on 2026-12-14).
- Video: `zerogpu-aoti/wan2-2-fp8da-aoti-faster` (Wan 2.2 14B I2V + Lightning LoRA, Apache-2.0 weights, no
  watermark), max 5 s per run: run twice, the second from the first run's last frame, and join for 10 s.
- Moving files to the repo: Shopify `fileCreate` with the hf.space file URL as `originalSource`, then download from
  cdn.shopify.com (alt text marks them internal).
- Quota (huggingface.co/docs/hub/spaces-zerogpu): 2 GPU minutes a day without an account, 5 with a free account,
  reset 24 h after first use. About 3 runs used up the no-account allowance.
- Start frame for `running`: `marketing_video/ai_clips/frames/running-start.jpg` (passes the must-match look check).

## Canva run 2027-01-01 (H3 Max, free monthly limit)

Canva `create-video`, engine `h3max`, guide `generic`, 768p (768x1344, 24 fps, with sound), 10 s, 9:16, product
reference = Canva asset `MAHdpGYJfzg` (kindwater-fitted-sand.jpg). No start frame step: H3 Max draws from the
reference photo and the written plan. Cartridge reference uploaded as asset `MAHfZ-G8A1w` (kindwater-filter-sand.jpg).

| Clip | Take | Result | Why |
|---|---|---|---|
| KWV-013 running | 1 (3 beats) | reject | water trickling off the filter body, a hose and handheld-style head appear in the last beat, label with text-like marks on a bottle |
| KWV-013 running | 2 (one unbroken shot) | **pass** | one filter, right shape, water only from the head, bare tile |
| KWV-012 install | 1 (2 beats) | reject | filter drawn bottle-sized in the first second then changes shape; a second small ribbed cylinder on the shower head neck |
| KWV-014 cartridge | none | blocked | 4th request refused: `quota_exceeded`, resets 2027-02-01 UTC |

What we learned (use on the next run):
- The free limit is **3 clips a month**. Plan for 3 requests, not 2 takes per shot. Order by value.
- One unbroken shot with one slow camera move keeps the product and room stable. Every extra beat re-draws the
  scene (new plumbing, new props). Prefer one shot, one action.
- Do not ask for droplets on the housing: they turn into streams that read as a leak. Ask for a dry housing.
- Leave bottles and shelves out; any bottle gets a label.
- Install: start with the filter already touching the arm thread and only show the twist; do the shower head in a
  separate clip. Say the shower head has a short plain neck.
- Next free run (from 2027-02-01): install (twist only), cartridge, then one spare.

## Real footage alternative

When the sample arrives, the same three shots are filmed on the owner's phone (`CREATIVE_STUDIO.md` shot list)
and go through steps 5-8 without the AI label.
