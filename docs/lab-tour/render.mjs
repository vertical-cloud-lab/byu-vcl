// Renders docs/lab-tour/{overview.png, floorplan.png, tour.mp4, capture.mp4, capture.gif} from scene/
// with headless Chrome. Every view draws the walk-based room (scene/world.js), so build populate/assets/ first
// (python3 populate/build_assets.py).
//   npm ci && node render.mjs [overview] [plan] [tour] [capture]     (no argument: all four)
//   node render.mjs populate  the empty room filled object by object from populate/inventory.json: populate/populate.mp4,
//                             populate/populate.gif and the stills populate/{full,empty,plan,assets}.png (populate/README.md)
//   node render.mjs recon     the reconstruction from the two-phone walk: recon_overview.png, recon_plan.png,
//                             recon_tour.mp4 and recon_tour.gif, from recon/cloud.ply and recon/path.json (recon/README.md)
//   node render.mjs electrical  the electrical layer from electrical/inventory.json: electrical/overview.png,
//                             electrical/plan.png, electrical/tour.mp4 and electrical/tour.gif (electrical/README.md).
//                             Env EL_FPS (24), EL_SKIP_STILLS=1, EL_SKIP_TOUR=1, EL_GIF_ONLY=1 (tour.gif from the frames)
// Env: CHROME (default /usr/bin/google-chrome), FFMPEG (default ffmpeg), FPS (30), WORKERS (3),
//      CAPTURE_FPS (20, for capture.mp4; capture.gif is always 6 fps).
//      populate: POP_FPS (30, populate.mp4), POP_GIF_FPS (8, populate.gif), POP_GIF_ONLY=1 (only the GIF), POP_SKIP_GIF=1,
//      POP_SKIP_STILLS=1. RESUME=1 keeps frames already rendered into frames/ by a run that was cut short.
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
const CAPTURE_FPS = Number(process.env.CAPTURE_FPS || 20);
const want = process.argv.slice(2);
const doit = (k) => want.length === 0 || want.includes(k);

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary' };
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
async function open(mode, viewport = { width: 1920, height: 1080 }, base = BASE) {
  const page = await browser.newPage({ viewport, deviceScaleFactor: 1 });
  page.on('pageerror', (e) => console.error(`[${mode}] pageerror:`, e.message));
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.error(`[${mode}] ${m.type()}:`, m.text()); });
  await page.goto(`${base}?mode=${mode}`);
  await page.waitForFunction(() => window.LAB && window.LAB.ready === true, null, { timeout: 300000 });
  await page.evaluate(() => document.fonts.ready);
  return page;
}

