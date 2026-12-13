// Renders the edited Kindwater shorts in edits.json (1080x1920, 30 fps).
// Picture: edit.html (real supplier photos + AI shower clip frames + captions), one screenshot per frame.
// Sound: the AI clip's own water sound under its scenes, silence elsewhere (add app music when posting).
// Usage: NODE_PATH=$(npm root -g) node marketing_video/render-edits.js [id ...]
// Needs assets/clip/f%04d.jpg: ffmpeg -i assets/ai-shower-clip.mp4 -vf fps=30 -q:v 3 assets/clip/f%04d.jpg
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const DIR = __dirname, OUT = path.join(DIR, 'out'), FPS = 30;

function audioArgs(spec) {
  const clip = path.join(DIR, 'assets', 'ai-shower-clip.mp4');
  const parts = spec.scenes.filter(s => s.type === 'clip' && !s.clipDir);  // supplier clips: picture only (their voice-over is not ours)
  if (!parts.length) return { inputs: ['-f', 'lavfi', '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100'], filter: null };
  const inputs = ['-f', 'lavfi', '-t', String(spec.duration), '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100', '-i', clip];
  const chains = parts.map((s, i) => {
    const len = s.end - s.start;
    return `[2:a]atrim=${s.from}:${s.from + len},asetpts=PTS-STARTPTS,afade=t=in:d=0.08,afade=t=out:st=${Math.max(0, len - 0.15)}:d=0.15,` +
           `volume=0.8,adelay=${Math.round(s.start * 1000)}|${Math.round(s.start * 1000)}[a${i}]`;
  });
  const mix = `[1:a]${parts.map((_, i) => `[a${i}]`).join('')}amix=inputs=${parts.length + 1}:normalize=0:duration=first[aout]`;
  return { inputs, filter: chains.join(';') + ';' + mix };
}

async function renderOne(page, spec) {
  await page.evaluate(s => window.load(s), spec);
  const file = path.join(OUT, spec.id + '.mp4');
  const a = audioArgs(spec);
  const args = ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', ...a.inputs];
  if (a.filter) args.push('-filter_complex', a.filter, '-map', '0:v', '-map', '[aout]');
  else args.push('-map', '0:v', '-map', '1:a');
  args.push('-t', String(spec.duration), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '19',
            '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', file);
  const ff = spawn('ffmpeg', args, { stdio: ['pipe', 'inherit', 'inherit'] });
  const frames = Math.round(spec.duration * FPS);
  for (let f = 0; f < frames; f++) {
    await page.evaluate(t => window.seek(t), f / FPS);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise((res, rej) => ff.on('close', c => c === 0 ? res() : rej(new Error('ffmpeg ' + c))));
  await page.evaluate(t => window.seek(t), 1.6);
  await page.screenshot({ path: path.join(OUT, spec.id + '-cover.jpg'), type: 'jpeg', quality: 90 });
  console.log('rendered', file);
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const all = JSON.parse(fs.readFileSync(path.join(DIR, 'edits.json'), 'utf8'));
  const only = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(DIR, 'edit.html'));
  await page.evaluate(() => document.fonts.ready);
  for (const s of (only.length ? all.filter(s => only.includes(s.id)) : all)) await renderOne(page, s);
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
