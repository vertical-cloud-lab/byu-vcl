// The safety signs placed in PR #441's model of CB154 (issue #434), with the supplies they need beside them.
//
//   LABTOUR=/tmp/labtour/docs/lab-tour node SOP/signs/cb154/render.mjs [out_dir]
//
// LABTOUR is docs/lab-tour from PR #441's branch at 97a1dc3, set up the way its README says:
//   git archive 97a1dc3 docs/lab-tour | tar -x -C /tmp/labtour
//   cd /tmp/labtour/docs/lab-tour && npm ci && pip install cascadio trimesh pyyaml numpy scipy && python3 populate/build_assets.py
// Nothing in that folder is changed: the server below adds one line to scene/populate.js as it serves it, so that
// this script can reach the scene, and serves the signs' own previews from ../previews/ under /signs/.
// Positions are plan metres as in lab.js: x right from the page-left wall, y down from the page-top wall
// (three.js X = x, Y = up, Z = y). The placements and the reasons for them are in README.md next to this file.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(process.env.LABTOUR || '/tmp/labtour/docs/lab-tour');
const SIGNS = path.resolve(HERE, '..', 'previews');
const OUT = path.resolve(process.argv[2] || HERE);
const require = createRequire(path.join(ROOT, 'package.json'));
const { chromium } = require('playwright-core');   // LABTOUR's own copy, from its npm ci
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg' };
const HOOK = 'window.__X = { THREE, scene, camera, draw, ITEMS, W, H };\nwindow.READY = true;';

const server = http.createServer((req, res) => {
  const url = decodeURIComponent(req.url.split('?')[0]);
  const base = url.startsWith('/signs/') ? SIGNS : ROOT;
  const f = path.join(base, path.normalize(url.startsWith('/signs/') ? url.slice(7) : url));
  if (!f.startsWith(base)) { res.writeHead(403); res.end(); return; }
  fs.readFile(f, (e, d) => {
    if (e) { res.writeHead(404); res.end(); return; }
    if (url === '/scene/populate.js') {
      const s = d.toString();
      if (!s.includes('window.READY = true;')) throw new Error('populate.js has changed: no "window.READY = true;" to hook');
      d = Buffer.from(s.replace('window.READY = true;', HOOK));
    }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' });
    res.end(d);
  });
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const PORT = server.address().port;

// ---------------------------------------------------------------------------------------------- what goes where
const IN = 0.0254;
const SIGN = { w: 8.5 * IN, h: 5.5 * IN, pouch: [8.75 * IN, 5.75 * IN] };   // the sign, and its half-letter pouch
const EYE = 1.52;   // centre of each sign: 60 in, eye level for most adults standing
const ENC = { x1: 5.2, y1: 10.3 * 0.3048, t: 0.05 };   // lab.js: the enclosure is x 0-5.2, y 0-3.14, sheet 0.05 thick
const OUTZ = ENC.y1 + ENC.t + 0.004, INZ = ENC.y1 - 0.004;   // island-side face, outside and inside
const OUTX = ENC.x1 + ENC.t + 0.004, INX = ENC.x1 - 0.004;   // sink-side face
// [id, sign, x, y, facing (plan direction the sign faces), centre height]
const PLACED = [
  ['G1', 'gloves', 3.31, OUTZ, [0, 1], EYE],     // outside the island-side strip door, on the panel left of it
  ['I1', 'ipa-wipe', 3.31, INZ, [0, -1], EYE],   // the same panel's inside face: seen on the way out
  ['G2', 'gloves', OUTX, 2.69, [1, 0], EYE],     // outside the sink-side strip door, on the panel toward the corner
  ['I2', 'ipa-wipe', INX, 2.69, [-1, 0], EYE],   // its inside face
  ['R1', 'respirator-powder', null, null, [1, 0], EYE], // on the powder cabinet's doors (filled in from its box below)
  ['R2', 'respirator-powder', 2.71, INZ, [0, -1], 1.62],// on the face behind the prep table, above the doser and balance
  ['R3', 'respirator-atomizer', 2.6, 0.004, [0, 1], EYE],  // the full-face sign, on the block wall just left of the rePowder
];

const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });

