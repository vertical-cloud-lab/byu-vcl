// Furniture and room objects of CB154, modelled from the walk frames (/tmp/work/out/images, see inventory.json `ev`):
// chairs and stools, desks and benches, cabinets, bins, cases, coats and the desk electronics. Merged over the
// builders of models.js and assets.js, so every builder takes the opts of the one it replaces and ignores unknown ones.
// Same conventions: metres, Y up, origin at the centre of the footprint on whatever it stands on, front toward +Z.
// Materials and canvas textures are shared at module level (keyed by their parameters); grey canvas maps are linear
// multipliers whose mean the material divides back out, so a measured colour stays the measured colour.
// Everything is deterministic: per-object variation comes from a PRNG seeded with the builder's name and opts.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { mat as modelMat } from './models.js';

const PI = Math.PI, TAU = 2 * Math.PI;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;

// ------------------------------------------------------------------ deterministic randomness and noise
function hashStr(s) { let h = 2166136261 >>> 0; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } return h >>> 0; }
function rng(seed) {
  let a = (typeof seed === 'number' ? seed : hashStr(String(seed))) >>> 0;
  return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const seeded = (kind, opts) => rng(kind + ':' + JSON.stringify(opts || {}));
// value noise on a periodic px × py lattice (wraps at x = px, y = py), so textures tile without seams
function pnoise(seed, px, py) {
  const r = rng(seed), L = new Float32Array(px * py);
  for (let i = 0; i < L.length; i++) L[i] = r();
  return (x, y) => {
    const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi;
    const x0 = ((xi % px) + px) % px, y0 = ((yi % py) + py) % py, x1 = (x0 + 1) % px, y1 = (y0 + 1) % py;
    const sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
    const a = L[y0 * px + x0], b = L[y0 * px + x1], c = L[y1 * px + x0], d = L[y1 * px + x1];
    return a + (b - a) * sx + (c - a) * sy + (a - b - c + d) * sx * sy;
  };
}
const anoise = (seed, n) => { const f = pnoise(seed, n, 1); return (t) => f(t * n, 0); };   // periodic in t (period 1)

// ------------------------------------------------------------------ canvas textures (≤ 512 px, cached)
const TEX = new Map();
// painted per pixel: fn(u, v, x, y) -> grey (a linear multiplier) or [r, g, b] (sRGB)
function ptex(key, W, H, fn, srgb = false) {
  if (TEX.has(key)) return TEX.get(key);
  let t = null;
  if (typeof document !== 'undefined') {
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    const ctx = cv.getContext('2d'), img = ctx.createImageData(W, H), D = img.data;
    let sum = 0;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const v = fn(x / W, y / H, x, y), i = (y * W + x) * 4;
      if (typeof v === 'number') { const c = clamp(v, 0, 1); sum += c; D[i] = D[i + 1] = D[i + 2] = Math.round(c * 255); }
      else { D[i] = Math.round(clamp(v[0], 0, 1) * 255); D[i + 1] = Math.round(clamp(v[1], 0, 1) * 255); D[i + 2] = Math.round(clamp(v[2], 0, 1) * 255); }
      D[i + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
    t = new THREE.CanvasTexture(cv);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    t.anisotropy = 4;
    t.userData.avg = srgb ? 0 : sum / (W * H);
  }
  TEX.set(key, t);
  return t;
}
// drawn with the 2-D canvas API
function dtex(key, W, H, paint, srgb = false) {
  if (TEX.has(key)) return TEX.get(key);
  let t = null;
  if (typeof document !== 'undefined') {
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    const ctx = cv.getContext('2d');
    paint(ctx, W, H);
    t = new THREE.CanvasTexture(cv);
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    t.anisotropy = 4;
    if (!srgb) { const d = ctx.getImageData(0, 0, W, H).data; let s = 0; for (let i = 0; i < d.length; i += 4) s += d[i]; t.userData.avg = s / (d.length / 4) / 255; }
  }
  TEX.set(key, t);
  return t;
}
// wood grain, along u. One tile is WOOD_U m along the grain and WOOD_V m across it.
const WOOD_U = 1.2, WOOD_V = 0.3;
const WOODS = {
  oak: { rings: 7, warp: 2.4, dark: 0.24, streak: 0.12, pores: 0.06 },
  pine: { rings: 5, warp: 1.5, dark: 0.26, streak: 0.06, pores: 0.0 },
  walnut: { rings: 9, warp: 2.0, dark: 0.3, streak: 0.14, pores: 0.05 },
  birch: { rings: 10, warp: 1.2, dark: 0.07, streak: 0.06, pores: 0.0 },
};
function woodTex(kind = 'oak') {
  const P = WOODS[kind] || WOODS.oak, s = hashStr('wood' + kind);
  const nw = pnoise(s, 4, 3), nf = pnoise(s + 1, 8, 40), ns = pnoise(s + 2, 6, 96), nk = pnoise(s + 3, 3, 2), np = pnoise(s + 4, 128, 64);
  return ptex('wood:' + kind, 512, 128, (u, v) => {
    const t = v * P.rings + nw(u * 4, v * 3) * P.warp + nf(u * 8, v * 40) * 0.12;
    const f = t - Math.floor(t);
    const late = Math.pow(f, 5) + 0.35 * Math.pow(f, 2);
    return 1.0 - P.dark * late - P.streak * ns(u * 6, v * 96) - 0.05 * nk(u * 3, v * 2) - P.pores * (np(u * 128, v * 64) > 0.78 ? 1 : 0);
  });
}
// upholstery: 'weave' (task-chair fabric), 'rib' (vertical ribs, the purple chair), 'mesh' (mesh backs), 'twill' (coats), 'nylon' (bags)
function fabricTex(kind = 'weave') {
  const s = hashStr('fab' + kind), nm = pnoise(s, 4, 4), nh = pnoise(s + 1, 32, 32);
  return ptex('fab:' + kind, 128, 128, (u, v, x, y) => {
    const mott = 0.06 * (nm(u * 4, v * 4) - 0.5), heather = 0.1 * (nh(u * 32, v * 32) - 0.5);
    if (kind === 'rib') return 0.74 + 0.22 * Math.pow(0.5 + 0.5 * Math.cos(TAU * x / 4), 0.8) + mott + heather;
    if (kind === 'mesh') { const a = (x + y) % 8, b = (((x - y) % 8) + 8) % 8; return (a < 2 || b < 2) ? 0.95 + heather * 0.4 : 0.22 + heather * 0.3; }
    if (kind === 'twill') return 0.86 + 0.08 * (0.5 + 0.5 * Math.sin(TAU * (x + y) / 4)) + mott + heather * 0.5;
    if (kind === 'nylon') { const c = ((x >> 1) + (y >> 1)) & 1; return 0.86 + 0.06 * c + mott * 1.5 + heather * 0.6; }
    const cell = ((x >> 2) + (y >> 2)) & 1;
    const th = cell ? 0.5 + 0.5 * Math.sin(TAU * (y + 0.5) / 4) : 0.5 + 0.5 * Math.sin(TAU * (x + 0.5) / 4);
    return 0.8 + 0.14 * th + mott + heather;
  });
}
// fine surface grain: 'plastic', 'epoxy' (black lab tops), 'foil' (IKEA-style paper foil), 'bag' (liner wrinkles, along v)
function grainTex(kind = 'plastic') {
  const s = hashStr('grain' + kind), n1 = pnoise(s, 8, 8), n2 = pnoise(s + 1, 64, 64), n3 = pnoise(s + 2, 16, 16), nb = pnoise(s + 3, 24, 3);
  return ptex('grain:' + kind, 256, 256, (u, v) => {
    const a = n1(u * 8, v * 8), b = n2(u * 64, v * 64), c = n3(u * 16, v * 16);
    if (kind === 'epoxy') return 0.84 + 0.1 * a + 0.05 * c + (b > 0.9 ? 0.07 : 0);
    if (kind === 'foil') return 0.95 + 0.03 * c + 0.02 * b;
    if (kind === 'bag') return 0.35 + 0.65 * Math.pow(nb(u * 24, v * 3), 1.6) + 0.1 * (c - 0.5);
    if (kind === 'rubber') return 0.85 + 0.1 * b + 0.05 * a;
    return 0.93 + 0.05 * b + 0.03 * a;
  });
}
// round perforations (PC grilles), 2 × 2 holes per tile
const perfTex = () => ptex('perf', 32, 32, (u, v) => (Math.hypot(((u * 2) % 1) - 0.5, ((v * 2) % 1) - 0.5) < 0.3 ? 0.1 : 1));
// anti-fatigue mat bubbles, 4 × 4 per tile
const bubbleTex = () => ptex('bubble', 64, 64, (u, v) => { const r = Math.hypot(((u * 4) % 1) - 0.5, ((v * 4) % 1) - 0.5); return r < 0.32 ? 1 - r * 0.7 : 0.7; });
// cable-ramp treads: ridges across the length
const treadTex = () => ptex('tread', 64, 16, (u, v, x) => ((x % 8) < 3 ? 1 : 0.6));
// keyboard key field (rows run along u; the top of the canvas is the back of the keyboard)
const keysTex = () => dtex('keys', 512, 160, (ctx, W, H) => {
  ctx.fillStyle = 'rgb(48,48,48)'; ctx.fillRect(0, 0, W, H);
  const rows = [[15, 1], [14, 1], [13.5, 1.5], [12.5, 2.25], [11.5, 2.75], [8, 1.25]];
  const U = W / 15.5, Hr = H / 6.2;
  rows.forEach(([n, wide], r) => {
    let x = U * 0.15;
    for (let k = 0; k < Math.ceil(n); k++) {
      let kw = U;
      if (r === 5 && k === 3) kw = U * 5.6; else if ((k === 0 || k === Math.ceil(n) - 1) && wide > 1) kw = U * wide;
      if (x + kw > W - 2) break;
      ctx.fillStyle = 'rgb(150,150,150)'; ctx.fillRect(x + 2, r * Hr + Hr * 0.12 + 2, kw - 4, Hr * 0.8 - 2);
      ctx.fillStyle = 'rgb(175,175,175)'; ctx.fillRect(x + 4, r * Hr + Hr * 0.12 + 4, kw - 8, Hr * 0.8 - 7);
      if (kw < U * 2) { ctx.fillStyle = 'rgb(255,255,255)'; ctx.fillRect(x + 7, r * Hr + Hr * 0.2 + 5, 3, 3); }
      x += kw;
    }
  });
});
// a dim desktop for laptop screens (sRGB, also the emissive map)
const desktopTex = () => dtex('desktop', 256, 160, (ctx, W, H) => {
  const gr = ctx.createLinearGradient(0, 0, W, H); gr.addColorStop(0, '#1c3550'); gr.addColorStop(1, '#0d1a2a');
  ctx.fillStyle = gr; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = '#d9dee4'; ctx.fillRect(40, 26, 150, 96);
  ctx.fillStyle = '#2f6fbf'; ctx.fillRect(40, 26, 150, 10);
  ctx.fillStyle = '#9aa3ad'; for (let i = 0; i < 6; i++) ctx.fillRect(50, 46 + i * 11, 60 + ((i * 37) % 70), 4);
  ctx.fillStyle = '#0b1320'; ctx.fillRect(0, H - 12, W, 12);
}, true);

// ------------------------------------------------------------------ materials
const MATS = new Map();
// the base colours of models.js materials that are textured: their .color is white, the texture carries the colour
const TEXTURED_COLOR = { counterBlack: '#2b2f35', woodCab: '#a8692e', woodLight: '#c89a62', oak: '#a8692e', plywood: '#d2b48c' };
function toColor(c) {
  if (c && c.isColor) return c.clone();
  if (typeof c === 'number') return new THREE.Color(c);
  if (typeof c === 'string') {
    if (c[0] === '#' || c.startsWith('rgb') || c.startsWith('hsl')) return new THREE.Color(c);
    if (TEXTURED_COLOR[c]) return new THREE.Color(TEXTURED_COLOR[c]);
    const m = modelMat(c);   // a models.js material name ('greyDark', ...)
    if (m && m.color && !m.map && m.color.getHex() !== 0xff00ff) return m.color.clone();
    return new THREE.Color(c);
  }
  return new THREE.Color(0x888888);
}
function pbr(color, { rough = 0.6, metal = 0, map = null, rmap = false, bump = 0, emissive = null, ei = 1, emap = null, env = 1 } = {}) {
  const key = [toColor(color).getHexString(), rough, metal, map ? map.uuid : '-', rmap, bump, emissive, ei, emap ? emap.uuid : '-', env].join('|');
  if (MATS.has(key)) return MATS.get(key);
  const c = toColor(color);
  if (map && map.userData.avg) c.multiplyScalar(1 / map.userData.avg);
  const m = new THREE.MeshStandardMaterial({ color: c, roughness: rough, metalness: metal });
  if (map) m.map = map;
  if (map && rmap) m.roughnessMap = map;
  if (map && bump) { m.bumpMap = map; m.bumpScale = bump; }
  if (emissive) { m.emissive = toColor(emissive); m.emissiveIntensity = ei; if (emap) m.emissiveMap = emap; }
  if (env !== 1) m.envMapIntensity = env;
  MATS.set(key, m);
  return m;
}
const MAT = {
  nylon: (c = '#1b1c1f') => pbr(c, { rough: 0.42, map: grainTex('plastic') }),
  plastic: (c, r = 0.5) => pbr(c, { rough: r, map: grainTex('plastic') }),
  chrome: () => pbr('#eceef1', { rough: 0.1, metal: 1 }),
  alu: () => pbr('#c3c8cd', { rough: 0.28, metal: 1 }),
  steel: (c = '#9aa1a9', r = 0.4, m = 0.6) => pbr(c, { rough: r, metal: m }),
  paint: (c, r = 0.42) => pbr(c, { rough: r, metal: 0.25, map: grainTex('plastic') }),
  rubber: (c = '#151619') => pbr(c, { rough: 0.85 }),
  fabric: (c, kind = 'weave') => pbr(c, { rough: 0.93, map: fabricTex(kind) }),
  vinyl: (c) => pbr(c, { rough: 0.36, map: grainTex('plastic') }),
  wood: (c, kind = 'oak', r = 0.5) => pbr(c, { rough: r, map: woodTex(kind) }),
  epoxy: (c) => pbr(c, { rough: 0.4, map: grainTex('epoxy') }),
  foil: (c, r = 0.42) => pbr(c, { rough: r, map: grainTex('foil') }),
  dark: () => pbr('#0b0c0e', { rough: 0.7 }),
  led: (c = '#bfe3ff') => pbr('#ffffff', { rough: 0.3, emissive: c, ei: 1.6 }),
};
// colour helpers
const hsl = (c) => toColor(c).getHSL({}, THREE.SRGBColorSpace);
const isWoody = (c) => { const h = hsl(c); return h.h > 0.04 && h.h < 0.16 && h.s > 0.22 && h.l > 0.25; };
const isLight = (c) => hsl(c).l > 0.6;
const shade = (c, k) => '#' + toColor(c).multiplyScalar(k).getHexString();
const isWoodName = (m) => typeof m === 'string' && /wood|ply|pine|oak|cab/i.test(m) && m[0] !== '#';

// ------------------------------------------------------------------ geometry helpers
function sh(m) { m.castShadow = true; m.receiveShadow = true; return m; }
function put(g, geo, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) {
  const mesh = sh(new THREE.Mesh(geo, m));
  mesh.position.set(x, y, z); mesh.rotation.set(rx, ry, rz);
  g.add(mesh);
  return mesh;
}
function rbox(w, h, d, r = 0, seg = 2) {
  if (r <= 0) return new THREE.BoxGeometry(w, h, d);
  return new RoundedBoxGeometry(w, h, d, seg, Math.max(1e-4, Math.min(r, w / 2 - 1e-4, h / 2 - 1e-4, d / 2 - 1e-4)));
}
// texture coordinates by box projection at true scale: u runs along `grain` wherever the face allows it
function projUV(geo, { su = 0.5, sv = su, grain = 'x' } = {}, R = null) {
  const p = geo.attributes.position, n = geo.attributes.normal, uv = geo.attributes.uv;
  const gi = 'xyz'.indexOf(grain), ou = R ? R() * 7.3 : 0, ov = R ? R() * 5.1 : 0;
  const c = [0, 0, 0];
  for (let i = 0; i < p.count; i++) {
    c[0] = p.getX(i); c[1] = p.getY(i); c[2] = p.getZ(i);
    const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i));
    const dom = ax >= ay && ax >= az ? 0 : ay >= az ? 1 : 2;
    const o = [0, 1, 2].filter((k) => k !== dom);
    const ua = gi !== dom ? gi : o[0], va = gi !== dom ? o.find((k) => k !== gi) : o[1];
    uv.setXY(i, c[ua] / su + ou, c[va] / sv + ov);
  }
  uv.needsUpdate = true;
  return geo;
}
const GRAIN = (grain) => ({ su: WOOD_U, sv: WOOD_V, grain });
// box from its bottom centre (as assets.js bx). o: r (edge radius), seg, uv (projection; false keeps 0..1 per face), R (PRNG for offsets)
function B(g, w, h, d, m, x = 0, y = 0, z = 0, o = {}) {
  const geo = rbox(w, h, d, o.r || 0, o.seg || (Math.max(w, h, d) < 0.08 ? 1 : 2));
  if (o.uv !== false) projUV(geo, o.uv || { su: 0.25, grain: 'x' }, o.R);
  return put(g, geo, m, x, y + h / 2, z, o.rx || 0, o.ry || 0, o.rz || 0);
}
function cyl(g, r, h, m, x = 0, y = 0, z = 0, seg = 16, rTop = null, o = {}) {
  const geo = new THREE.CylinderGeometry(rTop ?? r, r, h, seg, 1, !!o.open);
  if (o.rx || o.rz) { const mesh = put(g, geo, m, x, y, z, o.rx || 0, 0, o.rz || 0); return mesh; }
  return put(g, geo, m, x, y + h / 2, z);
}
function rod(g, a, b, r, m, seg = 8) {
  const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b);
  const mesh = sh(new THREE.Mesh(new THREE.CylinderGeometry(r, r, va.distanceTo(vb), seg), m));
  mesh.position.copy(va).add(vb).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), vb.clone().sub(va).normalize());
  g.add(mesh);
  return mesh;
}
// a square-section bar between two points (s × t section, t along `up` side)
function bar(g, a, b, s, t, m, o = {}) {
  const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b), L = va.distanceTo(vb);
  const geo = rbox(s, L, t, o.r || 0, 1);
  projUV(geo, o.uv || GRAIN('y'), o.R);
  const mesh = sh(new THREE.Mesh(geo, m));
  mesh.position.copy(va).add(vb).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), vb.clone().sub(va).normalize());
  if (o.spin) mesh.rotateY(o.spin);
  g.add(mesh);
  return mesh;
}
function tube(points, r, { seg = 24, rad = 8, closed = false, tension = 0.5 } = {}) {
  const c = new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(...p)), closed, 'catmullrom', tension);
  return new THREE.TubeGeometry(c, seg, r, rad, closed);
}
// deform a smooth geometry: weld it, move every vertex, recompute smooth normals (uv rebuilt by projUV afterwards)
function deform(geo, fn) {
  geo.deleteAttribute('normal'); geo.deleteAttribute('uv');
  const m = mergeVertices(geo, 1e-5);
  const p = m.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); fn(v); p.setXYZ(i, v.x, v.y, v.z); }
  m.computeVertexNormals();
  m.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(p.count * 2), 2));
  return m;
}
// A lathe around a rounded rectangle: a, b = half sizes in x and z, r = corner radius (a = b = r gives a circle).
// profile rows [o, y, sx = 1, sz = 1]: o offsets the outline outward, sx/sz scale the row (0 closes it to the axis).
// Go up the outside, over the rim and down the inside so the faces point out. deform(v3, t, j) may move vertices
// (t = position around, 0..1, periodic); then normals are recomputed.
function ring(a, b, r, profile, { cs = 4, deform: df = null } = {}) {
  r = Math.min(r, a, b);
  const pts = [];
  for (let c = 0; c < 4; c++) {
    const cx = (c === 0 || c === 3 ? 1 : -1) * (a - r), cz = (c < 2 ? 1 : -1) * (b - r);
    for (let k = 0; k <= cs; k++) { const th = (c + k / cs) * PI / 2; pts.push([cx, cz, Math.cos(th), Math.sin(th), th]); }
  }
  pts.push([pts[0][0], pts[0][1], pts[0][2], pts[0][3], TAU]);
  const N = pts.length, P = profile.length;
  const ul = [0];
  for (let i = 1; i < N; i++) { const p0 = pts[i - 1], p1 = pts[i]; ul.push(ul[i - 1] + Math.hypot(p1[0] + r * p1[2] - p0[0] - r * p0[2], p1[1] + r * p1[3] - p0[1] - r * p0[3])); }
  const vl = [0];
  for (let j = 1; j < P; j++) vl.push(vl[j - 1] + Math.hypot(profile[j][0] - profile[j - 1][0], profile[j][1] - profile[j - 1][1]));
  const pn = profile.map((p, j) => {
    let p0 = profile[Math.max(0, j - 1)], p1 = profile[Math.min(P - 1, j + 1)];
    let tr = p1[0] - p0[0], ty = p1[1] - p0[1];
    if (Math.abs(tr) + Math.abs(ty) < 1e-9) { p0 = p; p1 = profile[Math.min(P - 1, j + 2)]; tr = p1[0] - p0[0]; ty = p1[1] - p0[1]; }
    const L = Math.hypot(tr, ty) || 1;
    return [ty / L, -tr / L];
  });
  const pos = new Float32Array(N * P * 3), nor = new Float32Array(N * P * 3), uv = new Float32Array(N * P * 2);
  const v3 = [0, 0, 0];
  for (let i = 0; i < N; i++) {
    const [cx, cz, ct, st, th] = pts[i];
    for (let j = 0; j < P; j++) {
      const [o, y, sx = 1, sz = 1] = profile[j];
      const rr = Math.max(r + o, 0), k = i * P + j;
      v3[0] = (cx + rr * ct) * sx; v3[1] = y; v3[2] = (cz + rr * st) * sz;
      if (df) df(v3, th / TAU, j);
      pos[k * 3] = v3[0]; pos[k * 3 + 1] = v3[1]; pos[k * 3 + 2] = v3[2];
      const nx = pn[j][0] * ct / Math.max(sx, 0.05), nz = pn[j][0] * st / Math.max(sz, 0.05), ny = pn[j][1], L = Math.hypot(nx, ny, nz) || 1;
      nor[k * 3] = nx / L; nor[k * 3 + 1] = ny / L; nor[k * 3 + 2] = nz / L;
      uv[k * 2] = ul[i]; uv[k * 2 + 1] = vl[j];
    }
  }
  const idx = [];
  for (let i = 0; i < N - 1; i++) for (let j = 0; j < P - 1; j++) {
    const A = i * P + j, Bv = (i + 1) * P + j, C = i * P + j + 1, Dv = (i + 1) * P + j + 1;
    idx.push(A, C, Bv, C, Dv, Bv);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  geo.setIndex(idx);
  if (df) geo.computeVertexNormals();
  return geo;
}
function scaleUV(geo, su, sv = su) { const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / su, uv.getY(i) / sv); return geo; }

