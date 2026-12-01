// Screenshot any page under docs/lab-tour with headless Chrome:
//   node populate/shoot.mjs <page path, e.g. populate/gallery.html?list=a,b> <out.png> [width] [height]
// The page sets window.READY = true when it has drawn.
import { chromium } from 'playwright-core';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [page, out, w = '1600', h = '1000'] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary', '.bin': 'application/octet-stream' };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, path.normalize(decodeURIComponent(req.url.split('?')[0])));
  if (!f.startsWith(ROOT)) { res.writeHead(403); res.end(); return; }
  fs.readFile(f, (e, d) => {
    if (e) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' });
    res.end(d);
  });
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome',
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await browser.newPage({ viewport: { width: +w, height: +h } });
p.on('pageerror', (e) => console.error('pageerror:', e.message));
p.on('console', (m) => { if (m.type() === 'error') console.error('console:', m.text()); });
await p.goto(`http://127.0.0.1:${server.address().port}/${page}`);
await p.waitForFunction(() => window.READY === true, null, { timeout: 300000 });
await p.screenshot({ path: out });
await browser.close();
server.close();
console.log(out);
