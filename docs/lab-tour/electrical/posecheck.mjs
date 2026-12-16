// Render the room, with the electrical layer, from solved short-frame poses (electrical/poses.json, from align.py):
//   node electrical/posecheck.mjs OUTDIR frame [frame ...]    -> OUTDIR/<frame>.png, 540 x 960 (the portrait frame's view)
// Env LAYER=0 leaves the electrical layer out.
import { chromium } from 'playwright-core';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..');
const [outDir, ...only] = process.argv.slice(2);
const poses = JSON.parse(fs.readFileSync(path.join(HERE, 'poses.json'), 'utf8')).poses;
fs.mkdirSync(outDir, { recursive: true });
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg' };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, path.normalize(decodeURIComponent(req.url.split('?')[0])));
  if (!f.startsWith(ROOT)) { res.writeHead(403); res.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); res.end(d); });
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await browser.newPage({ viewport: { width: 540, height: 960 } });
p.on('pageerror', (e) => console.error('pageerror:', e.message));
await p.goto(`http://127.0.0.1:${server.address().port}/scene/electrical.html?mode=pose&w=540&h=960`);
await p.waitForFunction(() => window.READY === true, null, { timeout: 300000 });
for (const k of only) {
  if (!poses[k]) { console.error('no pose for', k); continue; }
  await p.evaluate(([v, layer]) => window.LAB.pose(v, { layer }), [poses[k], process.env.LAYER !== '0']);
  await p.screenshot({ path: path.join(outDir, `${k}.png`), timeout: 0 });
  console.log(k);
}
await browser.close(); server.close();