// ================================================================== seating
const GEO = new Map();
const cached = (key, make) => { if (!GEO.has(key)) GEO.set(key, make()); return GEO.get(key); };
const mergeAll = (parts) => mergeGeometries(parts.map((p) => (p.index ? p.toNonIndexed() : p)));
// twin-wheel caster, 0.075 m tall, stem at the origin's top
const casterGeo = () => cached('caster', () => {
  const parts = [];
  for (const s of [-1, 1]) { const w = new THREE.CylinderGeometry(0.024, 0.024, 0.013, 12); w.rotateZ(PI / 2); w.translate(s * 0.0145, 0.024, -0.012); parts.push(w); }
  const hood = new RoundedBoxGeometry(0.018, 0.038, 0.054, 1, 0.007); hood.translate(0, 0.031, -0.01); parts.push(hood);
  const stem = new THREE.CylinderGeometry(0.008, 0.009, 0.03, 8); stem.translate(0, 0.06, 0); parts.push(stem);
  return mergeAll(parts);
});
// five-star base: legs fall from the hub (top at hubY) to sockets at radius r, 0.075 m up
const starGeo = (r, hubY) => cached(`star${r.toFixed(3)}|${hubY.toFixed(3)}`, () => {
  const parts = [];
  for (let k = 0; k < 5; k++) {
    const geo = new THREE.BoxGeometry(1, 1, 1, 6, 1, 1), p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const t = p.getX(i) + 0.5, yy = p.getY(i) + 0.5, zz = p.getZ(i);
      const hh = lerp(0.05, 0.03, t), ww = lerp(0.054, 0.036, t);
      const top = lerp(hubY - 0.012, 0.108, Math.pow(t, 0.75));
      p.setXYZ(i, 0.03 + t * (r - 0.03), top - hh + yy * hh, zz * ww * (yy > 0.5 ? 0.86 : 1));
    }
    geo.computeVertexNormals();
    geo.rotateY(-PI / 2 + k * TAU / 5);
    parts.push(geo);
    const sock = new THREE.CylinderGeometry(0.019, 0.017, 0.03, 10);
    sock.translate(r * Math.cos(-PI / 2 + k * TAU / 5), 0.088, -r * Math.sin(-PI / 2 + k * TAU / 5));
    parts.push(sock);
  }
  const hub = new THREE.CylinderGeometry(0.042, 0.052, 0.08, 18); hub.translate(0, hubY - 0.04, 0); parts.push(hub);
  return mergeAll(parts);
});
function starBase(g, { r = 0.31, hubY = 0.15, legs = MAT.nylon(), casters = MAT.nylon('#141518') } = {}) {
  put(g, starGeo(r, hubY), legs);
  for (let k = 0; k < 5; k++) {
    const a = -PI / 2 + k * TAU / 5;
    put(g, casterGeo(), casters, r * Math.cos(a), 0, -r * Math.sin(a), 0, a + PI / 2 + 0.5 * Math.sin(k * 2.1), 0);
  }
}
// gas lift: telescoping black shroud over the hub, chrome cylinder up to y1
function gasLift(g, y0, y1, { shroud = true } = {}) {
  if (shroud) for (let i = 0; i < 3; i++) cyl(g, 0.034 - i * 0.004, 0.065, MAT.nylon(), 0, y0 + i * 0.058, 0, 16);
  cyl(g, 0.0145, y1 - y0, MAT.chrome(), 0, y0, 0, 14);
}
// upholstered cushion: rounded box with a domed top, narrower at the back
function cushionGeo(w, t, d, r, { bulge = 0.012, taper = 0.05, front = 0, round = 0.1 } = {}) {
  return deform(new RoundedBoxGeometry(w, t, d, 3, r), (v) => {
    const u = 2 * v.x / w, s = 2 * v.z / d;
    if (v.y > 0) v.y += bulge * (1 - Math.pow(Math.min(1, Math.abs(u)), 4)) * (1 - Math.pow(Math.min(1, Math.abs(s)), 4)) * (v.y / (t / 2));
    if (front && v.z > d / 2 - r * 1.5 && v.y > 0) v.y -= front * (v.z - (d / 2 - r * 1.5)) / (r * 1.5);   // waterfall front edge
    v.x *= (1 - taper * (0.5 - v.z / d)) * (1 - round * Math.pow(Math.min(1, Math.abs(s)), 6));
    v.z *= 1 - round * 0.5 * Math.pow(Math.min(1, Math.abs(u)), 6);
  });
}
// curved back panel (w across, h up, t thick): edges come forward by `bend`, waist narrower, lumbar bulge low
function backGeo(w, h, t, r, { bend = 0.04, lumbar = 0.012, waist = 0.06, round = 0.16 } = {}) {
  return deform(new RoundedBoxGeometry(w, h, t, 3, r), (v) => {
    const u = 2 * v.x / w, yy = v.y / h + 0.5, yn = 2 * v.y / h;
    v.x *= (1 - waist * Math.pow(Math.abs(yy - 0.62) * 2, 2) * (yy < 0.62 ? 0.4 : 1)) * (1 - round * Math.pow(Math.abs(yn), 6));
    v.y *= 1 - round * 0.6 * Math.pow(Math.abs(u), 6);
    v.z += bend * u * u + lumbar * Math.exp(-Math.pow((yy - 0.28) / 0.18, 2));
  });
}
function outlinePts(w, h, rc, n, bend) {   // closed rounded-rect outline in the x-y plane, bent like backGeo
  const pts = [];
  const cs = [[w / 2 - rc, h / 2 - rc, 0], [-w / 2 + rc, h / 2 - rc, PI / 2], [-w / 2 + rc, -h / 2 + rc, PI], [w / 2 - rc, -h / 2 + rc, 1.5 * PI]];
  for (const [cx, cy, a0] of cs) for (let k = 0; k <= n; k++) { const a = a0 + (k / n) * PI / 2, x = cx + rc * Math.cos(a); pts.push([x, cy + rc * Math.sin(a), bend * Math.pow(2 * x / w, 2)]); }
  return pts;
}
function seatAssembly(up, { h, seatMat, w = 0.49, d = 0.47, t = 0.075, pan = true }) {
  const cushion = cushionGeo(w, t, d, 0.032, { bulge: 0.012, front: 0.01 });
  projUV(cushion, { su: 0.06, grain: 'x' });
  put(up, cushion, seatMat, 0, h + 0.02 - t / 2, 0.01);
  if (pan) B(up, w - 0.04, 0.022, d - 0.05, MAT.nylon(), 0, h + 0.02 - t - 0.016, 0.005, { r: 0.008 });
}
function mechanism(up, h) {
  B(up, 0.19, 0.05, 0.24, MAT.nylon('#17181b'), 0, h - 0.125, -0.005, { r: 0.01 });
  cyl(up, 0.022, 0.05, MAT.nylon(), 0, h - 0.1, 0.13, 12, null, { rx: PI / 2 });            // tension knob
  rod(up, [0.08, h - 0.105, 0.05], [0.25, h - 0.11, 0.09], 0.006, MAT.nylon());             // height lever
  B(up, 0.05, 0.012, 0.028, MAT.nylon(), 0.265, h - 0.118, 0.095, { r: 0.005 });
}
// a T-arm: L-bracket from under the seat, out and up, a pad on top
function tArm(up, s, h, { y0 = h - 0.08, top = h + 0.22, x = 0.265, z = -0.02, padL = 0.25, mat = MAT.nylon(), pad = MAT.rubber('#1d1e21') } = {}) {
  const geo = tube([[s * 0.1, 0, 0], [s * (x - 0.05), 0, 0], [s * (x - 0.008), 0.03, 0], [s * x, 0.09, 0], [s * x, top - y0 - 0.02, 0]], 0.014, { seg: 20, rad: 6, tension: 0.3 });
  geo.scale(1, 1, 1.9);
  put(up, geo, mat, 0, y0, z);
  const p = cushionGeo(0.085, 0.032, padL, 0.014, { bulge: 0.004, taper: -0.15 });
  projUV(p, { su: 0.1 });
  put(up, p, pad, s * x, top, z + 0.01);
}

