# Kindwater short videos (code-rendered)

- `videos.json`: one entry per video (beats with timing and on-screen text; `*words*` are highlighted).
- `template.html`: the look (cream background, falling water lines, Fraunces/Inter fonts, safe zone for TikTok/Reels buttons).
- `render.js`: renders every video (or the ids given) to `out/<id>.mp4` plus a cover JPG.

Rebuild: `NODE_PATH=$(npm root -g) node marketing_video/render.js` (needs Playwright + ffmpeg; ~40 s per video).
Change copy in `videos.json`; change colours/fonts in `template.html`. Captions: `CAPTIONS.md`.
Fonts: Fraunces and Inter, SIL Open Font License (Google Fonts).
