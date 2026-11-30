// Camera match: renders the scene from a real camera's pose and lays that camera's frame over it,
// so positions in scene/lab.js can be checked against a photo.
//   node match.mjs <photo> <out.png> "x=13.5&y=9.8&h=2.4&yaw=216&pitch=-38&vfov=40.5&hide=roomcam" [opacity] [side]
// opacity (default 0.5) is the photo's over the render; "side" adds the render and photo side by side below.
import { chromium } from 'playwright-core';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const [photo, out, params = '', opacity = '0.5', layout = ''] = process.argv.slice(2);
if (!photo || !out) { console.error('usage: node match.mjs <photo> <out.png> "<params>" [opacity] [side]'); process.exit(1); }
const TYPES = { '.html': 'text/html', '.js': 'text/javascript' };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, path.normalize(decodeURIComponent(req.url.split('?')[0])));
  if (!f.startsWith(ROOT)) { res.writeHead(403); res.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); res.end(d); });
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome',
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
page.on('pageerror', (e) => console.error('pageerror:', e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/scene/index.html?mode=match&${params}`);
await page.waitForFunction(() => window.LAB && window.LAB.ready === true, null, { timeout: 120000 });
const src = `data:image/${path.extname(photo).slice(1).replace('jpg', 'jpeg')};base64,${fs.readFileSync(photo).toString('base64')}`;
const renderPng = await page.screenshot();
await page.evaluate(([s, o]) => new Promise((done) => {
  const img = document.createElement('img');
  img.onload = done; img.src = s;
  Object.assign(img.style, { position: 'absolute', left: '0', top: '0', width: '1920px', height: '1080px', opacity: o, zIndex: 10 });
  document.body.appendChild(img);
}), [src, Number(opacity)]);
if (layout === 'side') {
  await page.setViewportSize({ width: 1920, height: 1620 });
  await page.evaluate(([r, s]) => {
    for (const [i, u] of [r, s].entries()) {
      const img = document.createElement('img'); img.src = u;
      Object.assign(img.style, { position: 'absolute', left: `${i * 960}px`, top: '1080px', width: '960px', height: '540px', zIndex: 11 });
      document.body.appendChild(img);
    }
    document.body.style.height = '1620px';
  }, [`data:image/png;base64,${renderPng.toString('base64')}`, src]);
  await page.waitForTimeout(300);
}
await page.screenshot({ path: out });
await browser.close();
server.close();
console.log(out);