export function officeChair({ seat = '#24272c', back = '#24272c', mesh = false, arms = true, h = 0.47, rot = 0 } = {}) {
  const g = new THREE.Group();
  starBase(g, { r: 0.31, hubY: 0.15 });
  const up = new THREE.Group(); up.rotation.y = rot; g.add(up);
  gasLift(up, 0.11, h - 0.12);
  mechanism(up, h);
  seatAssembly(up, { h, seatMat: MAT.fabric(seat, 'weave') });
  // backrest, tilted back about 9 degrees, on a J-bar from the mechanism
  const bw = 0.46, bh = 0.5, by = h + 0.1, bz = -0.265, tilt = -0.16;
  const backG = new THREE.Group(); backG.position.set(0, by, bz); backG.rotation.x = tilt; up.add(backG);
  if (mesh) {
    const frame = tube(outlinePts(bw, bh, 0.07, 5, 0.045), 0.014, { seg: 72, rad: 6, closed: true });
    frame.scale(1, 1, 1.4);
    put(backG, frame, MAT.nylon(), 0, bh / 2, 0);
    const panel = backGeo(bw - 0.02, bh - 0.02, 0.008, 0.003, { bend: 0.045, lumbar: 0.0 });
    projUV(panel, { su: 0.05 });
    put(backG, panel, MAT.fabric(back, 'mesh'), 0, bh / 2, 0);
    B(backG, bw * 0.55, 0.05, 0.03, MAT.nylon(), 0, 0.08, 0.012, { r: 0.012 });   // lumbar pad
  } else {
    const pad = backGeo(bw, bh, 0.055, 0.026, { bend: 0.04 });
    projUV(pad, { su: 0.06 });
    put(backG, pad, MAT.fabric(back, 'weave'), 0, bh / 2, 0.012);
    const shell = backGeo(bw + 0.012, bh + 0.012, 0.022, 0.01, { bend: 0.04, lumbar: 0.006 });
    projUV(shell, { su: 0.25 });
    put(backG, shell, MAT.nylon('#202125'), 0, bh / 2, -0.016);
  }
  const jb = tube([[0, h - 0.11, -0.08], [0, h - 0.105, -0.2], [0, h - 0.06, -0.29], [0, h + 0.06, -0.3], [0, h + 0.2, -0.3]], 0.013, { seg: 24, rad: 6 });
  jb.scale(2.6, 1, 1);
  put(up, jb, MAT.nylon('#18191c'));
  if (arms) for (const s of [-1, 1]) tArm(up, s, h);
  return g;
}

