// Renders the Kindwater short videos in videos.json to MP4 (1080x1920, 30 fps, silent AAC track).
// Usage: node marketing_video/render.js [video-id ...]
// Needs: Playwright (preinstalled in the cloud container) and ffmpeg.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const DIR = __dirname;
const OUT = path.join(DIR, 'out');
const FPS = 30;

async function renderOne(page, spec) {
  await page.evaluate(s => window.load(s), spec);
  const file = path.join(OUT, spec.id + '.mp4');
  const ff = spawn('ffmpeg', ['-y', '-v', 'error',
    '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-f', 'lavfi', '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100',
    '-shortest', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '20',
    '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', file], { stdio: ['pipe', 'inherit', 'inherit'] });
  const frames = Math.round(spec.duration * FPS);
  for (let f = 0; f < frames; f++) {
    await page.evaluate(t => window.seek(t), f / FPS);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise((res, rej) => ff.on('close', c => c === 0 ? res() : rej(new Error('ffmpeg ' + c))));
  // cover image = a frame from the hook beat
  await page.evaluate(t => window.seek(t), 2.0);
  await page.screenshot({ path: path.join(OUT, spec.id + '-cover.jpg'), type: 'jpeg', quality: 90 });
  console.log('rendered', file);
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const all = JSON.parse(fs.readFileSync(path.join(DIR, 'videos.json'), 'utf8'));
  const only = process.argv.slice(2);
  const specs = only.length ? all.filter(s => only.includes(s.id)) : all;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(DIR, 'template.html'));
  await page.evaluate(() => document.fonts.ready);
  for (const s of specs) await renderOne(page, s);
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
