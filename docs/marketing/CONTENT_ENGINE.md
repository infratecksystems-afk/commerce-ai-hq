# Kindwater content engine (directive section 7)

Status: **implemented-untested**. 9 videos are ready and none are posted. The TikTok account exists, but its
username isn't recorded here and it has no posts, so **there is no performance data**. Every results column in
the log is empty on purpose. Don't estimate views or sales.

## Pipeline

Research → Script → Creative brief → Production → Quality review → Approval → Publication → Analytics → Learning

| Stage | Who | Output | Where |
|---|---|---|---|
| Research | Video thread, with input from the growth-strategy thread (customer language) and the competitor notes (`marketing/COMPETITOR_VIDEOS.md`) | Hook and topic list, each claim with its source | this doc, "Topic bank" |
| Script | Video thread | Scenes, captions, source chips | `marketing_video/edits.json` |
| Creative brief | Video thread | Look, assets and AI-label needs | `docs/marketing/CREATIVE_STUDIO.md` |
| Production | Code render (`render-edits.js`), owner's phone footage once the sample arrives | 1080x1920 MP4 + cover | project files `marketing/videos/` |
| Quality review | Video thread | Frame sheet checked: product real and uncropped, sources on screen, AI chip, captions clear of the buttons, no price, no health claims | PR notes |
| Approval | Owner. Posting is a commercial action (CLAUDE.md), and the owner posting from their own phone counts as approval for that post | — | `content-log.csv` status |
| Publication | Owner, in the TikTok app (then Instagram, YouTube Shorts, Pinterest with the same file) | Post URL | `content-log.csv` |
| Analytics | Owner sends a screenshot of TikTok analytics 48 h after each post. Shopify sessions by UTM come from the store | Filled columns | `content-log.csv` |
| Learning | Video thread, weekly | Keep, kill or iterate each hook. Next week's list | this doc, "Weekly review" |

## Cadence

Target: 7 to 14 videos a week. 11 are ready (8 edited with product photos, 3 text-led), and the plan is
1 a day at about 7 PM ET. The same file goes to TikTok, Instagram Reels and YouTube Shorts, and the cover frame
goes to Pinterest. Raise to 2 a day only after the first week's numbers show which formats hold viewers.

## Asset ids and tagged links

- Id: `KWV-###`, one per video, never reused. Variants (a new hook on the same footage) get a new id, with
  `notes` naming the parent.
- Links: base `https://wnejeq-hg.myshopify.com/pages/start`. Until the store thread publishes that page, use
  `/products/shower-filter`.
  - TikTok and Instagram allow one bio link, so per-video tracking is **not possible** there:
    `?utm_source=tiktok&utm_medium=social&utm_campaign=bio` (same for instagram). Per-video results come from each
    app's own analytics (profile visits, link taps), matched to post times.
  - YouTube Shorts descriptions and Pinterest pins can carry a per-video link:
    `?utm_source=<youtube|pinterest>&utm_medium=social&utm_campaign=kw_shorts_w1&utm_content=<asset id, lower case>`.
- The full list, with each link written out, is in `content-log.csv` (repo `docs/marketing/` and project files
  `marketing/`).

## Week-1 posting order

| Id | Video | AI label |
|---|---|---|
| KWV-001 | Don't replace your shower head | on |
| KWV-002 | New filtered head, or keep yours? | on |
| KWV-003 | Why vitamin C? | on |
| KWV-004 | Chlorine or chloramine? | on |
| KWV-005 | What's inside | off |
| KWV-006 | 3 things before you buy | on |
| KWV-007 | Your shower water has a job (text) | off |
| KWV-008 | Vitamin C vs chlorine, science (text) | off |
| KWV-009 | Why we made Kindwater (text) | off |
| KWV-010 | What it doesn't do (objection answer) | on |
| KWV-011 | Renting? Filter your shower (experiment E04, hypothesis) | on |

## Topic bank (next, by format)

Formats come from the content types in the directive. Items marked * need the sample.

- Install tutorial*: the 5-step install from shot list P10, as a 20 s tutorial. Competitor research says the
  install-swap format is the category's biggest organic format.
- Cartridge swap*: 10 s, hands only.
- Unboxing, honest*: only what is really in the box.
- FAQ answers: "Will it fit my shower?" (only after we confirm the thread size), "How long does a cartridge
  last?" (maker's rating), "Chlorine or chloramine?" (KWV-004).
- Objections: "Why not just buy a filtered shower head?" (KWV-002), "Does vitamin C work on chloramine?" (an honest
  "our source covers chlorine only").
- Bathroom refresh: an AI lifestyle setting with the real product photo composited in, never redrawn. Waits
  for Canva's AI allowance (resets Jan 1) or another approved tool.
- Behind the scenes: "how a small brand picks a supplier", built from our own research notes.
- Comparison, facts only: inline filter vs filtered shower head (fit, cost to refill), using numbers from
  `research/` with their sources.

## Weekly review (fill after week 1)

Per video: 2-second hold (from TikTok's retention graph), average watch time, shares, saves, profile visits, and
link sessions by UTM. A video is kept as a format if it beats the account's median on 2-second hold and shares.
No data yet.