function roundSeat(g, y, R, m) {
  const prof = [[-R, 0], [-0.045, 0], [-0.028, 0.004], [-0.014, 0.013], [-0.004, 0.027], [0, 0.041], [-0.003, 0.055], [-0.012, 0.066], [-0.035, 0.074], [-R * 0.5, 0.079], [-R, 0.08]];
  const geo = scaleUV(ring(R, R, R, prof, { cs: 7 }), 0.25);
  put(g, geo, m, 0, y, 0);
}
function footRing(g, y, r) {
  const t = sh(new THREE.Mesh(new THREE.TorusGeometry(r, 0.0095, 8, 44), MAT.chrome()));
  t.rotation.x = PI / 2; t.position.y = y; g.add(t);
  cyl(g, 0.032, 0.04, MAT.nylon(), 0, y - 0.02, 0, 14);
  for (let k = 0; k < 3; k++) { const a = PI / 2 + k * TAU / 3; rod(g, [0.03 * Math.cos(a), y, 0.03 * Math.sin(a)], [r * Math.cos(a), y, r * Math.sin(a)], 0.006, MAT.chrome(), 6); }
}
// lab stool: round black seat, chrome foot ring. back: true = the mesh drafting chair by door 154-2 (flip-up arms,
// polished base); back: 'pad' = a small curved backrest (the island stools, t0181_B). New opts: arms, ringY.
export function labStool({ seat = '#24272c', h = 0.68, ring: hasRing = true, back = false, arms = null, ringY = null } = {}) {
  const g = new THREE.Group();
  const drafting = back === true;
  starBase(g, drafting ? { r: 0.33, hubY: 0.15, legs: MAT.alu() } : { r: 0.3, hubY: 0.15 });
  gasLift(g, 0.11, h - (drafting ? 0.12 : 0.1), { shroud: !drafting });
  if (hasRing) footRing(g, ringY ?? Math.max(0.22, h - 0.4), drafting ? 0.23 : 0.21);
  if (drafting) {
    mechanism(g, h);
    seatAssembly(g, { h, seatMat: MAT.vinyl(seat), w: 0.48, d: 0.46 });
    const bw = 0.47, bh = 0.56;
    const backG = new THREE.Group(); backG.position.set(0, h + 0.12, -0.27); backG.rotation.x = -0.14; g.add(backG);
    const frame = tube(outlinePts(bw, bh, 0.1, 5, 0.05), 0.013, { seg: 72, rad: 6, closed: true });
    frame.scale(1, 1, 1.4);
    put(backG, frame, MAT.nylon(), 0, bh / 2, 0);
    const panel = backGeo(bw - 0.02, bh - 0.02, 0.008, 0.003, { bend: 0.05, lumbar: 0.0, waist: 0.04 });
    projUV(panel, { su: 0.05 });
    put(backG, panel, MAT.fabric('#1f2124', 'mesh'), 0, bh / 2, 0);
    const sb = tube([[0, h - 0.1, -0.05], [0, h - 0.09, -0.2], [0, h - 0.02, -0.3], [0, h + 0.12, -0.3], [0, h + 0.3, -0.31]], 0.012, { seg: 24, rad: 6 });
    sb.scale(3.2, 1, 1);
    put(g, sb, MAT.alu());
    if (arms ?? true) for (const s of [-1, 1]) {   // flip-up loop arms, silver
      const a = tube([[s * 0.2, h - 0.06, -0.2], [s * 0.26, h + 0.02, -0.21], [s * 0.27, h + 0.17, -0.14], [s * 0.27, h + 0.2, 0.0], [s * 0.255, h + 0.12, 0.1], [s * 0.2, h - 0.04, 0.12]], 0.012, { seg: 32, rad: 6 });
      put(g, a, MAT.alu());
      const p = cushionGeo(0.07, 0.025, 0.22, 0.012, { bulge: 0.003 }); projUV(p, { su: 0.1 });
      put(g, p, MAT.rubber('#1d1e21'), s * 0.27, h + 0.215, -0.05);
    }
    return g;
  }
  B(g, 0.15, 0.035, 0.15, MAT.nylon('#17181b'), 0, h - 0.11, 0, { r: 0.008 });
  cyl(g, 0.165, 0.02, MAT.nylon(), 0, h - 0.085, 0, 24);
  rod(g, [0.05, h - 0.095, 0.02], [0.2, h - 0.1, 0.05], 0.005, MAT.nylon());
  roundSeat(g, h - 0.08, 0.195, MAT.vinyl(seat));
  if (back === 'pad' || (arms && !drafting)) {
    const sb = tube([[0, h - 0.07, -0.03], [0, h - 0.07, -0.15], [0, h - 0.03, -0.215], [0, h + 0.1, -0.22], [0, h + 0.16, -0.21]], 0.011, { seg: 20, rad: 6 });
    sb.scale(3, 1, 1);
    put(g, sb, MAT.chrome());
    const p = backGeo(0.36, 0.19, 0.045, 0.02, { bend: 0.07, lumbar: 0, waist: 0.12 });
    projUV(p, { su: 0.25 });
    put(g, p, MAT.vinyl(seat), 0, h + 0.2, -0.205, -0.12);
  }
  return g;
}
// models.js stool (the black drafting stool holding the power strip): a lab stool
export function stool({ h = 0.66, m = 'black' } = {}) { return labStool({ seat: m, h: h + 0.03 }); }
// models.js chair: a plain armless task chair
export function chair({ m = 'red' } = {}) { return officeChair({ seat: m, back: m, arms: false, h: 0.46 }); }

