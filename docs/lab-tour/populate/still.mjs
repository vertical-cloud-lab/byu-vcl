// One still of populate.html for checking a change:  node populate/still.mjs "mode=full" out.png [width height]
import { chromium } from 'playwright-core';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [qs = 'mode=full', out = '/tmp/still.png', w = '1920', h = '1080'] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg' };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, path.normalize(decodeURIComponent(req.url.split('?')[0])));
  if (!f.startsWith(ROOT)) { res.writeHead(403); res.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); res.end(d); });
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await browser.newPage({ viewport: { width: +w, height: +h } });
p.on('pageerror', (e) => console.error('pageerror:', e.message));
p.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.error(m.type() + ':', m.text()); });
const t0 = Date.now();
await p.goto(`http://127.0.0.1:${server.address().port}/scene/populate.html?${qs}`);
await p.waitForFunction(() => window.READY === true, null, { timeout: 600000 });
const t1 = Date.now();
if (process.env.FRAMES) {   // populate mode: FRAMES="10,40,80" renders those moments (s) to out_<t>.jpg and times them
  for (const t of process.env.FRAMES.split(',').map(Number)) {
    const a = Date.now();
    await p.evaluate((t) => window.LAB.frame(t), t);
    await p.screenshot({ path: out.replace(/\.\w+$/, `_${t}.jpg`), type: 'jpeg', quality: 92 });
    console.log(`t=${t}s: ${((Date.now() - a) / 1000).toFixed(2)} s`);
  }
} else await p.screenshot({ path: out });
if (process.env.BOXES) fs.writeFileSync(process.env.BOXES, JSON.stringify(await p.evaluate(() => window.BOXES())));   // object boxes too
console.log(`load ${((t1 - t0) / 1000).toFixed(1)} s, shot ${((Date.now() - t1) / 1000).toFixed(1)} s ->`, out);
await browser.close(); server.close();
