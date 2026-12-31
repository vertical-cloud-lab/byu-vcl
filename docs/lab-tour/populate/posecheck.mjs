// Render the finished room from each solved walk-frame pose (populate/poses.json, from register.py):
//   node populate/posecheck.mjs OUTDIR [frame ...]     -> OUTDIR/<frame>.png at 1920 x 1080 (the frame's 16:9 view)
// Env QS: extra query string for populate.html (e.g. "shadow=0").
import { chromium } from 'playwright-core';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..');
const [outDir = '/tmp/posecheck', ...only] = process.argv.slice(2);
const poses = JSON.parse(fs.readFileSync(path.join(HERE, process.env.POSES || 'poses.json'), 'utf8'));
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
await p.goto(`http://127.0.0.1:${server.address().port}/scene/populate.html?mode=full&${process.env.QS || ''}`);
await p.waitForFunction(() => window.READY === true, null, { timeout: 300000 });
await p.evaluate(() => { const o = document.getElementById('overlay'); if (o) o.style.display = 'none'; });
for (const [k, v] of Object.entries(poses)) {
  if (only.length && !only.includes(k)) continue;
  await p.evaluate((v) => window.LAB.pose(v), v);
  await p.screenshot({ path: path.join(outDir, `${k}.png`), timeout: 0 });   // no limit: on a busy machine a shot can take minutes
  console.log(k);
}
await browser.close(); server.close();