// ================================================================== tables and benches
function topMat(c, kind = 'birch') { return isWoody(c) ? MAT.wood(c, kind, 0.45) : MAT.foil(c, 0.38); }
function glide(g, x, z, s = 0.04) { B(g, s, 0.012, s, MAT.rubber(), x, 0, z, { r: 0.003 }); }
// office desk/table: 28 mm top on square steel legs with an apron; base: 'legs' (default) or 'sitstand' (two lifting
// columns on T-feet, the consumables desk). New opts: base, shelf.
export function deskTable({ w = 1.2, d = 0.6, h = 0.74, top = '#efe9dc', legs = '#f4f4f2', frame = true, base = 'legs', shelf = false } = {}) {
  const g = new THREE.Group(), R = seeded('deskTable', arguments[0]);
  const t = 0.028, tm = topMat(top), lm = MAT.paint(legs, 0.38);
  B(g, w, t, d, tm, 0, h - t, 0, { r: 0.004, uv: GRAIN('x'), R });
  if (base === 'sitstand') {
    const cx = w / 2 - 0.16;
    for (const s of [-1, 1]) {
      B(g, 0.065, 0.035, d - 0.08, lm, s * cx, 0.01, 0, { r: 0.012 });                     // foot
      for (const z of [-1, 1]) glide(g, s * cx, z * (d / 2 - 0.07), 0.03);
      B(g, 0.09, 0.4, 0.065, lm, s * cx, 0.045, 0, { r: 0.006 });                          // outer column
      B(g, 0.078, h - t - 0.42, 0.055, lm, s * cx, 0.42, 0, { r: 0.005 });                 // inner column
      B(g, 0.05, 0.03, d - 0.12, lm, s * cx, h - t - 0.03, 0, { r: 0.004 });               // top bracket
    }
    B(g, 2 * cx, 0.045, 0.04, lm, 0, h - t - 0.05, -0.02, { r: 0.004 });                    // crossbar
    B(g, 0.12, 0.022, 0.06, MAT.nylon(), w / 2 - 0.25, h - t - 0.022, d / 2 - 0.05, { r: 0.008 });   // handset
    return g;
  }
  const s = 0.045, lx = w / 2 - 0.035 - s / 2, lz = d / 2 - 0.035 - s / 2;
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { B(g, s, h - t - 0.012, s, lm, sx * lx, 0.012, sz * lz, { r: 0.004 }); glide(g, sx * lx, sz * lz); }
  if (frame) {
    for (const sz of [-1, 1]) B(g, 2 * lx - s, 0.065, 0.02, lm, 0, h - t - 0.065, sz * (lz + s / 2 - 0.01), { r: 0.003 });
    for (const sx of [-1, 1]) B(g, 0.02, 0.065, 2 * lz - s, lm, sx * (lx + s / 2 - 0.01), h - t - 0.065, 0, { r: 0.003 });
  }
  if (shelf) B(g, 2 * lx, 0.022, 2 * lz, isWoody(top) ? tm : lm, 0, 0.18, 0, { r: 0.003, uv: GRAIN('x'), R });
  return g;
}
// models.js table (material names allowed for top/legs)
export function table({ w = 1.5, d = 0.75, h = 0.74, top = 'white', legs = 'grey', shelf = false } = {}) {
  return deskTable({ w, d, h, top, legs, shelf, frame: true });
}
// IKEA LACK-like side table / step stool: 50 mm top, 50 mm square legs flush with the corners
export function sideTable({ w = 0.55, d = 0.55, h = 0.45, top = '#f4f4f2', legs = null } = {}) {
  const g = new THREE.Group();
  const tm = MAT.foil(top, isLight(top) ? 0.4 : 0.48), lm = MAT.foil(legs || top, isLight(legs || top) ? 0.4 : 0.48), t = 0.05, s = 0.05;
  B(g, w, t, d, tm, 0, h - t, 0, { r: 0.003 });
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    B(g, s, h - t + 0.001, s, lm, sx * (w / 2 - s / 2 - 0.001), 0.003, sz * (d / 2 - s / 2 - 0.001), { r: 0.002 });
    B(g, 0.03, 0.003, 0.03, MAT.rubber('#5b5f64'), sx * (w / 2 - s / 2), 0, sz * (d / 2 - s / 2));
  }
  return g;
}
// plate caster for benches: wheel radius rw, mounting plate at y = top
function plateCaster(g, x, z, top = 0.085, rw = 0.033) {
  B(g, 0.07, 0.006, 0.06, MAT.steel('#8a9096'), x, top - 0.006, z);
  for (const s of [-1, 1]) B(g, 0.005, top - 0.006 - rw, 0.045, MAT.steel('#8a9096'), x + s * 0.017, rw, z - 0.006);
  cyl(g, rw, 0.026, MAT.rubber('#202226'), x, rw, z - 0.006, 14, null, { rz: PI / 2 });
  cyl(g, rw * 0.45, 0.028, MAT.steel('#b9bec3'), x, rw, z - 0.006, 10, null, { rz: PI / 2 });
}
// black epoxy-top bench on an oak open-shelf carcass on casters (t0141_A, t0201_B, t0465_A): end panels, a back,
// bottom and middle shelves, `bays` bays, an apron under the top and steel corner posts
export function shelfBench({ w = 1.5, d = 0.76, h = 0.91, top = '#2b2f35', wood = '#a8692e', bays = 3 } = {}) {
  const g = new THREE.Group(), R = seeded('shelfBench', arguments[0]);
  const tt = 0.03, ov = 0.02, wm = MAT.wood(wood, 'oak', 0.5), wd = MAT.wood(shade(wood, 0.72), 'oak', 0.6);
  B(g, w, tt, d, MAT.epoxy(top), 0, h - tt, 0, { r: 0.006, uv: { su: 0.8 }, R });
  const W = w - 2 * ov, D = d - 2 * ov, yb = 0.085, yt = h - tt, pt = 0.019;
  for (const s of [-1, 1]) B(g, pt, yt - yb, D, wm, s * (W / 2 - pt / 2), yb, 0, { uv: GRAIN('y'), R });
  B(g, W - 2 * pt, yt - yb, 0.009, wd, 0, yb, -D / 2 + 0.0045, { uv: GRAIN('x'), R });
  const ys = [yb, Math.round(h * 0.47 * 100) / 100];
  for (const y of ys) {
    B(g, W - 2 * pt, pt, D - 0.012, wm, 0, y, 0.003, { uv: GRAIN('x'), R });
    B(g, W - 2 * pt, 0.032, 0.02, wm, 0, y - 0.013, D / 2 - 0.01, { uv: GRAIN('x'), R });   // front lip
  }
  B(g, W - 2 * pt, 0.06, 0.02, wm, 0, yt - 0.06, D / 2 - 0.01, { uv: GRAIN('x'), R });      // apron
  for (let i = 1; i < bays; i++) B(g, pt, yt - 0.06 - yb - pt, D - 0.03, wm, -W / 2 + pt / 2 + i * (W - pt) / bays, yb + pt, -0.005, { uv: GRAIN('y'), R });
  const st = MAT.steel('#5d636a', 0.45, 0.5);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    B(g, 0.03, yt - yb + 0.01, 0.03, st, sx * (W / 2 - 0.0145), yb - 0.01, sz * (D / 2 - 0.0145), { r: 0.002 });
    plateCaster(g, sx * (W / 2 - 0.05), sz * (D / 2 - 0.06), yb);
  }
  return g;
}
// open wood shelf unit
export function woodShelf({ w = 1.2, d = 0.4, h = 0.9, n = 3, wood = '#a8692e' } = {}) {
  const g = new THREE.Group(), R = seeded('woodShelf', arguments[0]);
  const wm = MAT.wood(wood, 'oak', 0.5), wd = MAT.wood(shade(wood, 0.75), 'oak', 0.6), pt = 0.019, kick = 0.07;
  for (const s of [-1, 1]) B(g, pt, h, d, wm, s * (w / 2 - pt / 2), 0, 0, { uv: GRAIN('y'), R });
  B(g, w - 2 * pt, h - kick, 0.006, wd, 0, kick, -d / 2 + 0.003, { uv: GRAIN('x'), R });
  B(g, w - 2 * pt, kick, pt, wd, 0, 0, d / 2 - 0.04, { uv: GRAIN('x'), R });
  for (let i = 0; i < n; i++) {
    const y = i === 0 ? kick : i === n - 1 ? h - pt : kick + (i * (h - pt - kick)) / (n - 1);
    B(g, w - 2 * pt, pt, d - 0.008, wm, 0, y, 0.004, { uv: GRAIN('x'), R });
    if (i > 0 && i < n - 1) B(g, w - 2 * pt, 0.03, 0.012, wm, 0, y - 0.011, d / 2 - 0.006, { uv: GRAIN('x'), R });
  }
  return g;
}
// wire pull: two posts and a bar, on a front face at z
function wirePull(g, x, y, z, len = 0.1, vertical = false) {
  const m = MAT.steel('#c9ced3', 0.3, 0.9);
  if (vertical) { rod(g, [x, y - len / 2, z + 0.03], [x, y + len / 2, z + 0.03], 0.0045, m); for (const s of [-1, 1]) rod(g, [x, y + s * len / 2, z], [x, y + s * len / 2, z + 0.03], 0.004, m); }
  else { rod(g, [x - len / 2, y, z + 0.03], [x + len / 2, y, z + 0.03], 0.0045, m); for (const s of [-1, 1]) rod(g, [x + s * len / 2, y, z], [x + s * len / 2, y, z + 0.03], 0.004, m); }
}
// wood drawer pedestal (lab casework): toe kick, drawer fronts with reveals and wire pulls
export function drawerCabinet({ w = 0.45, d = 0.55, h = 0.65, n = 3, wood = '#a8692e' } = {}) {
  const g = new THREE.Group(), R = seeded('drawerCabinet', arguments[0]);
  const wm = MAT.wood(wood, 'oak', 0.5), kick = 0.08;
  B(g, w - 0.03, kick, d - 0.06, MAT.rubber('#2a2b2e'), 0, 0, -0.03);
  B(g, w, h - kick, d - 0.054, wm, 0, kick, -0.027, { uv: GRAIN('y'), R });
  const fh = (h - kick - 0.006) / n;
  for (let i = 0; i < n; i++) {
    const y = kick + 0.003 + i * fh;
    B(g, w - 0.006, fh - 0.004, 0.019, wm, 0, y + 0.002, d / 2 - 0.0435, { r: 0.002, uv: GRAIN('x'), R });
    wirePull(g, 0, y + fh * 0.62, d / 2 - 0.034, Math.min(0.1, w * 0.3));
  }
  return g;
}
// the cabinet by the H2D bench (t0415_B, t0477_B): a blue moulded-plastic two-door cabinet with grip slots and a notched
// door seam; with an explicit colour or style 'steel' it is a steel drawer cabinet with full-width aluminium pulls
// (the black one under the vise end, t0181_B, t0189_B). New opt: style ('plastic' | 'steel').
export function fileCabinet({ w = 0.38, d = 0.45, h = 0.72, color = null, n = 2, style = null } = {}) {
  const g = new THREE.Group();
  const kind = style || (color ? 'steel' : 'plastic');
  if (kind === 'plastic') {
    const c = color || '#4a7cb6', pm = MAT.plastic(c, 0.48), dk = pbr(shade(c, 0.45), { rough: 0.7 });
    const sec = h / n;
    for (let i = 0; i < n; i++) {
      const y = i * sec;
      B(g, w - 0.012, sec - 0.022, d - 0.012, pm, 0, y, 0, { r: 0.02, seg: 3 });
      B(g, w, 0.024, d, pm, 0, y + sec - 0.024, 0, { r: 0.01, seg: 2 });              // stacking lip
      // door outline groove with the notch on top, and two grip slots
      const fz = d / 2 - 0.006 + 0.0008, gw = w - 0.07, gh = sec - 0.09, gy = y + 0.035;
      B(g, gw, 0.004, 0.002, dk, 0, gy, fz);
      B(g, 0.004, gh, 0.002, dk, -gw / 2, gy, fz); B(g, 0.004, gh, 0.002, dk, gw / 2, gy, fz);
      B(g, gw * 0.34, 0.004, 0.002, dk, -gw * 0.33, gy + gh, fz); B(g, gw * 0.34, 0.004, 0.002, dk, gw * 0.33, gy + gh, fz);
      B(g, 0.004, 0.022, 0.002, dk, -gw * 0.16, gy + gh, fz); B(g, 0.004, 0.022, 0.002, dk, gw * 0.16, gy + gh, fz);
      B(g, gw * 0.32 + 0.004, 0.004, 0.002, dk, 0, gy + gh + 0.022, fz);
      for (const k of [0, 1]) B(g, 0.07, 0.008, 0.004, dk, 0, gy + gh * 0.72 - k * 0.018, fz, { r: 0.002 });
    }
    return g;
  }
  const c = color || '#2a2d31', bm = MAT.paint(c, 0.42), alu = MAT.steel('#cfd3d8', 0.3, 0.85), dk = MAT.dark();
  B(g, w, h - 0.03, d, bm, 0, 0.03, 0, { r: 0.006 });
  B(g, w - 0.04, 0.03, d - 0.06, MAT.dark(), 0, 0, -0.02);
  const fh = (h - 0.06) / n;
  for (let i = 0; i < n; i++) {
    const y = 0.04 + i * fh;
    B(g, w - 0.024, fh - 0.006, 0.012, bm, 0, y, d / 2 - 0.004, { r: 0.003 });
    B(g, w - 0.05, 0.012, 0.004, dk, 0, y + fh - 0.03, d / 2 + 0.003);
    B(g, w - 0.05, 0.02, 0.016, alu, 0, y + fh - 0.032, d / 2 + 0.008, { r: 0.004 });
  }
  return g;
}
// models.js cabinet: steel double-door storage cabinet (the powder storage cabinet, t0353_A, t0357_A)
export function cabinet({ w = 0.9, d = 0.45, h = 1.83, m = 'cabinetGrey', doors = 2 } = {}) {
  const g = new THREE.Group();
  const bm = MAT.paint(toColor(m), 0.45), dk = MAT.dark(), chrome = MAT.chrome();
  B(g, w - 0.03, 0.06, d - 0.04, MAT.dark(), 0, 0, -0.01);
  B(g, w, h - 0.06, d - 0.02, bm, 0, 0.06, -0.01, { r: 0.004 });
  B(g, w + 0.006, 0.025, d, bm, 0, h - 0.025, 0, { r: 0.004 });
  const dw = (w - 0.01) / doors;
  for (let i = 0; i < doors; i++) {
    const x = -w / 2 + 0.005 + dw * (i + 0.5);
    B(g, dw - 0.006, h - 0.13, 0.018, bm, x, 0.08, d / 2 - 0.009, { r: 0.006, seg: 2 });
    for (const y of [0.25, h - 0.35]) for (let k = 0; k < 4; k++) B(g, dw * 0.45, 0.006, 0.002, dk, x, y + k * 0.018, d / 2 + 0.0005);   // vents
    const hx = -w / 2 + dw * i + (i % 2 ? 0.0 : dw) + (i % 2 ? 0.006 : -0.006);
    for (const y of [0.18, h / 2, h - 0.2]) cyl(g, 0.006, 0.05, MAT.steel('#9aa1a9'), -w / 2 + 0.005 + dw * (i + (i % 2 ? 1 : 0)) + (i % 2 ? 0.002 : -0.002), y, d / 2 + 0.004, 8);
    if (i === 0 && doors > 1) {
      B(g, 0.05, 0.17, 0.006, dk, hx - 0.035, h * 0.5 - 0.08, d / 2 + 0.002, { r: 0.004 });     // handle recess
      B(g, 0.016, 0.13, 0.03, chrome, hx - 0.035, h * 0.5 - 0.06, d / 2 + 0.006, { r: 0.006 });
      cyl(g, 0.011, 0.012, chrome, hx - 0.035, h * 0.5 + 0.11, d / 2 + 0.006, 12, null, { rx: PI / 2 });
    } else if (doors === 1) {
      B(g, 0.016, 0.13, 0.03, chrome, x + dw / 2 - 0.06, h * 0.5 - 0.06, d / 2 + 0.006, { r: 0.006 });
    }
  }
  return g;
}