if (doit('overview')) {
  const p = await open('overview');
  await p.screenshot({ path: path.join(ROOT, 'overview.png'), timeout: 0 });
  await p.close();
  console.log('overview.png');
}
if (doit('plan')) {
  const p = await open('plan');
  await p.screenshot({ path: path.join(ROOT, 'floorplan.png'), timeout: 0 });
  await p.close();
  console.log('floorplan.png');
}
// RESUME=1 keeps the frames already in dir (a run that was cut short) and renders only the missing ones
async function frames(mode, viewport, fps, dir, base = BASE, ext = 'png') {
  const RESUME = !!process.env.RESUME;
  if (!RESUME) fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const probe = await open(mode, viewport, base);
  const duration = await probe.evaluate(() => window.LAB.duration);
  viewport = (await probe.evaluate(() => window.LAB.size)) || viewport;
  await probe.close();
  const n = Math.round(duration * fps) + 1;
  console.log(`${mode}: ${duration.toFixed(2)} s, ${n} frames at ${fps} fps, ${WORKERS} workers`);
  const t0 = Date.now();
  const file = (i) => path.join(dir, `f${String(i).padStart(5, '0')}.${ext}`);
  const todo = [...Array(n).keys()].filter((i) => !(RESUME && fs.existsSync(file(i))));
  if (RESUME) console.log(`  resuming: ${n - todo.length} frames kept, ${todo.length} to render`);
  // without RESUME each worker takes one contiguous run of frames; resuming, every WORKERS-th missing frame
  const chunk = Math.ceil(todo.length / WORKERS);
  await Promise.all([...Array(WORKERS).keys()].map(async (w) => {
    const mine = RESUME ? todo.filter((_, k) => k % WORKERS === w) : todo.slice(w * chunk, (w + 1) * chunk);
    if (!mine.length) return;
    const page = await open(mode, viewport, base);
    for (const i of mine) {
      await page.evaluate((t) => window.LAB.frame(t), Math.min(i / fps, duration));
      await page.screenshot({ path: file(i), timeout: 0, ...(ext === 'jpg' ? { type: 'jpeg', quality: 95 } : {}) });
      if (i % 100 === 0) console.log(`  frame ${i}/${n}  ${((Date.now() - t0) / 1000).toFixed(0)} s`);
    }
    await page.close();
  }));
  return t0;
}
if (doit('tour')) {   // JPEG frames, as for populate.mp4: much quicker to grab than PNG, and lost in the H.264 anyway
  const dir = path.join(ROOT, 'frames', 'tour');
  const t0 = await frames('tour', undefined, FPS, dir, BASE, 'jpg');
  execFileSync(FFMPEG, ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, 'f%05d.jpg'),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path.join(ROOT, 'tour.mp4')]);
  console.log(`tour.mp4 (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
}
if (doit('capture')) {
  const dir = path.join(ROOT, 'frames', 'capture');
  const t0 = await frames('capture', undefined, CAPTURE_FPS, dir);
  const input = ['-y', '-loglevel', 'error', '-framerate', String(CAPTURE_FPS), '-i', path.join(dir, 'f%05d.png')];
  execFileSync(FFMPEG, [...input, '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
    path.join(ROOT, 'capture.mp4')]);
  // GIF: 6 fps, 720 px wide, 80 colours, no dither keeps it near 9 MB. Both phone views change all over in every frame, and
  // since the room became textured (5 December) 8 fps at 800 px came to 15 MB (before that, 7 MB; 10 fps, 960 px, dithered, 18 MB)
  execFileSync(FFMPEG, [...input, '-vf', 'fps=6,scale=720:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=80:stats_mode=diff[p];'
    + '[b][p]paletteuse=dither=none:diff_mode=rectangle', '-loop', '0', path.join(ROOT, 'capture.gif')]);
  console.log(`capture.mp4, capture.gif (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
}
if (want.includes('recon')) { // opt-in: needs recon/cloud.ply and recon/path.json
  const RECON = BASE.replace('index.html', 'recon.html');
  for (const [mode, file] of [['overview', 'recon_overview.png'], ['plan', 'recon_plan.png']]) {
    const p = await open(mode, undefined, RECON);
    await p.screenshot({ path: path.join(ROOT, file) });
    await p.close();
    console.log(file);
  }
  const RFPS = Number(process.env.RECON_FPS || 30);
  const dir = path.join(ROOT, 'frames', 'recon');
  const t0 = await frames('walk', undefined, RFPS, dir, RECON);
  const input = ['-y', '-loglevel', 'error', '-framerate', String(RFPS), '-i', path.join(dir, 'f%05d.png')];
  // a speckled cloud compresses badly: CRF 21 made a 118 MB file, so cap the rate (about 20 MB)
  execFileSync(FFMPEG, [...input, '-c:v', 'libx264', '-preset', 'medium', '-crf', '27', '-maxrate', '3.2M', '-bufsize', '6.4M',
    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path.join(ROOT, 'recon_tour.mp4')]);
  // GIF: the first 20 s only (the orbit and the start of the walk), 560 px at 6 fps, about 7 MB
  execFileSync(FFMPEG, [...input, '-t', '20', '-vf', 'fps=6,scale=560:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];'
    + '[b][p]paletteuse=dither=none:diff_mode=rectangle', '-loop', '0', path.join(ROOT, 'recon_tour.gif')]);
  console.log(`recon_tour.mp4, recon_tour.gif (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
}
if (want.includes('populate')) { // opt-in: needs populate/assets/ (populate/build_assets.py) and populate/inventory.json
  const POP = BASE.replace('index.html', 'populate.html');
  const PD = path.join(ROOT, 'populate');
  const GIF_ONLY = !!process.env.POP_GIF_ONLY;   // POP_GIF_ONLY=1: only the wide-view GIF
  const STILLS = GIF_ONLY || process.env.POP_SKIP_STILLS ? [] : [['full', 'full.png'], ['empty', 'empty.png'], ['plan', 'plan.png'], ['lineup', 'assets.png']];
  for (const [mode, file] of STILLS) {
    const p = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
    p.on('pageerror', (e) => console.error(`[${mode}] pageerror:`, e.message));
    await p.goto(`${POP}?mode=${mode}${mode === 'lineup' ? '&cols=12' : ''}`);
    await p.waitForFunction(() => window.READY === true, null, { timeout: 300000 });
    await p.screenshot({ path: path.join(PD, file) });
    await p.close();
    console.log(`populate/${file}`);
  }
  if (!GIF_ONLY) {
    const PFPS = Number(process.env.POP_FPS || 30);
    const dir = path.join(ROOT, 'frames', 'populate');
    const t0 = await frames('populate', undefined, PFPS, dir, POP, 'jpg');   // JPEG frames: 0.1 s to grab instead of 0.5 s
    const input = ['-y', '-loglevel', 'error', '-framerate', String(PFPS), '-i', path.join(dir, 'f%05d.jpg')];
    execFileSync(FFMPEG, [...input, '-c:v', 'libx264', '-preset', 'slow', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path.join(PD, 'populate.mp4')]);
    console.log(`populate/populate.mp4 (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
  }
  // GIF: the same run from one fixed view of the whole room, so that each GIF frame only stores what changed
  // (POP_SKIP_GIF=1 leaves populate.gif as it is)
  if (!process.env.POP_SKIP_GIF) {
  const GFPS = Number(process.env.POP_GIF_FPS || 8);
  const gdir = path.join(ROOT, 'frames', 'populate_wide');
  const t1 = await frames('populate&cam=wide', undefined, GFPS, gdir, POP, 'jpg');
  execFileSync(FFMPEG, ['-y', '-loglevel', 'error', '-framerate', String(GFPS), '-i', path.join(gdir, 'f%05d.jpg'),
    '-vf', 'scale=800:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle',
    '-loop', '0', path.join(PD, 'populate.gif')]);
  console.log(`populate/populate.gif (${((Date.now() - t1) / 1000).toFixed(0)} s)`);
  }
}
if (want.includes('electrical')) { // opt-in: the electrical layer (electrical/inventory.json, scene/electrical.js)
  const EL = BASE.replace('index.html', 'electrical.html');
  const ED = path.join(ROOT, 'electrical');
  if (!process.env.EL_SKIP_STILLS) {
    for (const [mode, file] of [['overview', 'overview.png'], ['plan', 'plan.png']]) {
      const p = await open(mode, undefined, EL);
      await p.screenshot({ path: path.join(ED, file), timeout: 0 });
      await p.close();
      console.log(`electrical/${file}`);
    }
  }
  if (!process.env.EL_SKIP_TOUR) {
    const EFPS = Number(process.env.EL_FPS || 24);
    const dir = path.join(ROOT, 'frames', 'electrical');
    const t0 = Date.now();
    if (!process.env.EL_GIF_ONLY) {   // EL_GIF_ONLY=1: only rebuild tour.gif from the frames already in frames/electrical
      await frames('tour&ao=0', undefined, EFPS, dir, EL, 'jpg');
      execFileSync(FFMPEG, ['-y', '-loglevel', 'error', '-framerate', String(EFPS), '-i', path.join(dir, 'f%05d.jpg'), '-c:v', 'libx264',
        '-preset', 'slow', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path.join(ED, 'tour.mp4')]);
    }
    // GIF for the PR thread. Not the fly-through itself: its camera never stops moving, so every pixel of every frame changes
    // and a GIF of it runs past 20 MB. Instead a slideshow of its stops, 960 px wide: the opening view, the middle of each
    // stop's hold for 2.5 s, the closing view. The times follow the timeline in scene/electrical.js.
    const D = JSON.parse(fs.readFileSync(path.join(ED, 'inventory.json'), 'utf8'));
    const TT = D.views.tourTiming || { intro: 3, move: 2.2, hold: 3.6, outMove: 2.4, outHold: 2 };
    const picks = [[TT.intro / 2, 2]];
    let tt = TT.intro;
    for (const st of D.stops) { tt += TT.move; const h = st.hold || TT.hold; picks.push([tt + h / 2, 2.5]); tt += h; }
    picks.push([tt + TT.outMove + TT.outHold / 2, 2.5]);
    const nf = fs.readdirSync(dir).filter((f) => /^f\d{5}\.jpg$/.test(f)).length;
    const file = (t) => path.join(dir, `f${String(Math.min(nf - 1, Math.round(t * EFPS))).padStart(5, '0')}.jpg`);
    const list = path.join(dir, 'gif.txt');
    fs.writeFileSync(list, picks.map(([t, d]) => `file '${file(t)}'\nduration ${d}\n`).join('') + `file '${file(picks.at(-1)[0])}'\n`);
    execFileSync(FFMPEG, ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-fps_mode', 'vfr', '-vf',
      'scale=960:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse=dither=sierra2_4a',
      '-loop', '0', path.join(ED, 'tour.gif')]);
    console.log(`electrical/tour.mp4, electrical/tour.gif (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
  }
}
await browser.close();
server.close();
