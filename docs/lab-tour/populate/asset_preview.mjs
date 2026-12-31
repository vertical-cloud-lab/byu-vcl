// Screenshot ../scene/asset_preview.html: node populate/asset_preview.mjs <query string> <out.png>
//   e.g. node populate/asset_preview.mjs "m=assets_furniture.js&cols=6" /tmp/furn.png
import { chromium } from 'playwright-core';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [qs = '', out = '/tmp/preview.png'] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary' };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, path.normalize(decodeURIComponent(req.url.split('?')[0])));
  if (!f.startsWith(ROOT)) { res.writeHead(403); res.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); res.end(d); });
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const q = new URLSearchParams(qs);
const page = await browser.newPage({ viewport: { width: Number(q.get('w') || 1920), height: Number(q.get('h') || 1080) } });
page.on('pageerror', (e) => console.error('pageerror:', e.message));
page.on('console', (m) => console.log(`[${m.type()}]`, m.text()));
await page.goto(`http://127.0.0.1:${server.address().port}/scene/asset_preview.html?${qs}`);
await page.waitForFunction(() => window.READY === true, null, { timeout: 300000 });
await page.screenshot({ path: out });
console.log(out);
await browser.close(); server.close();