// the island (t0169_B, t0181_B, t0189_B, t0485_B): a raised walnut shelf with a bolted black steel edge on black box
// pedestals, and on each side a black-top bench with a wood edge band on dark steel panel ends
// sides: which black-top benches to build (-1 the local -z side, 1 the +z side, 0 one bench centred on the origin);
// shelf: false leaves out the raised wood shelf, so { sides: [0], shelf: false } is a lone bench
export function islandBench({ w = 2.6, dB = 0.6, dW = 0.32, hB = 0.9, hW = 1.03, sides = [-1, 1], shelf = true } = {}) {
  const g = new THREE.Group(), R = seeded('islandBench', arguments[0]);
  const edge = MAT.wood('#6a3d1c', 'walnut', 0.4), ep = MAT.epoxy('#2b2f35'), steel = MAT.paint('#2a2d31', 0.5), blk = MAT.paint('#17191c', 0.5);
  for (const s of sides) {
    const z = s * (dW / 2 + dB / 2);
    B(g, w, 0.038, dB, edge, 0, hB - 0.038, z, { r: 0.008, uv: GRAIN('x'), R });
    B(g, w - 0.05, 0.004, dB - 0.05, ep, 0, hB - 0.0025, z, { uv: { su: 0.8 }, R });
    for (const sx of [-1, 1]) {
      B(g, 0.04, hB - 0.038, dB - 0.12, steel, sx * (w / 2 - 0.09), 0, z, { r: 0.004 });
      B(g, 0.07, 0.02, dB - 0.08, steel, sx * (w / 2 - 0.09), 0, z, { r: 0.004 });
    }
    B(g, w - 0.22, 0.05, 0.03, steel, 0, hB - 0.09, z + (s || 1) * (dB / 2 - 0.08), { r: 0.004 });
  }
  if (!shelf) return g;
  const wood = MAT.wood('#5a3618', 'walnut', 0.42);
  B(g, w + 0.04, 0.045, dW + 0.06, wood, 0, hW - 0.045, 0, { r: 0.006, uv: GRAIN('x'), R });
  for (const s of [-1, 1]) {
    B(g, w + 0.04, 0.05, 0.006, blk, 0, hW - 0.05, s * (dW / 2 + 0.033));
    for (let i = 0; i < 9; i++) cyl(g, 0.007, 0.006, MAT.steel('#7d848b'), -w / 2 + 0.1 + i * (w - 0.2) / 8, hW - 0.025, s * (dW / 2 + 0.039), 8, null, { rx: PI / 2 });
  }
  for (const sx of [-1, 0, 1]) B(g, 0.18, hW - 0.045, dW, blk, sx * (w / 2 - 0.12), 0, 0, { r: 0.01 });
  const sm = MAT.wood('#a8692e', 'oak', 0.5);
  for (const y of [0.06, 0.48]) for (const sx of [-1, 1]) B(g, w / 2 - 0.27, 0.02, dW - 0.03, sm, sx * (w / 4 - 0.015), y, 0, { uv: GRAIN('x'), R });
  return g;
}
// models.js labBench: black epoxy top on a steel frame; with a wood base ('woodCab'), an oak open-shelf cabinet
// between steel corner legs (the H2D bench, t0413_A, t0415_B)
export function labBench({ w = 1.36, d = 1.29, h = 0.91, top = 'counterBlack', base = 'greyDark', riser = false } = {}) {
  const g = new THREE.Group(), R = seeded('labBench', arguments[0]);
  const tt = 0.032, ov = 0.025;
  B(g, w, tt, d, MAT.epoxy(top), 0, h - tt, 0, { r: 0.006, uv: { su: 0.8 }, R });
  const W = w - 2 * ov, D = d - 2 * ov, s = 0.045;
  const wooden = isWoodName(base) || isWoody(toColor(base));
  const lm = wooden ? MAT.steel('#9aa1a9', 0.4, 0.6) : MAT.paint(toColor(base), 0.45);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    B(g, s, h - tt - 0.012, s, lm, sx * (W / 2 - s / 2), 0.012, sz * (D / 2 - s / 2), { r: 0.003 });
    glide(g, sx * (W / 2 - s / 2), sz * (D / 2 - s / 2), 0.045);
  }
  B(g, W - 2 * s, 0.05, 0.03, lm, 0, h - tt - 0.05, D / 2 - 0.02, { r: 0.003 });
  if (wooden) {
    const wm = MAT.wood(toColor(base), 'oak', 0.5), pt = 0.019, yb = 0.1, yt = h - tt - 0.05;
    for (const sx of [-1, 1]) B(g, pt, yt - yb, D - 2 * s + 0.01, wm, sx * (W / 2 - s - pt / 2), yb, 0, { uv: GRAIN('y'), R });
    B(g, W - 2 * s, yt - yb, pt, wm, 0, yb, -D / 2 + s / 2, { uv: GRAIN('y'), R });
    for (const y of [yb, (yb + yt) / 2]) {
      B(g, W - 2 * s - 2 * pt, pt, D - s - 0.01, wm, 0, y, 0.01, { uv: GRAIN('x'), R });
      B(g, W - 2 * s - 2 * pt, 0.03, 0.02, wm, 0, y - 0.011, D / 2 - s / 2 - 0.01, { uv: GRAIN('x'), R });
    }
    B(g, pt, yt - yb - pt, D - s - 0.03, wm, 0, yb + pt, -0.005, { uv: GRAIN('y'), R });
    B(g, W - 2 * s, yb, pt, MAT.rubber('#2a2b2e'), 0, 0, D / 2 - s);
  } else {
    B(g, W - 0.04, 0.022, D - 0.04, lm, 0, 0.2, 0, { r: 0.004 });
  }
  if (riser) {
    B(g, w - 0.2, 0.025, 0.25, MAT.wood('#c89a62', 'oak'), 0, h + 0.36, 0, { uv: GRAIN('x'), R });
    for (const sx of [-1, 0, 1]) B(g, 0.03, 0.36, 0.03, MAT.paint('#1f2226'), sx * (w / 2 - 0.15), h, 0);
  }
  return g;
}
// models.js pineTable: the pine table under the PiPER cell (t0415_B, t0429_A, t0457_A): plywood top on a 2×4 apron,
// 2×3 legs, 1×2 X braces on the outside of three faces
export function pineTable({ w = 1.22, d = 1.22, h = 0.76 } = {}) {
  const g = new THREE.Group(), R = seeded('pineTable', arguments[0]);
  const pine = MAT.wood('#d8bf8c', 'pine', 0.62), top = MAT.wood('#e4d4b2', 'pine', 0.55);
  const tt = 0.019, ax = 0.038, ay = 0.089, lw = 0.064, ld = 0.038;
  B(g, w, tt, d, top, 0, h - tt, 0, { uv: GRAIN('x'), R });
  const lx = w / 2 - 0.02 - lw / 2, lz = d / 2 - 0.02 - ld / 2;
  for (const sz of [-1, 1]) B(g, w - 0.04, ay, ax, pine, 0, h - tt - ay, sz * (d / 2 - 0.02 - ax / 2), { uv: GRAIN('x'), R });
  for (const sx of [-1, 1]) B(g, ax, ay, d - 0.04 - 2 * ax, pine, sx * (w / 2 - 0.02 - ax / 2), h - tt - ay, 0, { uv: GRAIN('z'), R });
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) B(g, lw, h - tt, ld, pine, sx * lx, 0, sz * lz, { uv: GRAIN('y'), R });
  const br = (a, b, spin) => bar(g, a, b, 0.038, 0.019, pine, { R, spin });
  const yb = 0.07, yt = h - tt - ay + 0.02;
  for (const sx of [-1, 1]) {   // ±x faces
    const x = sx * (w / 2 - 0.02 + 0.0095 + 0.001);
    br([x, yb, -lz], [x, yt, lz], PI / 2); br([x + sx * 0.019, yb, lz], [x + sx * 0.019, yt, -lz], PI / 2);
  }
  const z = -(d / 2 - 0.02 + 0.0095 + 0.001);   // back face
  br([-lx, yb, z], [lx, yt, z], 0); br([lx, yb, z - 0.019], [-lx, yt, z - 0.019], 0);
  return g;
}

