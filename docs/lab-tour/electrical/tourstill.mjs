// Stills of the electrical fly-through at given times, to check the stops before the full render:
//   node electrical/tourstill.mjs OUTDIR t [t ...]     -> OUTDIR/tour_<t>.jpg (1920 x 1080)
//   INV=file.json reads electrical/file.json instead of inventory.json (to try stop cameras)
import { chromium } from 'playwright-core';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..');
const [outDir, ...times] = process.argv.slice(2);
fs.mkdirSync(outDir, { recursive: true });
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg' };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, path.normalize(decodeURIComponent(req.url.split('?')[0])));
  if (!f.startsWith(ROOT)) { res.writeHead(403); res.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); res.end(d); });
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
p.on('pageerror', (e) => console.error('pageerror:', e.message));
await p.goto(`http://127.0.0.1:${server.address().port}/scene/electrical.html?mode=tour&ao=0${process.env.INV ? '&inv=' + process.env.INV : ''}`);
await p.waitForFunction(() => window.READY === true, null, { timeout: 300000 });
console.log('duration', await p.evaluate(() => window.LAB.duration));
for (const t of times) {
  const t0 = Date.now();
  await p.evaluate((v) => window.LAB.frame(v), Number(t));
  await p.screenshot({ path: path.join(outDir, `tour_${t}.jpg`), type: 'jpeg', quality: 85, timeout: 0 });
  console.log(t, `${Date.now() - t0} ms`);
}
await browser.close(); server.close();
