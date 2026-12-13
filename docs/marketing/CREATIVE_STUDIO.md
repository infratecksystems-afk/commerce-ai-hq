# Kindwater creative studio: brief, visual identity, shot list, phone guide

Status: **planned** for photography (the sample has not arrived), **implemented-untested** for the editing
workflow (`marketing_video/`, used to render 9 videos, none posted yet). Written 2026-12-13 for directive
section 6. Owner of this doc: video thread.

## 1. Rules that override everything here

- Show only the real product. Use real product imagery: today that means the 2 supplier photos on the store.
  Once the sample arrives, use the owner's own phone photos. AI may make **settings** (a bathroom, water, light),
  but it must not draw, redraw, recolour or "improve" the filter, cartridge, box or parts.
- No invented specs, dimensions, thread sizes, certifications, test results, reviews or box contents.
  Anything marked [CHECK ON SAMPLE] stays out of ads until the sample proves it.
- Claims allowed: vitamin C reacts with chlorine (USDA Forest Service, 2005: chlorine only, never chloramine);
  US tap water is disinfected with chlorine or chloramine (CDC); 20 stages and a 4-6 month cartridge life
  (maker's listing, labelled "maker's spec/rating"). No skin, hair or health results.
- Realistic AI footage or images get the platform's AI label, plus an on-screen "AI-generated scene" chip.

## 2. Brand personality and positioning cues

Calm, plain-spoken, honest, a bit nerdy about water. The brand is a sensible fix rather than a luxury spa.
The one visual idea is "keep your shower head": every hero image should make it obvious that the filter sits
**between** the shower arm and the customer's own head. (Positioning itself is owned by the "Set Kindwater growth
strategy" thread; this brief follows it.)

## 3. Visual identity

| Element | Spec |
|---|---|
| Palette | Cream `#F6F1E9` (backgrounds), ink green-black `#1E2A27` (text, buttons), teal `#2F6F6A` (labels), warm yellow `#FFC94D` (one highlighted word per caption only), product black as photographed |
| Type | Fraunces (headlines, wordmark), Inter (captions, labels). Both SIL Open Font License, in `marketing_video/fonts/` |
| Captions in video | Inter Heavy ~84 px on 1080 wide, white with a dark outline, one highlighted phrase, max 3 lines, placed at 60-75% height (clear of the TikTok/Reels buttons on the right and the caption area at the bottom) |
| Backgrounds | Pure white for product-only shots, cream for brand cards, real bathrooms (white tile, chrome or black fittings, daylight) for lifestyle |
| Light | Soft daylight from one side (window), no hard flash, no coloured gels. Water should catch light |
| Composition | Vertical 9:16 first. Product in the upper-middle; keep the lower 25% and right 12% free of key detail |
| Angles | Eye level for installed shots; 30-45 degrees above for flat-lays; straight-on macro for the cartridge layers |
| Motion | Slow push-ins, one cut every 1.5-3 s, a short punch-in on cuts; no spinning, no glitch effects |
| Quality bar | Sharp product edges, no visible upscaling blur, no supplier watermarks or other brands' logos, nothing cropped at the product's edges |

## 4. Product photography shot list (for the sample)

Shoot each on white (a sheet of white poster board) **and** in the bathroom where marked. Vertical and square.

| # | Shot | Where | Why it matters | Must show / avoid |
|---|---|---|---|---|
| P1 | Hero: filter alone, front, slightly from above | White | Main store image, thumbnails | Whole filter, both threaded ends visible |
| P2 | Filter, side view, and 3/4 view | White | Shape and depth | Same light as P1 |
| P3 | Filter next to a ruler or a dollar bill | White | Honest size. Customers ask "how big?" | Ruler numbers readable; no measurement claims beyond what the ruler shows |
| P4 | Close-up: inlet thread and outlet thread | White | Fit questions | Sharp threads; we still do not state a thread size unless the box or maker confirms it |
| P5 | Close-up: housing material and seams | White | Quality signal | Real texture; do not hide flaws |
| P6 | Opened housing with the cartridge half out | White | Shows the refill system | Only if it opens by hand as designed |
| P7 | Refill cartridge alone, then held in a hand | White + hand | Refill product page | Hand gives scale |
| P8 | Everything that is in the box, laid out flat | White | "What's included" | Only what is really in the box. This photo decides the box-contents copy |
| P9 | The box itself, front and back | White | Honest packaging | If it is a plain supplier box, show it as it is |
| P10 | Installation sequence (5 photos): head on arm → head off → tape on arm thread → filter on → head back on | Bathroom | Install guide, video 7 | Same angle for all 5; hands visible; no tools unless needed |
| P11 | Installed, wide: arm + filter + head, water off | Bathroom | Proof it keeps your head | Owner's real shower |
| P12 | Installed, water running, daylight | Bathroom | Lifestyle hero | Water catching light |
| P13 | Lifestyle details: towel, plant, hand under water (no faces needed) | Bathroom | Video b-roll | Nothing that implies skin or hair results |

Video footage (phone, vertical, 4K or 1080p at 30 fps, 5-10 s each): unboxing top-down; each P10 step as a
clip; turning water on with the filter installed; cartridge swap.

## 5. Phone guide for the owner (when the sample arrives)

One shot at a time. About 30 minutes in total.

1. Clean the phone camera lens with a soft cloth.
2. Daytime, near a window. Turn off the bathroom light if it is yellow.
3. Open the Camera app and keep it on **Photo** (not Portrait). Hold the phone upright.
4. Tap on the product on the screen to focus. If it is too bright or too dark, slide your finger up or down next to the yellow box.
5. White shots: put a sheet of white poster board on a table by the window. Bend a second sheet up behind it as a backdrop.
6. Take 3 photos of each shot in the list above. Don't zoom: move the phone closer instead.
7. For video, switch to **Video**, hold the phone with both hands, and count to 8 before you stop.
8. Send everything by dropping the photos and videos into the project chat. Don't edit them or add filters. I'll do the editing.

## 6. Reusable editing workflow (built)

- `marketing_video/edits.json`: each video is scenes (AI clip segments or photo framings with slow zooms and
  callouts), captions and source chips. `render-edits.js` renders 1080x1920 MP4s with the clip's water sound
  (~25 s per video). When the sample photos arrive, put them in `marketing_video/assets/` and point scenes at them.
- `marketing_video/videos.json` + `render.js`: text-only motion cards, for quick explainers.
- QA before handing a video over: frame contact sheet checked by eye (product not cropped, captions clear of the
  app's buttons, sources on screen for each claim, AI chip on AI scenes), ffprobe check (1080x1920, h264 + aac).