// ================================================================== storage, bins, cases
// round Brute-style can with venting ribs, handles and a rolled rim, or a rectangular wastebasket (square: true).
// bag: the liner, folded over the rim and hanging outside with irregular folds. New opt: dolly (round can on a
// five-caster dolly, counted in h; the big can by the whiteboard benches, t0157_A, t0201_B).
export function trashCan({ d = 0.5, h = 0.8, color = '#6b7076', bag = '#1b1d20', square = false, dolly = false } = {}) {
  const g = new THREE.Group();
  const pm = pbr(color, { rough: isLight(color) ? 0.38 : 0.55, map: grainTex('plastic') });
  const y0 = dolly && !square ? 0.1 : 0, H = h - y0;
  let a, b, r, prof;
  if (square) {
    a = d / 2 - (bag ? 0.02 : 0.006); b = d * 0.75 / 2 - (bag ? 0.02 : 0.006); r = Math.min(0.03, b * 0.3);
    const tp = Math.min(0.025, r * 0.8);
    prof = [[-tp, 0, 0, 0], [-tp, 0], [-tp + 0.004, 0.006], [-0.002, H - 0.022], [0.005, H - 0.02], [0.006, H - 0.006], [0.002, H], [-0.004, H], [-0.006, H - 0.012], [-tp - 0.003, 0.01], [-tp - 0.003, 0.01, 0, 0]];
  } else {
    a = b = r = d / 2 - (bag ? 0.02 : 0.002);
    prof = [[-r, 0.014], [-0.05, 0.014], [-0.048, 0.004], [-0.044, 0], [-0.038, 0], [-0.034, 0.012], [-0.032, 0.05], [-0.027, 0.056], [-0.027, 0.075], [-0.031, 0.081],
      [-0.012, H - 0.06], [-0.006, H - 0.05], [0.0, H - 0.04], [0.004, H - 0.02], [0.002, H - 0.004], [-0.004, H], [-0.012, H], [-0.016, H - 0.012], [-0.044, 0.03], [-r, 0.03]];
  }
  put(g, scaleUV(ring(a, b, r, prof, { cs: square ? 4 : 10 }), 0.25), pm, 0, y0, 0);
  if (!square) {
    const draft = Math.atan2(0.02, H - 0.14);
    for (let k = 0; k < 4; k++) {   // venting channels
      const ang = PI / 4 + k * PI / 2, rg = new THREE.Group(); rg.rotation.y = ang; rg.position.y = y0; g.add(rg);
      const rib = B(rg, 0.045, H - 0.17, 0.014, pm, 0, 0.08, r - 0.022, { r: 0.005 });
      rib.rotation.x = draft;
    }
    for (const ang of [0, PI]) {   // moulded handles under the rim
      const rg = new THREE.Group(); rg.rotation.y = ang + PI / 2; rg.position.y = y0; g.add(rg);
      B(rg, 0.17, 0.03, 0.04, pm, 0, H - 0.085, r - 0.004, { r: 0.01 });
    }
    if (dolly) {
      const dm = MAT.nylon('#1c1d20');
      put(g, ring(d / 2, d / 2, d / 2, [[0.005, 0.062], [0.005, 0.1], [0.005, 0.1], [-0.06, 0.1], [-0.06, 0.1], [-0.06, 0.062], [-0.06, 0.062], [0.005, 0.062]], { cs: 8 }), dm);
      for (let k = 0; k < 5; k++) { const ang = k * TAU / 5 + 0.3, m = put(g, casterGeo(), MAT.nylon('#141518'), (d / 2 - 0.03) * Math.cos(ang), 0, (d / 2 - 0.03) * Math.sin(ang), 0, -ang, 0); m.scale.set(1.15, 0.85, 1.15); }
    }
  }
  if (bag) {
    const f1 = anoise(hashStr('bag' + d + h), 11), f2 = anoise(hashStr('bag2' + d + h), 7), f3 = anoise(hashStr('bag3' + d + h), 5);
    const R0 = Math.min(a, b);
    const bp = [[0.011, H - 0.16], [0.012, H - 0.11], [0.012, H - 0.05], [0.011, H - 0.012], [0.004, H + 0.009], [-0.008, H + 0.008], [-0.016, H - 0.016], [-0.02, H - 0.07], [-R0 * 0.35, H - 0.15], [-R0 * 0.75, H - 0.19], [-R0, H - 0.2, 0, 0]];
    const geo = ring(a, b, r, bp, {
      cs: square ? 4 : 10,
      deform: (v, t, j) => {
        const ang = t * TAU, out = j <= 3 ? (0.008 * Math.pow(f1(t), 2) + 0.004 * f2(t)) * (j === 3 ? 0.4 : 1) : 0;
        v[0] += Math.cos(ang) * out; v[2] += Math.sin(ang) * out;
        if (j === 0) v[1] -= 0.06 * f2(t) + 0.02 * f1(t);
        if (j === 1) v[1] -= 0.03 * f2(t);
        if (j >= 8) v[1] += 0.05 * (f3(t) - 0.5) + 0.03 * (f1(t) - 0.5);
      },
    });
    put(g, scaleUV(geo, 0.3, 0.3), pbr(bag, { rough: 0.62, map: grainTex('bag'), rmap: true, env: 0.7 }), 0, y0, 0);
  }
  return g;
}
// storage tote / tray: tapered rounded box with a stacking lip; optional lid (counted in h)
export function tote({ w = 0.6, d = 0.4, h = 0.33, color = '#2f6fbf', lid = true } = {}) {
  const g = new THREE.Group();
  const pm = pbr(color, { rough: isLight(color) ? 0.4 : 0.5, map: grainTex('plastic') });
  const H = lid ? h - 0.025 : h, r = Math.min(0.045, w / 4, d / 4), tp = Math.min(0.025, r * 0.7), t = 0.004;
  const prof = [[-tp, 0, 0, 0], [-tp, 0], [-tp + 0.004, 0.005], [-0.006, H - 0.03], [0.006, H - 0.028], [0.008, H - 0.012], [0.004, H], [-0.004, H], [-0.007, H - 0.01], [-tp - t, 0.008], [-tp - t, 0.008, 0, 0]];
  put(g, scaleUV(ring(w / 2 - 0.008, d / 2 - 0.008, r, prof, { cs: 4 }), 0.25), pm);
  if (lid) {
    B(g, w, 0.016, d, pm, 0, H - 0.004, 0, { r: 0.008 });
    B(g, w - 0.12, 0.012, d - 0.1, pm, 0, H + 0.01, 0, { r: 0.006 });
  }
  return g;
}
// hard case / small electronics box: shell and lid with a seam, latches and a carrying handle on the front
export function caseBox({ w = 0.4, d = 0.3, h = 0.12, color = '#1f2226', handle = true } = {}) {
  let g = new THREE.Group();
  const pm = MAT.plastic(color, 0.5), dk = pbr(shade(color, 0.35), { rough: 0.7 }), r = Math.min(w, d, h) * 0.14;
  if (handle) {
    const hs = h * 0.6, z0 = -0.014;
    d -= 0.028;
    const body = new THREE.Group(); body.position.z = z0; g.add(body);
    g = body;
    B(g, w, hs - 0.002, d, pm, 0, 0, 0, { r, seg: 2 });
    B(g, w, h - hs - 0.008, d, pm, 0, hs + 0.002, 0, { r, seg: 2 });
    B(g, w - 0.006, 0.006, d - 0.006, dk, 0, hs - 0.004, 0);
    for (const s of [-1, 1]) B(g, w - 2 * r - 0.02, 0.006, Math.min(0.03, d * 0.15), pm, 0, h - 0.0065, s * d * 0.25, { r: 0.002 });   // lid ribs
    const lm = MAT.plastic(shade(color, isLight(color) ? 0.8 : 1.8), 0.45);
    for (const s of [-1, 1]) B(g, Math.min(0.045, w * 0.12), Math.min(0.045, h * 0.42), 0.012, lm, s * w * 0.3, hs - Math.min(0.045, h * 0.42) * 0.55, d / 2, { r: 0.004 });
    const hw = Math.min(0.13, w * 0.36);
    const hg = tube([[-hw / 2, 0, 0], [-hw / 2 + 0.012, 0, 0.022], [hw / 2 - 0.012, 0, 0.022], [hw / 2, 0, 0]], 0.008, { seg: 16, rad: 6, tension: 0.2 });
    hg.scale(1, 1.6, 1);
    put(g, hg, pm, 0, hs - 0.012, d / 2);
    return g.parent;
  } else {
    B(g, w, h, d, pm, 0, 0, 0, { r, seg: 2 });
    const fz = d / 2 + 0.0006, big = h > 0.15;
    B(g, w - 2 * r, 0.003, 0.001, dk, 0, h * (big ? 0.9 : 0.75), fz);
    if (big) { B(g, w * 0.45, h * 0.12, 0.002, pbr('#11161c', { rough: 0.2 }), 0, h * 0.68, fz); cyl(g, 0.005, 0.003, MAT.led('#7dff9a'), w * 0.3, h * 0.62, fz, 10, null, { rx: PI / 2 }); }
    else cyl(g, Math.min(0.004, h * 0.08), 0.002, MAT.led('#ff6a4d'), w * 0.35, h * 0.5, fz, 10, null, { rx: PI / 2 });
  }
  return g;
}
// coat hanging from its hook (origin at the hook, the coat below it): drape with folds, sleeves, collar; a light
// coat gets lab-coat lapels, buttons and pockets, a dark one a zip
export function coat({ color = '#f4f4f2', h = 1.0, w = 0.45 } = {}) {
  const g = new THREE.Group();
  const fm = MAT.fabric(color, 'twill'), lab = isLight(color);
  const f1 = anoise(hashStr('coat' + color + h), 9), f2 = anoise(hashStr('coat2' + color + h), 5);
  const prof = [[0, -h, 0, 0], [0, -h, 0.92, 0.9], [0, -h * 0.72, 0.88, 1], [0, -h * 0.45, 0.86, 1.05], [0, -0.24, 0.84, 1.0], [0, -0.13, 0.78, 0.9], [0, -0.07, 0.6, 0.66], [0, -0.03, 0.3, 0.45], [0, -0.005, 0.08, 0.2], [0, 0, 0, 0]];
  const body = ring(w / 2, 0.07, 0.07, prof, {
    cs: 6,
    deform: (v, t, j) => { const k = clamp((-v[1] - 0.12) / (h - 0.12), 0, 1), a = t * TAU, out = k * (0.014 * f1(t) + 0.008 * f2(t)); v[0] += Math.cos(a) * out; v[2] += Math.sin(a) * out * 1.4; },
  });
  put(g, scaleUV(body, 0.08), fm);
  for (const s of [-1, 1]) {
    const sl = tube([[s * w * 0.33, -0.1, 0.0], [s * w * 0.39, -0.2, 0.02], [s * w * 0.4, -h * 0.4, 0.04], [s * w * 0.37, -h * 0.6, 0.05]], 0.05, { seg: 14, rad: 8 });
    put(g, scaleUV(sl, 0.08), fm);
    cyl(g, 0.046, 0.04, fm, s * w * 0.37, -h * 0.62, 0.05, 10);
  }
  if (lab) {
    for (const s of [-1, 1]) { const l = B(g, 0.07, 0.2, 0.01, fm, s * 0.045, -0.28, 0.07, { r: 0.004 }); l.rotation.z = s * 0.35; }
    for (let i = 0; i < 4; i++) cyl(g, 0.008, 0.004, MAT.plastic('#e8e8e4', 0.3), 0.004, -0.34 - i * 0.15, 0.082, 10, null, { rx: PI / 2 });
    B(g, 0.004, h - 0.36, 0.003, pbr(shade(color, 0.82), { rough: 0.9 }), -0.006, -h + 0.02, 0.078);
    for (const s of [-1, 1]) B(g, 0.13, 0.14, 0.006, fm, s * 0.12, -h * 0.72, 0.082, { r: 0.003 });
  } else {
    B(g, 0.006, h - 0.1, 0.004, MAT.steel('#5b6168', 0.4, 0.6), 0, -h + 0.02, 0.082);
    const col = B(g, 0.16, 0.06, 0.1, fm, 0, -0.07, 0.0, { r: 0.02 });
    col.scale.set(1, 1, 1);
  }
  return g;
}
// backpack standing upright, straps on the back (-z), front pocket on +z
export function backpack({ color = '#1f2226', w = 0.32, d = 0.2, h = 0.45 } = {}) {
  const g = new THREE.Group();
  const fm = MAT.fabric(color, 'nylon'), dk = pbr(shade(color, 0.55), { rough: 0.8 });
  const main = deform(new RoundedBoxGeometry(w, h, d * 0.72, 2, Math.min(0.06, w / 4)), (v) => {
    const yy = v.y / h + 0.5;
    if (yy > 0.7) v.x *= 1 - 0.28 * Math.pow((yy - 0.7) / 0.3, 2);
    if (v.z > 0) v.z += 0.02 * (1 - Math.pow(2 * v.x / w, 2)) * Math.sin(PI * yy);
  });
  projUV(main, { su: 0.05 });
  put(g, main, fm, 0, h / 2, -d * 0.14);
  const pk = deform(new RoundedBoxGeometry(w * 0.76, h * 0.46, d * 0.3, 2, 0.04), (v) => { if (v.z > 0) v.z += 0.012 * (1 - Math.pow(2 * v.x / (w * 0.76), 2)); });
  projUV(pk, { su: 0.05 });
  put(g, pk, fm, 0, h * 0.28, d * 0.27);
  const zip = tube([[-w * 0.44, h * 0.2, 0], [-w * 0.38, h * 0.82, 0], [0, h * 1.0, 0], [w * 0.38, h * 0.82, 0], [w * 0.44, h * 0.2, 0]], 0.005, { seg: 30, rad: 5 });
  put(g, zip, dk, 0, 0, d * 0.22);
  B(g, 0.012, 0.03, 0.006, MAT.plastic('#c0262d', 0.4), w * 0.36, h * 0.78, d * 0.235, { r: 0.002 });
  for (const s of [-1, 1]) {
    const st = tube([[0, h * 0.86, 0], [0, h * 0.7, -0.04], [0, h * 0.35, -0.045], [0, 0.06, -0.01]], 0.017, { seg: 20, rad: 6 });
    st.scale(2.4, 1, 1);
    put(g, st, fm, s * w * 0.26, 0, -d * 0.5 + 0.005);
  }
  const hd = new THREE.TorusGeometry(0.03, 0.008, 6, 12, PI);
  put(g, hd, dk, 0, h - 0.005, -d * 0.14);
  return g;
}

// ================================================================== desk electronics
export function monitor({ w = 0.55 } = {}) {
  const g = new THREE.Group();
  const ph = w * 0.58, y0 = 0.11, bm = MAT.plastic('#141518', 0.45);
  B(g, 0.24, 0.014, 0.17, bm, 0, 0, -0.03, { r: 0.006 });
  const neck = B(g, 0.05, 0.27, 0.024, bm, 0, 0.01, -0.06, { r: 0.008 });
  neck.rotation.x = -0.06;
  B(g, w, ph, 0.016, bm, 0, y0, 0, { r: 0.004 });
  B(g, w * 0.62, ph * 0.6, 0.034, bm, 0, y0 + ph * 0.2, -0.02, { r: 0.012 });
  B(g, w - 0.012, ph - 0.028, 0.002, pbr('#07090c', { rough: 0.14, env: 1.4 }), 0, y0 + 0.02, 0.008, { uv: false });
  B(g, 0.03, 0.005, 0.001, MAT.steel('#a7adb4', 0.3, 0.9), 0, y0 + 0.008, 0.0085);
  B(g, 0.004, 0.004, 0.001, MAT.led('#ffffff'), w / 2 - 0.03, y0 + 0.008, 0.0085);
  return g;
}
export function pcTower({ w = 0.19, h = 0.42, d = 0.42 } = {}) {
  const g = new THREE.Group();
  const bm = MAT.plastic('#17181b', 0.45), pf = pbr('#3a3e44', { rough: 0.5, metal: 0.4, map: perfTex() }), dk = MAT.dark();
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) B(g, 0.03, 0.012, 0.05, MAT.rubber(), sx * (w / 2 - 0.03), 0, sz * (d / 2 - 0.05));
  B(g, w, h - 0.012, d - 0.012, bm, 0, 0.012, -0.006, { r: 0.008 });
  B(g, w, h - 0.012, 0.016, MAT.plastic('#101114', 0.28), 0, 0.012, d / 2 - 0.02, { r: 0.006 });
  const fz = d / 2 - 0.0115;
  B(g, w - 0.04, h * 0.58, 0.004, pf, 0, 0.04, fz, { uv: { su: 0.01 } });
  B(g, w - 0.04, 0.004, 0.003, dk, 0, h * 0.8, fz);
  cyl(g, 0.009, 0.004, MAT.plastic('#2a2d31', 0.3), 0, h - 0.03, fz + 0.001, 16, null, { rx: PI / 2 });
  cyl(g, 0.011, 0.002, MAT.led('#9fd4ff'), 0, h - 0.03, fz, 16, null, { rx: PI / 2 });
  for (const s of [-1, 1]) B(g, 0.014, 0.006, 0.003, dk, s * 0.014, h - 0.065, fz);
  cyl(g, 0.003, 0.003, dk, 0.045, h - 0.062, fz, 8, null, { rx: PI / 2 });
  B(g, 0.002, 0.14, 0.18, pf, -w / 2 - 0.0005, 0.16, 0.04, { uv: { su: 0.01 } });
  B(g, w * 0.7, 0.09, 0.002, pf, 0, h * 0.68, -d / 2 - 0.007, { uv: { su: 0.01 } });
  return g;
}
export function keyboard({ w = 0.44, d = 0.14, color = '#1f2226' } = {}) {
  const g = new THREE.Group();
  const body = deform(new RoundedBoxGeometry(w, 0.018, d, 2, 0.005), (v) => { if (v.y > 0) v.y += 0.007 * (0.5 - v.z / d); });
  projUV(body, { su: 0.1 });
  put(g, body, MAT.plastic(color, 0.5), 0, 0.009, 0);
  const kt = keysTex(), km = kt ? pbr(color, { rough: 0.55, map: kt }) : MAT.plastic(shade(color, 1.3), 0.55);
  const keys = B(g, w - 0.016, 0.005, d - 0.02, km, 0, 0.018, 0.001, { uv: false });
  keys.rotation.x = Math.atan2(0.007, d);
  return g;
}
export function mouse({ color = '#1f2226' } = {}) {
  const g = new THREE.Group();
  const geo = new THREE.SphereGeometry(1, 18, 12), p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const hump = 1 + 0.25 * (-z) - 0.1 * z * z;
    p.setXYZ(i, x * 0.031 * (1 - 0.12 * z), y > 0 ? y * 0.032 * hump : 0, z * 0.054);
  }
  geo.computeVertexNormals();
  put(g, geo, MAT.plastic(color, 0.38));
  cyl(g, 0.0045, 0.008, MAT.rubber('#3a3e44'), 0, 0.034, 0.022, 12, null, { rz: PI / 2 });
  B(g, 0.0012, 0.004, 0.035, MAT.dark(), 0, 0.03, 0.03, { uv: false });
  return g;
}
export function laptop({ w = 0.34, d = 0.24, open = true, color = '#3a3f46' } = {}) {
  const g = new THREE.Group();
  const bm = MAT.plastic(color, 0.38);
  B(g, w, 0.016, d, bm, 0, 0, 0, { r: 0.004 });
  const kt = keysTex();
  B(g, w * 0.86, 0.001, d * 0.42, kt ? pbr(shade(color, 0.7), { rough: 0.6, map: kt }) : MAT.dark(), 0, 0.016, -d * 0.1, { uv: false });
  B(g, w * 0.3, 0.001, d * 0.26, MAT.plastic(shade(color, 1.15), 0.3), 0, 0.016, d * 0.3, { uv: false });
  const lid = new THREE.Group(); lid.position.set(0, 0.016, -d / 2 + 0.004); g.add(lid);
  if (open) {
    lid.rotation.x = -0.28;
    B(lid, w, d, 0.006, bm, 0, 0, 0, { r: 0.003 });
    const dt = desktopTex();
    B(lid, w * 0.93, d * 0.86, 0.001, dt ? pbr('#ffffff', { rough: 0.2, map: dt, emissive: '#ffffff', ei: 0.35, emap: dt }) : pbr('#0e1a2b', { rough: 0.2 }), 0, d * 0.07, 0.0035, { uv: false });
  } else {
    lid.rotation.x = PI / 2;
    B(lid, w, d, 0.006, bm, 0, 0, -0.003, { r: 0.003 });
  }
  return g;
}