const Q = process.env.QS ?? 'ao=0';   // ambient occlusion off, as populate/README.md allows; QS='' keeps it
async function open(mode) {
  const pg = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  pg.on('pageerror', (e) => { console.error('pageerror:', e.message); process.exit(1); });   // e.g. a missing GLB: fail now, not at the timeout
  pg.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.error(`${m.type()}:`, m.text()); });
  await pg.goto(`http://127.0.0.1:${PORT}/scene/populate.html?mode=${mode}&${Q}`);
  await pg.waitForFunction(() => window.READY === true, null, { timeout: 1500000 });
  return pg;
}
const t0 = Date.now();
const p = await open('full');
console.log(`scene ready in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
const boxes = await p.evaluate(() => window.BOXES());
if (process.env.BOXES) fs.writeFileSync(process.env.BOXES, JSON.stringify(boxes));
// R1 goes on the powder cabinet's doors: the face of its box that looks into the enclosure (+x)
const cab = boxes.find((b) => /powder storage cabinet/i.test(b.name)).box;
const r1 = PLACED.find((s) => s[0] === 'R1');
r1[2] = cab[1][0] + 0.004; r1[3] = (cab[0][2] + cab[1][2]) / 2;

// supplies: [label, x, y, elev, w, h, d, colour, facing] boxes on or by the walls
const SUPPLIES = [
  ['glove dispenser', 3.31, OUTZ + 0.055, 1.2, 0.27, 0.14, 0.11, '#2563eb', [0, 1]],
  ['respirator and goggle storage', 2.98, OUTZ + 0.08, 1.12, 0.3, 0.3, 0.16, '#7c3aed', [0, 1]],
  ['IPA wipes shelf', 3.31, INZ - 0.07, 1.05, 0.3, 0.2, 0.14, '#ea580c', [0, -1]],
  ['glove dispenser', OUTX + 0.055, 2.69, 1.2, 0.27, 0.14, 0.11, '#2563eb', [1, 0]],
  ['IPA wipes shelf', INX - 0.07, 2.69, 1.05, 0.3, 0.2, 0.14, '#ea580c', [-1, 0]],
];
const CANS = [['used-wipe can', 3.3, 2.93], ['used-wipe can', 4.98, 2.5]];   // self-closing metal cans on the floor, inside

await p.evaluate(async ({ PLACED, SIGN, SUPPLIES, CANS }) => {
  const { THREE, scene } = window.__X;
  const tl = new THREE.TextureLoader();
  const load = (u) => new Promise((ok, no) => tl.load(u, ok, undefined, no));
  const yaw = ([nx, ny]) => Math.atan2(nx, ny);   // plane's +z normal turned to face plan direction (nx, ny)
  for (const [id, name, x, y, f, hc] of PLACED) {
    const tex = await load(`/signs/${name}.png`);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    const g = new THREE.Group();
    const pouch = new THREE.Mesh(new THREE.BoxGeometry(SIGN.pouch[0], SIGN.pouch[1], 0.002), new THREE.MeshStandardMaterial({ color: 0xf5f5f0, roughness: 0.25 }));
    const face = new THREE.Mesh(new THREE.PlaneGeometry(SIGN.w, SIGN.h), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.3, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: 0.35 }));
    face.position.z = 0.0012;
    g.add(pouch, face);
    g.position.set(x, hc, y); g.rotation.y = yaw(f);
    g.userData.sign = id;
    scene.add(g);
  }
  for (const [label, x, y, e, w, h, d, c, f] of SUPPLIES) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshStandardMaterial({ color: c, roughness: 0.6 }));
    m.position.set(x, e, y); m.rotation.y = Math.atan2(f[0], f[1]);
    scene.add(m);
  }
  for (const [label, x, y] of CANS) {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.42, 24), new THREE.MeshStandardMaterial({ color: 0xc81e1e, metalness: 0.4, roughness: 0.4 }));
    m.position.set(x, 0.21, y); scene.add(m);
  }
}, { PLACED, SIGN, SUPPLIES, CANS });

const VIEWS = [
  ['door_island', [3.95, 1.62, 5.35], [3.55, 1.3, 3.15], 52],
  ['door_sink', [6.95, 1.62, 3.75], [5.25, 1.3, 2.05], 55],
  ['inside', [4.35, 1.68, 1.15], [1.4, 1.25, 2.55], 62],
  ['inside_atomizer', [1.25, 1.65, 2.05], [4.3, 1.3, 1.05], 70],
];
fs.mkdirSync(OUT, { recursive: true });
for (const [name, cam, at, fov] of VIEWS) {
  await p.evaluate(([c, a, f]) => window.LAB.view(c, a, f), [cam, at, fov]);
  const file = path.join(OUT, `view_${name}.png`);
  await p.screenshot({ path: file });
  console.log(file);
}
await browser.close();
server.close();
