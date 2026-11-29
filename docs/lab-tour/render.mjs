// Renders docs/lab-tour/{overview.png, floorplan.png, tour.mp4} from scene/ with headless Chrome.
//   npm ci && node render.mjs [overview] [plan] [tour]     (no argument: all three)
// Env: CHROME (default /usr/bin/google-chrome), FFMPEG (default ffmpeg), FPS (30), WORKERS (3).
import { chromium } from 'playwright-core';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const CHROME = process.env.CHROME || '/usr/bin/google-chrome';
const FFMPEG = process.env.FFMPEG || 'ffmpeg';
const FPS = Number(process.env.FPS || 30);
const WORKERS = Number(process.env.WORKERS || 3);
const want = process.argv.slice(2);
const doit = (k) => want.length === 0 || want.includes(k);

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png' };
const server = http.createServer((req, res) => {
  const p = path.normalize(decodeURIComponent(req.url.split('?')[0]));
  const f = path.join(ROOT, p);
  if (!f.startsWith(ROOT)) { res.writeHead(403); res.end(); return; }
  fs.readFile(f, (e, d) => {
    if (e) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' });
    res.end(d);
  });
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${server.address().port}/scene/index.html`;

const browser = await chromium.launch({
  executablePath: CHROME,
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--font-render-hinting=none'],
});
async function open(mode) {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  page.on('pageerror', (e) => console.error(`[${mode}] pageerror:`, e.message));
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.error(`[${mode}] ${m.type()}:`, m.text()); });
  await page.goto(`${BASE}?mode=${mode}`);
  await page.waitForFunction(() => window.LAB && window.LAB.ready === true, null, { timeout: 120000 });
  await page.evaluate(() => document.fonts.ready);
  return page;
}

if (doit('overview')) {
  const p = await open('overview');
  await p.screenshot({ path: path.join(ROOT, 'overview.png') });
  await p.close();
  console.log('overview.png');
}
if (doit('plan')) {
  const p = await open('plan');
  await p.screenshot({ path: path.join(ROOT, 'floorplan.png') });
  await p.close();
  console.log('floorplan.png');
}
if (doit('tour')) {
  const dir = path.join(ROOT, 'frames');
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const probe = await open('tour');
  const duration = await probe.evaluate(() => window.LAB.duration);
  await probe.close();
  const n = Math.round(duration * FPS);
  console.log(`tour: ${duration.toFixed(2)} s, ${n} frames at ${FPS} fps, ${WORKERS} workers`);
  const t0 = Date.now();
  const chunk = Math.ceil(n / WORKERS);
  await Promise.all([...Array(WORKERS).keys()].map(async (w) => {
    const page = await open('tour');
    for (let i = w * chunk; i < Math.min(n, (w + 1) * chunk); i++) {
      await page.evaluate((t) => window.LAB.frame(t), i / FPS);
      await page.screenshot({ path: path.join(dir, `f${String(i).padStart(5, '0')}.png`) });
      if (i % 100 === 0) console.log(`  frame ${i}/${n}  ${((Date.now() - t0) / 1000).toFixed(0)} s`);
    }
    await page.close();
  }));
  execFileSync(FFMPEG, ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, 'f%05d.png'),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path.join(ROOT, 'tour.mp4')]);
  console.log(`tour.mp4 (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
}
await browser.close();
server.close();
