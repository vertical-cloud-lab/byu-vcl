// Contact sheet of the populate animation at a few times: node populate/preview.mjs out.png [n=12]
import { chromium } from 'playwright-core';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [out, n = '12'] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary' };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, path.normalize(decodeURIComponent(req.url.split('?')[0])));
  fs.readFile(f, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); res.end(d); });
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
p.on('pageerror', (e) => console.error('pageerror:', e.message));
await p.goto(`http://127.0.0.1:${server.address().port}/scene/populate.html?mode=populate`);
await p.waitForFunction(() => window.LAB && window.LAB.ready === true, null, { timeout: 300000 });
const info = await p.evaluate(() => ({ d: window.LAB.duration, g: window.LAB.groups, n: window.LAB.items }));
console.log(JSON.stringify(info));
const files = [];
for (let k = 0; k < +n; k++) {
  const t = (k + 0.5) * info.d / +n;
  await p.evaluate((tt) => window.LAB.frame(tt), t);
  const f = `/tmp/work/prev_${k}.png`;
  await p.screenshot({ path: f }); files.push(f);
}
await browser.close(); server.close();
const cols = 4, rows = Math.ceil(files.length / cols);
execFileSync('python3', ['-c', `
from PIL import Image
fs=${JSON.stringify(files)}
s=Image.new('RGB',(480*${cols},270*${rows}))
for k,f in enumerate(fs): s.paste(Image.open(f).resize((480,270)),((k%${cols})*480,(k//${cols})*270))
s.save('${out}',quality=85)`]);
console.log(out);
