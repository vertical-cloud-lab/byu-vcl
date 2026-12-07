// Dumps PR 441's true-scale CB154 scene (docs/lab-tour/scene) as plain meshes, so the PyVista
// pipeline (and Blender, in stage 2) can draw the same room.
//
//   node export_cb154.mjs <path to docs/lab-tour> <out.json>
//
// The scene is built by its own main.js in headless Chrome, exactly as `node render.mjs` builds it.
// Nothing in docs/lab-tour is edited: this script serves main.js with one line appended that hands
// the finished scene to the page, then walks it. Labels, callouts, titles and captions are HTML and
// SVG laid over the canvas, so none of them are in the scene and none are exported.
//
// Output: one JSON file.
//   meta    ROOM, ENCLOSURE, STATIONS and PROPS from lab.js (metres; plan x right, plan y down the page)
//   meshes  [{tag, mat, material:{...}, v: base64 Float32 xyz (world), f: base64 Uint32 triangles}]
// World axes are three.js's: X = plan x, Z = plan y, Y up.
// Tags: room, room:closetRoof, wall:<i>:full, wall:<i>:curb, wall:<i>:door:<j>, enclosure:side:<i>,
//       enclosure:roof, station:<id>, prop:<i>:<kind>.
// Env: CHROME (default /usr/bin/google-chrome).
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';

const [root, out] = process.argv.slice(2);
if (!root || !out) { console.error('usage: node export_cb154.mjs <docs/lab-tour> <out.json>'); process.exit(2); }
const ROOT = path.resolve(root);
const { chromium } = await import(path.join(ROOT, 'node_modules/playwright-core/index.mjs'));
const CHROME = process.env.CHROME || '/usr/bin/google-chrome';

const HOOK = '\n;window.__CB154__ = { scene, THREE, MD, ROOM, ENCLOSURE, STATIONS, PROPS, WALLS, ENC_PANELS };\n';
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png' };
const server = http.createServer((req, res) => {
  const p = path.normalize(decodeURIComponent(req.url.split('?')[0]));
  const f = path.join(ROOT, p);
  if (!f.startsWith(ROOT)) { res.writeHead(403); res.end(); return; }
  fs.readFile(f, (e, d) => {
    if (e) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' });
    res.end(p === '/scene/main.js' ? Buffer.concat([d, Buffer.from(HOOK)]) : d);
  });
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));