// ================================================================== floor things and leaning boards
export function floorMatTile({ w = 0.9, d = 1.2, color = '#6b7076' } = {}) {
  const g = new THREE.Group();
  const t = 0.012, bev = 0.025, geo = new THREE.BoxGeometry(w, t, d), p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) if (p.getY(i) > 0) p.setXYZ(i, p.getX(i) - Math.sign(p.getX(i)) * bev, p.getY(i), p.getZ(i) - Math.sign(p.getZ(i)) * bev);
  geo.computeVertexNormals();
  projUV(geo, { su: 0.06 });
  const m = put(g, geo, pbr(color, { rough: 0.9, map: bubbleTex(), bump: 0.6 }), 0, t / 2, 0);
  m.castShadow = false;
  return g;
}
// yellow-lid cable protector: tapered black ramps, yellow lid in the middle, dovetail ends
export function cableRamp({ l = 0.9, w = 0.25 } = {}) {
  const g = new THREE.Group();
  const sh2 = new THREE.Shape();
  sh2.moveTo(-w / 2, 0); sh2.lineTo(w / 2, 0); sh2.lineTo(w / 2, 0.005); sh2.lineTo(0.06, 0.04); sh2.lineTo(-0.06, 0.04); sh2.lineTo(-w / 2, 0.005); sh2.closePath();
  const geo = new THREE.ExtrudeGeometry(sh2, { depth: l, bevelEnabled: false, steps: 1 });   // scaled to l - 0.05 below
  geo.rotateY(PI / 2); geo.scale((l - 0.05) / l, 1, 1); geo.translate(-(l - 0.05) / 2, 0, 0);
  geo.computeVertexNormals();
  projUV(geo, { su: 0.05, grain: 'z' });
  put(g, geo, pbr('#1d1f22', { rough: 0.75, map: treadTex() }));
  B(g, l - 0.06, 0.007, 0.112, MAT.plastic('#f2c230', 0.5), 0, 0.036, 0, { r: 0.003 });
  for (const s of [-1, 1]) B(g, l - 0.07, 0.0015, 0.004, MAT.dark(), 0, 0.0425, s * 0.03);
  B(g, 0.025, 0.02, 0.07, pbr('#1d1f22', { rough: 0.75 }), l / 2 - 0.0125, 0, 0.05, { r: 0.004 });
  B(g, 0.025, 0.02, 0.07, pbr('#1d1f22', { rough: 0.75 }), -l / 2 + 0.0125, 0, -0.05, { r: 0.004 });
  return g;
}
// boards leaning on a wall (lean = how far the top leans toward -z)
export function panel({ w = 0.5, h = 0.6, t = 0.01, color = '#1f2226', lean = 0.1, n = 1 } = {}) {
  const g = new THREE.Group(), R = rng('panel' + w + h + color + n);
  for (let i = 0; i < n; i++) {
    const c = shade(color, 0.92 + 0.16 * R());
    const m = sh(new THREE.Mesh(projUV(rbox(w - i * 0.01, h - i * 0.015, t, Math.min(0.002, t / 3), 1), { su: 0.3 }, R), pbr(c, { rough: 0.82, map: grainTex('foil') })));
    m.position.set(i * 0.012 - 0.01 * R(), (h - i * 0.015) / 2, lean / 2 + i * (t + 0.004));
    m.rotation.x = -Math.atan2(lean, h);
    m.rotation.y = (R() - 0.5) * 0.04;
    g.add(m);
  }
  return g;
}

// ================================================================== aluminium step ladder (t0509_A, t0517_A)
export function ladder({ h = 1.8, w = 0.5, open = false, color = '#c3c8cd' } = {}) {
  const g = new THREE.Group();
  const al = pbr(color, { rough: 0.34, metal: 0.85 }), cap = MAT.plastic('#3b3f45', 0.5), shoe = MAT.rubber();
  const lean = open ? 0.36 : 0.075, topW = w * 0.82, top = h - 0.04;
  const rail = (a, b) => bar(g, a, b, 0.022, 0.075, al, { r: 0.003, uv: { su: 0.3 } });
  for (const s of [-1, 1]) {
    rail([s * (w / 2 - 0.011), 0.02, lean * 0.7], [s * (topW / 2 - 0.011), top, 0.03]);
    B(g, 0.03, 0.03, 0.08, shoe, s * (w / 2 - 0.011), 0, lean * 0.7, { r: 0.006 });
    bar(g, [s * (w / 2 - 0.015), 0.02, -lean * 1.3], [s * (topW / 2 - 0.015), top - 0.02, -0.05], 0.022, 0.05, al, { r: 0.003, uv: { su: 0.3 } });
    B(g, 0.03, 0.03, 0.05, shoe, s * (w / 2 - 0.015), 0, -lean * 1.3, { r: 0.006 });
    rod(g, [s * (w / 2 - 0.02), h * 0.5, lean * 0.35 + 0.015], [s * (w / 2 - 0.02), h * 0.47, -lean * 0.65 - 0.025], 0.006, al, 6);   // spreader
  }
  const nSteps = Math.max(3, Math.round(h / 0.3) - 1);
  for (let i = 1; i <= nSteps; i++) {
    const y = (i * top) / (nSteps + 1), f = y / top, x = lerp(w, topW, f) - 0.04, z = lerp(lean * 0.7, 0.03, f) + 0.005;
    B(g, x, 0.03, 0.085, al, 0, y - 0.03, z, { r: 0.003 });
    for (let k = 0; k < 3; k++) B(g, x - 0.004, 0.003, 0.005, MAT.dark(), 0, y, z - 0.03 + k * 0.03);
  }
  for (let i = 1; i <= 2; i++) { const y = (i * top) / 3, f = y / top; B(g, lerp(w, topW, f) - 0.05, 0.02, 0.018, al, 0, y, lerp(-lean * 1.3, -0.05, f)); }
  B(g, topW + 0.02, 0.05, 0.2, cap, 0, top - 0.01, -0.01, { r: 0.01 });
  B(g, 0.022, 0.24, 0.002, MAT.plastic('#f2c230', 0.5), w / 2 - 0.02, h * 0.42, lean * 0.7 * 0.6 + 0.024, { uv: false });
  B(g, 0.022, 0.1, 0.002, MAT.plastic('#f4f4f2', 0.5), -w / 2 + 0.02, h * 0.3, lean * 0.7 * 0.7 + 0.024, { uv: false });
  return g;
}

export const BUILDERS = {
  officeChair, labStool, stool, chair, deskTable, sideTable, table, shelfBench, islandBench, labBench, pineTable, woodShelf,
  drawerCabinet, fileCabinet, cabinet, ladder, trashCan, tote, caseBox, coat, backpack, monitor, pcTower, keyboard, mouse,
  laptop, floorMatTile, cableRamp, panel,
};

// extra test cases for asset_preview.html?samples=1
export const SAMPLES = [
  { kind: 'officeChair', opts: { seat: '#6b2a6a', back: '#6b2a6a' }, label: 'officeChair purple' },
  { kind: 'officeChair', opts: { mesh: true, rot: 0.6 }, label: 'officeChair mesh, swivelled' },
  { kind: 'labStool', opts: { back: 'pad' }, label: 'labStool back: pad' },
  { kind: 'labStool', opts: { back: true, h: 0.72 }, label: 'labStool drafting' },
  { kind: 'stool', opts: {}, label: 'stool' },
  { kind: 'chair', opts: { m: 'red' }, label: 'chair' },
  { kind: 'deskTable', opts: { w: 1.1, d: 0.76, h: 0.74, top: '#d9c29a', legs: '#8a929b', base: 'sitstand' }, label: 'deskTable sit-stand' },
  { kind: 'table', opts: { shelf: true }, label: 'table with shelf' },
  { kind: 'labBench', opts: {}, label: 'labBench steel' },
  { kind: 'labBench', opts: { riser: true, base: 'woodCab' }, label: 'labBench riser' },
  { kind: 'drawerCabinet', opts: {}, label: 'drawerCabinet' },
  { kind: 'cabinet', opts: {}, label: 'cabinet' },
  { kind: 'fileCabinet', opts: { style: 'steel', n: 3 }, label: 'fileCabinet steel' },
  { kind: 'trashCan', opts: { d: 0.56, h: 0.8, color: '#5f6369', dolly: true }, label: 'trashCan dolly' },
  { kind: 'trashCan', opts: { d: 0.3, h: 0.45, color: '#8a929b', square: true }, label: 'trashCan square, bagged' },
  { kind: 'tote', opts: {}, label: 'tote lidded' },
  { kind: 'ladder', opts: { open: true }, label: 'ladder open' },
  { kind: 'laptop', opts: {}, label: 'laptop' },
  { kind: 'laptop', opts: { open: false }, label: 'laptop closed' },
];
