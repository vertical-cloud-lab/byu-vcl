// Several stills of the finished room in one browser session:
//   node populate/views.mjs out_prefix "x,y,z|x,y,z|fov" "x,y,z|x,y,z|fov" ...   (camera | target | fov, plan metres: X = x, Y = up, Z = y)
import { chromium } from 'playwright-core';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [prefix, ...views] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary' };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, path.normalize(decodeURIComponent(req.url.split('?')[0])));
  if (!f.startsWith(ROOT)) { res.writeHead(403); res.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); res.end(d); });
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
p.on('pageerror', (e) => console.error('pageerror:', e.message));
p.on('console', (m) => { if (m.type() === 'error') console.error('console:', m.text()); });
await p.goto(`http://127.0.0.1:${server.address().port}/scene/populate.html?mode=full`);
await p.waitForFunction(() => window.READY === true, null, { timeout: 300000 });
for (const [k, v] of views.entries()) {
  const [cam, at, fov] = v.split('|');
  await p.evaluate(([c, a, f]) => window.LAB.view(c, a, f), [cam.split(',').map(Number), at.split(',').map(Number), +(fov || 50)]);
  await p.screenshot({ path: `${prefix}${k}.png` });
  console.log(`${prefix}${k}.png`);
}
await browser.close(); server.close();