const browser = await chromium.launch({
  executablePath: CHROME,
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
});
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
page.on('pageerror', (e) => console.error('pageerror:', e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/scene/index.html?mode=overview`);
await page.waitForFunction(() => window.LAB && window.LAB.ready === true && window.__CB154__, null, { timeout: 120000 });

const dump = await page.evaluate(() => {
  const { scene, THREE, MD, ROOM, ENCLOSURE, STATIONS, PROPS, WALLS, ENC_PANELS } = window.__CB154__;
  const b64 = (typed) => {
    const u8 = new Uint8Array(typed.buffer, typed.byteOffset, typed.byteLength);
    let s = '';
    for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
    return btoa(s);
  };
  // ---- tag every object by what it belongs to
  const tagOf = new Map();
  const tag = (obj, t) => { if (obj) obj.traverse((o) => { if (!tagOf.has(o)) tagOf.set(o, t); }); };
  const DOOR = MD.mat('door');
  WALLS.forEach((w, i) => {
    let j = 0;
    if (w.full) w.full.traverse((o) => {
      if (o.isMesh && Array.isArray(o.material) && o.material[0] === DOOR) tagOf.set(o, `wall:${i}:door:${j++}`);
    });
    tag(w.full, `wall:${i}:full`);
    tag(w.curb, `wall:${i}:curb`);
  });
  ENC_PANELS.forEach((p, i) => tag(p.g, `enclosure:side:${i}`));
  if (ENCLOSURE && ENCLOSURE.roofMesh) tag(ENCLOSURE.roofMesh.parent, 'enclosure:roof');
  STATIONS.forEach((s) => tag(s.obj, `station:${s.id}`));
  PROPS.forEach((p, i) => tag(p.obj, `prop:${i}:${p.kind}`));
  scene.traverse((o) => { if (o.userData && o.userData.blocked) tagOf.set(o, 'room:closetRoof'); });

  // ---- name the shared materials (MD.mat caches one instance per name)
  const NAMES = ['floor', 'wall', 'wallTop', 'door', 'doorFrame', 'steel', 'steelDark', 'panel', 'panelEdge', 'strip', 'blue',
    'white', 'offwhite', 'grey', 'greyDark', 'black', 'screen', 'glass', 'tinted', 'plywood', 'cardboard', 'wood', 'rubber', 'red',
    'yellow', 'green', 'pcb', 'brass', 'cylinder', 'bluePlate', 'acrylic', 'cone', 'cabinetGrey', 'counter', 'laminate', 'orange',
    'counterBlack', 'woodCab', 'woodLight', 'boardWhite', 'pvc', 'roof', 'canvas', 'canvasSolid', 'woodDesk', 'pink', 'beige',
    'ledLight', 'galv'];
  const known = new Map();
  const before = new Set();
  scene.traverse((o) => { if (o.isMesh) for (const m of [].concat(o.material)) before.add(m); });
  for (const n of NAMES) { const m = MD.mat(n); if (before.has(m)) known.set(m, n); }
  const matInfo = (m) => ({
    name: known.get(m) || `anon-${m.uuid.slice(0, 8)}`,
    color: '#' + m.color.getHexString(),            // sRGB
    roughness: m.roughness ?? 0.6, metalness: m.metalness ?? 0,
    opacity: m.transparent ? m.opacity : 1,
    emissive: m.emissive ? '#' + m.emissive.getHexString() : '#000000',
    emissiveIntensity: m.emissive ? (m.emissiveIntensity ?? 0) : 0,
    doubleSided: m.side === THREE.DoubleSide,
  });

  // ---- collect triangles in world space, grouped by (tag, material)
  scene.updateMatrixWorld(true);
  const groups = new Map();
  const v = new THREE.Vector3();
  let skipped = 0;
  scene.traverse((o) => {
    if (!o.isMesh) return;                                   // floor grid and other lines are not exported
    const mats = [].concat(o.material);
    if (mats.every((m) => !m.isMeshStandardMaterial)) { skipped++; return; }   // plan/tour overlay helpers
    const g = o.geometry, pos = g.attributes.position;
    const idx = g.index ? g.index.array : null;
    const nTri = (idx ? idx.length : pos.count) / 3;
    const ranges = Array.isArray(o.material) && g.groups.length
      ? g.groups.map((r) => ({ start: r.start, count: r.count, m: o.material[r.materialIndex] }))
      : [{ start: 0, count: nTri * 3, m: mats[0] }];
    const t = tagOf.get(o) || 'room';
    for (const r of ranges) {
      if (!r.m || !r.m.isMeshStandardMaterial) continue;
      const info = matInfo(r.m);
      const key = t + '|' + info.name;
      let G = groups.get(key);
      if (!G) { G = { tag: t, mat: info.name, material: info, v: [], f: [] }; groups.set(key, G); }
      const base = G.v.length / 3, remap = new Map();
      for (let k = r.start; k < r.start + r.count; k++) {
        const vi = idx ? idx[k] : k;
        let ni = remap.get(vi);
        if (ni === undefined) {
          v.fromBufferAttribute(pos, vi).applyMatrix4(o.matrixWorld);
          ni = base + remap.size; remap.set(vi, ni);
          G.v.push(v.x, v.y, v.z);
        }
        G.f.push(ni);
      }
    }
  });
  const meshes = [...groups.values()].map((G) => ({
    tag: G.tag, mat: G.mat, material: G.material, nv: G.v.length / 3, nf: G.f.length / 3,
    v: b64(new Float32Array(G.v)), f: b64(new Uint32Array(G.f)),
  }));

  // ---- lab.js data, plain
  const plain = (o) => JSON.parse(JSON.stringify(o, (k, val) => (k === 'obj' || k === 'mesh' || k === 'roofMesh' || k === 'box' || k === 'center' || k === 'anchor' ? undefined : val)));
  const stations = STATIONS.map((s) => ({
    ...plain(s),
    box: s.box ? { min: s.box.min.toArray(), max: s.box.max.toArray() } : null,
  }));
  return { meta: { room: plain(ROOM), enclosure: plain(ENCLOSURE), stations, props: plain(PROPS) }, meshes, skipped };
});
await browser.close();
server.close();

fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
fs.writeFileSync(out, JSON.stringify({ source: 'byu-vcl PR 441, docs/lab-tour/scene', axes: 'three.js: X = plan x, Z = plan y, Y up; metres', ...dump }));
const tris = dump.meshes.reduce((a, m) => a + m.nf, 0);
console.log(`${out}: ${dump.meshes.length} mesh groups, ${tris} triangles, ${dump.meta.stations.length} stations, ${dump.meta.props.length} props, ${dump.skipped} overlay meshes skipped`);
