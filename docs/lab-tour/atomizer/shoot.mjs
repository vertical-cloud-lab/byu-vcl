// Stills of the labelled scene (scene/index.html, main.js) from given views, for the atomizer station's before/after:
//   node atomizer/shoot.mjs "mode=overview&cam=5.6,3.4,3.9&look=3.55,0.6,1.05&fov=50&labels=0" out.png ["<query>" out2.png ...]
// Env BOXES=file.json also writes every object's world box (window.BOXES) from the first view, for overlap checks.
import { chromium } from 'playwright-core';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
if (args.length < 2 || args.length % 2) { console.error('usage: node atomizer/shoot.mjs "<query>" out.png [...]'); process.exit(2); }
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg' };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, path.normalize(decodeURIComponent(req.url.split('?')[0])));
  if (!f.startsWith(ROOT)) { res.writeHead(403); res.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); res.end(d); });
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome',
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--font-render-hinting=none'] });
for (let i = 0; i < args.length; i += 2) {
  const [qs, out] = [args[i], args[i + 1]];
  const p = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  p.on('pageerror', (e) => console.error('pageerror:', e.message));
  p.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.error(m.type() + ':', m.text()); });
  const t0 = Date.now();
  await p.goto(`http://127.0.0.1:${server.address().port}/scene/index.html?${qs}`);
  await p.waitForFunction(() => window.LAB && window.LAB.ready === true, null, { timeout: 600000 });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: out, timeout: 0 });
  if (i === 0 && process.env.BOXES) fs.writeFileSync(process.env.BOXES, JSON.stringify(await p.evaluate(() => window.BOXES())));
  console.log(`${((Date.now() - t0) / 1000).toFixed(1)} s ->`, out);
  await p.close();
}
await browser.close(); server.close();
