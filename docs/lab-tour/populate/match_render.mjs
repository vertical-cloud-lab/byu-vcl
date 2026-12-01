// Render the populated model from exact camera poses: node populate/match_render.mjs poses.json out_prefix
import { chromium } from 'playwright-core';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [posesFile, prefix] = process.argv.slice(2);
const poses = JSON.parse(fs.readFileSync(posesFile, 'utf8'));
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary' };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, path.normalize(decodeURIComponent(req.url.split('?')[0])));
  fs.readFile(f, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); res.end(d); });
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
p.on('pageerror', (e) => console.error('pageerror:', e.message));
await p.goto(`http://127.0.0.1:${server.address().port}/scene/populate.html?mode=full`);
await p.waitForFunction(() => window.READY === true, null, { timeout: 300000 });
for (const [k, v] of poses.entries()) {
  await p.evaluate((q) => window.LAB.viewM(q.pos, q.cols, q.fov), v);
  await p.screenshot({ path: `${prefix}${k}.png` });
}
await browser.close(); server.close();
