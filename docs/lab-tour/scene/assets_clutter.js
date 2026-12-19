// The small, numerous clutter of CB154 (cartons, bags, printed parts, tools, papers, bottles, tubs, coils ...),
// rebuilt to look like the walk frames rather than flat primitives. Same conventions as assets.js / models.js:
// metres, Y up, origin at the centre of the footprint on whatever the object stands on, front facing +Z, and each
// builder takes exactly the opts of the builder it replaces (extra optional opts: `look`, `seed`, `flaps`, and `wide` for tape).
//
// Cheap on purpose (SwiftShader): every object is built from a handful of SHARED materials whose per-part colour
// rides in vertex colours, so one object is usually 1-3 draw calls after populate.js merges it by material. All
// cardboard, paper, tape, labels and prints come from one 1024 px atlas (`paper` / `card` materials, alpha-tested
// so printed ink and stickers are cut-outs, never blended). Everything is deterministic: per-object variation is
// seeded from a hash of the opts.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { mat as mdMat } from './models.js';

const TAU = Math.PI * 2, PI = Math.PI;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const C = (c) => (c instanceof THREE.Color ? c.clone() : new THREE.Color(c));
const shade = (c, k) => C(c).multiplyScalar(k);
const mix = (a, b, t) => C(a).lerp(C(b), t);

// ---------------------------------------------------------------- seeded randomness and noise
function hashStr(s) { let h = 2166136261 >>> 0; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
function mulberry(a) {
  return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const rngFor = (kind, opts) => { const r = mulberry(hashStr(kind + '|' + JSON.stringify(opts || {}))); r(); return r; };
const pick = (r, arr) => arr[Math.floor(r() * arr.length) % arr.length];
const range = (r, a, b) => a + (b - a) * r();
function hash2(ix, iy, s) { let h = Math.imul(ix, 374761393) + Math.imul(iy, 668265263) + Math.imul(s + 1, 1442695041); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
function vnoise(x, y, s = 0, px = 0) {   // value noise, optionally periodic with period px
  let ix = Math.floor(x), iy = Math.floor(y); const fx = x - ix, fy = y - iy;
  const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const w = (i) => (px ? ((i % px) + px) % px : i);
  const a = hash2(w(ix), w(iy), s), b = hash2(w(ix + 1), w(iy), s), c = hash2(w(ix), w(iy + 1), s), d = hash2(w(ix + 1), w(iy + 1), s);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
function fbm(x, y, s = 0, oct = 3) { let f = 0, amp = 0.5, fr = 1; for (let i = 0; i < oct; i++) { f += amp * vnoise(x * fr, y * fr, s + i * 17); fr *= 2; amp *= 0.5; } return f / (1 - Math.pow(0.5, oct)); }

// ---------------------------------------------------------------- colour helpers
function hslOf(c) { const o = {}; C(c).getHSL(o, THREE.SRGBColorSpace); return o; }
const lumOf = (c) => { const k = C(c); return 0.2126 * k.r + 0.7152 * k.g + 0.0722 * k.b; };   // linear
function isKraft(c) { const { h, s, l } = hslOf(c); return h > 0.04 && h < 0.14 && s > 0.18 && s < 0.68 && l > 0.28 && l < 0.76; }
const isDark = (c) => lumOf(c) < 0.03;
function isGrey(c) { const { s } = hslOf(c); return s < 0.12; }

// ---------------------------------------------------------------- textures
const S = 1024;              // atlas size
const R = {};                // atlas regions, canvas px [x, y, w, h]
const reg = (n, x, y, w, h) => { R[n] = [x, y, w, h]; };
reg('KRAFT', 0, 0, 384, 384); reg('SMOOTH', 384, 0, 192, 192); reg('WOOD', 576, 0, 256, 192);
reg('TAPE', 832, 0, 192, 48); reg('FLUTE', 832, 48, 192, 32); reg('TUBE', 832, 80, 192, 112);
reg('PCB', 384, 192, 192, 192); reg('LCD', 576, 192, 128, 48); reg('HOLES', 576, 240, 144, 144);
reg('ARROWS', 720, 192, 112, 112); reg('BMC', 832, 192, 96, 96); reg('HAZARD', 928, 192, 96, 96); reg('ICONS', 720, 304, 304, 80);
reg('SHIP_A', 0, 384, 160, 240); reg('SHIP_B', 160, 384, 224, 128); reg('PART', 160, 512, 224, 112);
reg('FRAGILE', 384, 384, 224, 96); reg('LABEL_T', 384, 480, 224, 80); reg('AMAZON', 384, 560, 224, 96);
reg('PRINT_BIG', 608, 384, 416, 176); reg('PROD_W', 608, 560, 416, 56); reg('PROD_L', 608, 616, 416, 40);
reg('TEXT_PAGE', 0, 624, 224, 288); reg('APRILTAG', 224, 656, 288, 208); reg('BOTTLE_L', 512, 656, 256, 112); reg('CAN', 768, 656, 256, 112);
reg('POUCH', 512, 768, 160, 160); reg('BAGPRINT', 672, 768, 160, 160); reg('SCRIBBLE', 832, 768, 192, 64); reg('KEYS', 832, 832, 192, 96);
reg('WHITE', 0, 992, 32, 32); reg('REG', 32, 912, 384, 112); reg('SPOOL', 416, 928, 192, 96);
// uv rect [u0, v0, u1, v1] of a region (inset so mip level 0 never samples a neighbour)
function uvr(n, ins = 2) { const [x, y, w, h] = R[n]; return [(x + ins) / S, 1 - (y + h - ins) / S, (x + w - ins) / S, 1 - (y + ins) / S]; }
// a seeded sub-window (fractions fw x fh of the region), so faces of different sizes keep the same texel density
function win(n, fw, fh, r) {
  const [u0, v0, u1, v1] = uvr(n, 3); fw = clamp(fw, 0.12, 1); fh = clamp(fh, 0.12, 1);
  const ou = r() * (1 - fw), ov = r() * (1 - fh);
  return [u0 + (u1 - u0) * ou, v0 + (v1 - v0) * ov, u0 + (u1 - u0) * (ou + fw), v0 + (v1 - v0) * (ov + fh)];
}
function sub(n, fx0, fy0, fx1, fy1) {   // fractional sub-rect, fy measured from the TOP of the region
  const [x, y, w, h] = R[n];
  return [(x + w * fx0 + 1) / S, 1 - (y + h * fy1 - 1) / S, (x + w * fx1 - 1) / S, 1 - (y + h * fy0 + 1) / S];
}

let _atlas = null;
function atlas() {
  if (_atlas) return _atlas;
  const cv = document.createElement('canvas'); cv.width = cv.height = S;
  const x = cv.getContext('2d', { willReadFrequently: true });
  drawAtlas(x);
  const img = x.getImageData(0, 0, S, S).data, out = new Uint8Array(S * S * 4);
  for (let row = 0; row < S; row++) {
    const src = row * S * 4, dst = (S - 1 - row) * S * 4;   // flip: canvas top row -> v = 1
    for (let i = 0; i < S * 4; i += 4) {
      const a = img[src + i + 3];
      if (a < 255) { out[dst + i] = out[dst + i + 1] = out[dst + i + 2] = 255; }   // ink cut-outs: white under alpha, no dark fringes
      else { out[dst + i] = img[src + i]; out[dst + i + 1] = img[src + i + 1]; out[dst + i + 2] = img[src + i + 2]; }
      out[dst + i + 3] = a;
    }
  }
  const t = new THREE.DataTexture(out, S, S, THREE.RGBAFormat);
  t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  _atlas = t;
  return t;
}
function dataTex(data, w, h, srgb) {
  const t = new THREE.DataTexture(data, w, h, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.needsUpdate = true;
  return t;
}
function heightToNormal(hgt, N, k) {
  const d = new Uint8Array(N * N * 4);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const hx = hgt[y * N + ((x + 1) % N)] - hgt[y * N + ((x + N - 1) % N)], hy = hgt[((y + 1) % N) * N + x] - hgt[((y + N - 1) % N) * N + x];
    let nx = -hx * k, ny = -hy * k, nz = 1; const L = Math.hypot(nx, ny, nz); nx /= L; ny /= L; nz /= L;
    const o = (y * N + x) * 4; d[o] = (nx * 0.5 + 0.5) * 255; d[o + 1] = (ny * 0.5 + 0.5) * 255; d[o + 2] = (nz * 0.5 + 0.5) * 255; d[o + 3] = 255;
  }
  return d;
}
let _wrinkle = null, _bubble = null, _layer = null;
function wrinkleTex() {   // tileable creases (poly bags, foil): elongated ridges plus a soft undulation
  if (_wrinkle) return _wrinkle;
  const N = 256, hgt = new Float32Array(N * N), r = mulberry(99);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) hgt[y * N + x] = 1.5 * (vnoise(x / 32, y / 32, 3, 8) - 0.5);
  for (let k = 0; k < 90; k++) {
    const x0 = r() * N, y0 = r() * N, a = r() * PI, L = 15 + r() * 80, wd = 1.2 + r() * 3.5, amp = (r() < 0.5 ? -1 : 1) * (0.3 + r() * 0.9);
    const dx = Math.cos(a), dy = Math.sin(a), pad = Math.ceil(wd * 3);
    const xa = Math.floor(Math.min(x0, x0 + dx * L)) - pad, xb = Math.ceil(Math.max(x0, x0 + dx * L)) + pad;
    const ya = Math.floor(Math.min(y0, y0 + dy * L)) - pad, yb = Math.ceil(Math.max(y0, y0 + dy * L)) + pad;
    for (let py = ya; py <= yb; py++) for (let px = xa; px <= xb; px++) {
      const qx = px - x0, qy = py - y0, t = clamp(qx * dx + qy * dy, 0, L), ex = qx - dx * t, ey = qy - dy * t;
      const taper = Math.sin((t / L) * PI);
      hgt[(((py % N) + N) % N) * N + (((px % N) + N) % N)] += amp * taper * Math.exp(-(ex * ex + ey * ey) / (2 * wd * wd));
    }
  }
  _wrinkle = dataTex(heightToNormal(hgt, N, 1.4), N, N, false);
  return _wrinkle;
}
function bubbleTex() {   // bubble wrap: 4 x 4 bubbles per tile, offset rows
  if (_bubble) return _bubble;
  const N = 128, P = 32, Rb = 13, hgt = new Float32Array(N * N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    let best = 0;
    for (let row = -1; row <= 4; row++) for (let col = -1; col <= 4; col++) {
      const cx = col * P + (row % 2 ? P / 2 : 0) + P / 2, cy = row * P + P / 2;
      const ddx = ((x - cx + N * 1.5) % N) - N / 2, ddy = ((y - cy + N * 1.5) % N) - N / 2, dd = Math.hypot(ddx, ddy);
      if (dd < Rb) best = Math.max(best, Math.sqrt(1 - (dd / Rb) ** 2) * 7);
    }
    hgt[y * N + x] = best;
  }
  _bubble = dataTex(heightToNormal(hgt, N, 0.5), N, N, false);
  return _bubble;
}
function layerTex() {    // a hint of 3-D-print layer lines: alternating rows, repeated along v
  if (_layer) return _layer;
  const W = 4, H = 64, d = new Uint8Array(W * H * 4), r = mulberry(7);
  for (let y = 0; y < H; y++) { const v = Math.min(255, 238 + (y % 2) * 13 + Math.floor(r() * 5)); for (let x = 0; x < W; x++) { const o = (y * W + x) * 4; d[o] = d[o + 1] = d[o + 2] = v; d[o + 3] = 255; } }
  _layer = dataTex(d, W, H, true);
  return _layer;
}

// ---------------------------------------------------------------- the atlas artwork
const FONT = '"DejaVu Sans", "Liberation Sans", Arial, sans-serif';
function drawAtlas(x) {
  const r = mulberry(12345);
  const box = (n) => R[n];
  const clip = (n, f) => { const [a, b, w, h] = box(n); x.save(); x.beginPath(); x.rect(a, b, w, h); x.clip(); f(a, b, w, h); x.restore(); };
  const fill = (n, c) => { const [a, b, w, h] = box(n); x.fillStyle = c; x.fillRect(a, b, w, h); };
  const lines = (a, b, w, h, { n = 6, col = '#555', lh = 0.5, min = 0.4, rr = r } = {}) => {   // fake text: rows of short word bars
    const step = h / n; x.fillStyle = col;
    for (let i = 0; i < n; i++) {
      let px = a; const end = a + w * (min + (1 - min) * rr()), y = b + i * step + step * (1 - lh) / 2;
      while (px < end) { const ww = (3 + rr() * 9) * step * lh * 0.55; x.fillRect(px, y, Math.min(ww, end - px), step * lh); px += ww + step * lh * 0.45; }
    }
  };
  const barcode = (a, b, w, h, col = '#111') => { let px = a; x.fillStyle = col; while (px < a + w - 2) { const ww = 1 + Math.floor(r() * 3); if (r() > 0.42) x.fillRect(px, b, ww, h); px += ww; } };
  const text = (s, px, py, size, col, { weight = 'bold', align = 'left', base = 'alphabetic', maxW = 0, font = FONT } = {}) => {
    x.font = `${weight} ${size}px ${font}`; x.fillStyle = col; x.textAlign = align; x.textBaseline = base;
    if (maxW) x.fillText(s, px, py, maxW); else x.fillText(s, px, py);
  };
  const pix = (n, f) => {   // per-pixel fill: f(i, j, w, h) -> [r, g, b]
    const [a, b, w, h] = box(n), img = x.createImageData(w, h), p = img.data;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const c = f(i, j, w, h), o = (j * w + i) * 4; p[o] = clamp(c[0], 0, 255); p[o + 1] = clamp(c[1], 0, 255); p[o + 2] = clamp(c[2], 0, 255); p[o + 3] = 255; }
    x.putImageData(img, a, b);
  };
  // kraft board (near white: the box colour comes from vertex colours): mottling, fibres, faint vertical flutes
  pix('KRAFT', (i, j) => { const v = 246 + (fbm(i / 45, j / 45, 7) - 0.5) * 20 + (vnoise(i / 2.5, j / 2.5, 9) - 0.5) * 7 + Math.sin((i / 7) * TAU) * 2.2; return [v + 2, v, v - 3]; });
  clip('KRAFT', (a, b, w, h) => {
    for (let k = 0; k < 1400; k++) { x.strokeStyle = r() < 0.55 ? 'rgba(80,50,20,0.10)' : 'rgba(255,255,255,0.22)'; x.lineWidth = 0.7; const an = r() * TAU, L = 2 + r() * 7, px = a + r() * w, py = b + r() * h; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(an) * L, py + Math.sin(an) * L); x.stroke(); }
    for (let k = 0; k < 7; k++) { const g = x.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, 'rgba(90,60,30,0.10)'); g.addColorStop(1, 'rgba(90,60,30,0)'); x.save(); x.translate(a + r() * w, b + r() * h); x.scale(10 + r() * 40, 6 + r() * 25); x.fillStyle = g; x.beginPath(); x.arc(0, 0, 1, 0, TAU); x.fill(); x.restore(); }
  });
  pix('SMOOTH', (i, j) => { const v = 249 + (fbm(i / 30, j / 30, 4) - 0.5) * 8; return [v, v, v]; });
  pix('WOOD', (i, j) => { const n = fbm(i / 60, j / 14, 11), g = Math.sin((j + n * 40) / 5.5) * 0.5 + 0.5, v = 232 + g * 18 + (vnoise(i / 2, j / 1.5, 2) - 0.5) * 8; return [v + 4, v, v - 8]; });
  pix('TAPE', (i, j, w, h) => { const e = Math.min(j, h - 1 - j) < 2 ? -32 : 0, v = 226 + (vnoise(i / 30, j / 1.6, 5) - 0.5) * 34 + (Math.abs(j - h * 0.35) < 3 ? 18 : 0) + e; return [v, v, v]; });
  pix('FLUTE', (i, j, w, h) => { const y = h / 2 + Math.sin((i / 12) * TAU) * h * 0.33, dd = Math.abs(j - y), liner = j < 3 || j > h - 4; return liner || dd < 2.2 ? [252, 252, 252] : [190, 190, 190]; });
  pix('TUBE', (i, j, w, h) => { let v = 244 + (fbm(i / 25, j / 25, 21) - 0.5) * 16; const s = ((i * 0.9 + j * 1.0) % 28 + 28) % 28; if (s < 1.6) v -= 40; else if (s < 3.2) v += 8; return [v + 2, v, v - 3]; });
  // PCB: traces and pads, light on mid grey (tinted green by the board colour)
  fill('PCB', 'rgb(176,176,176)');
  clip('PCB', (a, b, w, h) => {
    x.strokeStyle = 'rgb(214,214,214)'; x.lineWidth = 2;
    for (let k = 0; k < 60; k++) { let px = a + Math.floor(r() * 24) * 8, py = b + Math.floor(r() * 24) * 8; x.beginPath(); x.moveTo(px, py); for (let s = 0; s < 3; s++) { if (r() < 0.5) px += (r() < 0.5 ? -1 : 1) * 8 * Math.ceil(r() * 6); else py += (r() < 0.5 ? -1 : 1) * 8 * Math.ceil(r() * 6); x.lineTo(px, py); } x.stroke(); }
    x.fillStyle = 'rgb(240,240,240)'; for (let k = 0; k < 90; k++) x.fillRect(a + Math.floor(r() * 46) * 4, b + Math.floor(r() * 46) * 4, 3, 3);
  });
  // balance / meter LCD
  fill('LCD', '#18221e'); clip('LCD', (a, b, w, h) => { text('0.00', a + w * 0.86, b + h * 0.78, h * 0.62, '#9fe0b8', { align: 'right', font: '"DejaVu Sans Mono", monospace' }); text('g', a + w * 0.9, b + h * 0.78, h * 0.32, '#9fe0b8'); });
  // perforation grid (ink)
  clip('HOLES', (a, b, w, h) => { x.fillStyle = '#fff'; for (let i = 0; i < 12; i++) for (let j = 0; j < 12; j++) { x.beginPath(); x.arc(a + (i + 0.5) * w / 12, b + (j + 0.5) * h / 12, 3.2, 0, TAU); x.fill(); } });
  // "this way up" arrows (ink)
  clip('ARROWS', (a, b, w, h) => {
    x.fillStyle = '#fff';
    for (const cx of [a + w * 0.3, a + w * 0.7]) { x.beginPath(); x.moveTo(cx, b + h * 0.08); x.lineTo(cx + w * 0.17, b + h * 0.36); x.lineTo(cx + w * 0.06, b + h * 0.36); x.lineTo(cx + w * 0.06, b + h * 0.78); x.lineTo(cx - w * 0.06, b + h * 0.78); x.lineTo(cx - w * 0.06, b + h * 0.36); x.lineTo(cx - w * 0.17, b + h * 0.36); x.closePath(); x.fill(); }
    x.fillRect(a + w * 0.1, b + h * 0.84, w * 0.8, h * 0.07);
  });
  // box maker's certificate stamp (ink)
  clip('BMC', (a, b, w, h) => {
    const cx = a + w / 2, cy = b + h / 2; x.strokeStyle = '#fff'; x.lineWidth = 3; x.beginPath(); x.arc(cx, cy, w * 0.45, 0, TAU); x.stroke(); x.lineWidth = 1.6; x.beginPath(); x.arc(cx, cy, w * 0.3, 0, TAU); x.stroke();
    for (let k = 0; k < 22; k++) { const an = (k / 22) * TAU; x.fillStyle = '#fff'; x.fillRect(cx + Math.cos(an) * w * 0.37 - 2, cy + Math.sin(an) * w * 0.37 - 2, 4, 4); }
    lines(cx - w * 0.2, cy - h * 0.18, w * 0.4, h * 0.36, { n: 4, col: '#fff', min: 0.8 });
  });
  // hazard diamond (full colour, cut out)
  clip('HAZARD', (a, b, w, h) => {
    const cx = a + w / 2, cy = b + h / 2, s = w * 0.47;
    const dia = (k, col) => { x.fillStyle = col; x.beginPath(); x.moveTo(cx, cy - s * k); x.lineTo(cx + s * k, cy); x.lineTo(cx, cy + s * k); x.lineTo(cx - s * k, cy); x.closePath(); x.fill(); };
    dia(1, '#c62828'); dia(0.86, '#ffffff'); x.fillStyle = '#111';
    x.beginPath(); x.moveTo(cx, cy - s * 0.55); x.bezierCurveTo(cx + s * 0.3, cy - s * 0.2, cx + s * 0.2, cy + s * 0.1, cx, cy + s * 0.15); x.bezierCurveTo(cx - s * 0.25, cy + s * 0.1, cx - s * 0.25, cy - s * 0.25, cx, cy - s * 0.55); x.fill();
    x.fillRect(cx - s * 0.3, cy + s * 0.22, s * 0.6, s * 0.07);
  });
  // handling icons: umbrella, glass, arrows (ink)
  clip('ICONS', (a, b, w, h) => {
    x.strokeStyle = '#fff'; x.fillStyle = '#fff'; x.lineWidth = 4;
    const s = h * 0.8, y0 = b + h * 0.1;
    x.strokeRect(a + 6, y0, s, s); x.beginPath(); x.arc(a + 6 + s / 2, y0 + s * 0.5, s * 0.32, PI, TAU); x.fill(); x.fillRect(a + 4 + s / 2, y0 + s * 0.5, 4, s * 0.32);
    const g0 = a + 20 + s; x.strokeRect(g0, y0, s, s); x.beginPath(); x.moveTo(g0 + s * 0.3, y0 + s * 0.15); x.lineTo(g0 + s * 0.7, y0 + s * 0.15); x.lineTo(g0 + s * 0.6, y0 + s * 0.5); x.lineTo(g0 + s * 0.4, y0 + s * 0.5); x.closePath(); x.fill(); x.fillRect(g0 + s * 0.47, y0 + s * 0.5, s * 0.06, s * 0.3); x.fillRect(g0 + s * 0.33, y0 + s * 0.78, s * 0.34, s * 0.05);
    const a0 = a + 34 + 2 * s; x.strokeRect(a0, y0, s, s); for (const cx of [a0 + s * 0.33, a0 + s * 0.67]) { x.beginPath(); x.moveTo(cx, y0 + s * 0.15); x.lineTo(cx + s * 0.12, y0 + s * 0.35); x.lineTo(cx - s * 0.12, y0 + s * 0.35); x.fill(); x.fillRect(cx - s * 0.04, y0 + s * 0.35, s * 0.08, s * 0.4); }
    lines(a0 + s + 14, y0 + s * 0.1, w - (a0 - a) - s - 20, s * 0.8, { n: 4, col: '#fff' });
  });
  // shipping label, 4 x 6 in
  fill('SHIP_A', '#fbfbf8');
  clip('SHIP_A', (a, b, w, h) => {
    lines(a + 8, b + 8, w * 0.55, h * 0.16, { n: 4, col: '#333' });
    x.fillStyle = '#111'; x.fillRect(a + w - 52, b + 8, 44, 44); text('2', a + w - 30, b + 46, 38, '#fbfbf8', { align: 'center' });
    x.fillRect(a + 6, b + h * 0.23, w - 12, 4);
    lines(a + 10, b + h * 0.26, w * 0.7, h * 0.14, { n: 3, col: '#222', lh: 0.6 });
    for (let i = 0; i < 14; i++) for (let j = 0; j < 14; j++) if (r() > 0.5) { x.fillStyle = '#111'; x.fillRect(a + 10 + i * 3.4, b + h * 0.43 + j * 3.4, 3.4, 3.4); }
    lines(a + 66, b + h * 0.43, w - 76, h * 0.18, { n: 4, col: '#333' });
    x.fillStyle = '#111'; x.fillRect(a + 6, b + h * 0.64, w - 12, 3);
    barcode(a + 12, b + h * 0.67, w - 24, h * 0.2);
    lines(a + 20, b + h * 0.89, w - 40, h * 0.07, { n: 1, col: '#333' });
    x.strokeStyle = '#999'; x.lineWidth = 1; x.strokeRect(a + 1.5, b + 1.5, w - 3, h - 3);
  });
  fill('SHIP_B', '#fbfbf8');
  clip('SHIP_B', (a, b, w, h) => { lines(a + 8, b + 8, w * 0.6, h * 0.3, { n: 3, col: '#333' }); barcode(a + 10, b + h * 0.42, w - 20, h * 0.36); lines(a + 30, b + h * 0.82, w - 60, h * 0.12, { n: 1, col: '#333' }); });
  fill('PART', '#fbfbf8');
  clip('PART', (a, b, w, h) => { text('IFA-8765', a + w / 2, b + h * 0.52, h * 0.36, '#151515', { align: 'center', maxW: w - 16 }); lines(a + 14, b + h * 0.64, w - 28, h * 0.26, { n: 2, col: '#444', min: 0.6 }); lines(a + 10, b + 6, w * 0.5, h * 0.14, { n: 1, col: '#555' }); });
  fill('FRAGILE', '#c62828');
  clip('FRAGILE', (a, b, w, h) => {
    x.strokeStyle = '#fff'; x.lineWidth = 3; x.strokeRect(a + 6, b + 6, w - 12, h - 12);
    text('FRAGILE', a + w * 0.6, b + h * 0.66, h * 0.4, '#fff', { align: 'center', maxW: w * 0.66 });
    const gx = a + w * 0.14, gy = b + h * 0.2, s = h * 0.6; x.fillStyle = '#fff'; x.beginPath(); x.moveTo(gx - s * 0.25, gy); x.lineTo(gx + s * 0.25, gy); x.lineTo(gx + s * 0.15, gy + s * 0.45); x.lineTo(gx - s * 0.15, gy + s * 0.45); x.closePath(); x.fill(); x.fillRect(gx - s * 0.04, gy + s * 0.45, s * 0.08, s * 0.35); x.fillRect(gx - s * 0.2, gy + s * 0.78, s * 0.4, s * 0.07);
  });
  fill('LABEL_T', '#ffffff');
  clip('LABEL_T', (a, b, w, h) => { text('ORDER', a + 8, b + h * 0.34, h * 0.26, '#222'); lines(a + 8, b + h * 0.42, w * 0.55, h * 0.5, { n: 3, col: '#333' }); barcode(a + w * 0.64, b + h * 0.16, w * 0.32, h * 0.66, '#222'); });
  clip('AMAZON', (a, b, w, h) => {
    x.strokeStyle = '#fff'; x.fillStyle = '#fff'; x.lineWidth = h * 0.09; x.lineCap = 'round';
    x.beginPath(); x.moveTo(a + w * 0.12, b + h * 0.42); x.quadraticCurveTo(a + w * 0.48, b + h * 0.82, a + w * 0.84, b + h * 0.45); x.stroke();
    x.beginPath(); x.moveTo(a + w * 0.9, b + h * 0.36); x.lineTo(a + w * 0.92, b + h * 0.58); x.lineTo(a + w * 0.76, b + h * 0.5); x.closePath(); x.fill();
    lines(a + w * 0.1, b + h * 0.08, w * 0.8, h * 0.22, { n: 1, col: '#fff', lh: 0.8, min: 0.9 });
  });
  clip('PRINT_BIG', (a, b, w, h) => {
    x.fillStyle = '#fff'; x.fillRect(a + 8, b + 10, h * 0.3, h * 0.3); x.clearRect(a + 8 + h * 0.07, b + 10 + h * 0.07, h * 0.08, h * 0.16); x.clearRect(a + 8 + h * 0.17, b + 10 + h * 0.07, h * 0.06, h * 0.16);
    text('MAKE ANYTHING', a + w / 2, b + h * 0.6, h * 0.24, '#fff', { align: 'center', maxW: w - 16 });
    text('AT HOME', a + w / 2, b + h * 0.88, h * 0.24, '#fff', { align: 'center', maxW: w - 16 });
    lines(a + h * 0.4, b + h * 0.12, w * 0.5, h * 0.14, { n: 2, col: '#fff' });
  });
  clip('PROD_W', (a, b, w, h) => {
    x.fillStyle = '#fff'; x.beginPath(); x.arc(a + h * 0.5, b + h * 0.5, h * 0.38, 0, TAU); x.fill(); x.clearRect(a + h * 0.36, b + h * 0.28, h * 0.28, h * 0.44);
    text('LabLine', a + h * 1.05, b + h * 0.78, h * 0.7, '#fff', { maxW: w * 0.45 }); text('PRO', a + w * 0.62, b + h * 0.78, h * 0.6, '#fff', { weight: '900' });
    x.fillRect(a + w * 0.78, b + h * 0.3, w * 0.2, h * 0.14); x.fillRect(a + w * 0.78, b + h * 0.56, w * 0.14, h * 0.14);
  });
  clip('PROD_L', (a, b, w, h) => lines(a + 6, b + 4, w - 12, h - 8, { n: 2, col: '#fff', min: 0.5 }));
  fill('TEXT_PAGE', '#ffffff');
  clip('TEXT_PAGE', (a, b, w, h) => {
    lines(a + 18, b + 16, w * 0.6, 16, { n: 1, col: '#333', lh: 0.9, min: 1 });
    for (let p = 0; p < 4; p++) lines(a + 18, b + 44 + p * 58, w - 36, 48, { n: 5, col: '#8a8a8a', lh: 0.45, min: 0.7 });
    x.strokeStyle = '#999'; x.lineWidth = 1; x.strokeRect(a + w * 0.55, b + h * 0.72, w * 0.33, h * 0.18); x.beginPath(); x.moveTo(a + w * 0.56, b + h * 0.88); x.lineTo(a + w * 0.65, b + h * 0.8); x.lineTo(a + w * 0.74, b + h * 0.84); x.lineTo(a + w * 0.86, b + h * 0.75); x.stroke();
  });
  fill('APRILTAG', '#ffffff');
  clip('APRILTAG', (a, b, w, h) => {
    const n = 4, m = 3, cw = w / n, ch = h / m, s = Math.min(cw, ch) * 0.62;
    for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) {
      const ox = a + i * cw + (cw - s) / 2, oy = b + j * ch + (ch - s) / 2 - 6, q = s / 8;
      x.fillStyle = '#111'; x.fillRect(ox, oy, s, s); x.fillStyle = '#fff'; x.fillRect(ox + q, oy + q, s - 2 * q, s - 2 * q);
      x.fillStyle = '#111'; for (let u = 0; u < 6; u++) for (let v = 0; v < 6; v++) if (u === 0 || v === 0 || u === 5 || v === 5 || r() > 0.5) x.fillRect(ox + q + u * q, oy + q + v * q, q, q);
      lines(ox, oy + s + 4, s, 8, { n: 1, col: '#999', min: 0.5 });
    }
  });
  fill('BOTTLE_L', '#fbfbf8');
  clip('BOTTLE_L', (a, b, w, h) => {
    lines(a + 10, b + 8, w * 0.55, h * 0.22, { n: 1, col: '#1a1a1a', lh: 0.85, min: 0.85 });
    lines(a + 10, b + h * 0.34, w * 0.62, h * 0.4, { n: 4, col: '#666' });
    barcode(a + 10, b + h * 0.78, w * 0.35, h * 0.16);
    const cx = a + w * 0.83, cy = b + h * 0.48, s = h * 0.3;
    x.fillStyle = '#c62828'; x.beginPath(); x.moveTo(cx, cy - s); x.lineTo(cx + s, cy); x.lineTo(cx, cy + s); x.lineTo(cx - s, cy); x.closePath(); x.fill();
    x.fillStyle = '#fff'; x.beginPath(); x.moveTo(cx, cy - s * 0.8); x.lineTo(cx + s * 0.8, cy); x.lineTo(cx, cy + s * 0.8); x.lineTo(cx - s * 0.8, cy); x.closePath(); x.fill();
    x.fillStyle = '#111'; x.fillRect(cx - s * 0.08, cy - s * 0.45, s * 0.16, s * 0.55); x.fillRect(cx - s * 0.08, cy + s * 0.2, s * 0.16, s * 0.16);
  });
  fill('CAN', '#ffffff');
  clip('CAN', (a, b, w, h) => {
    x.fillStyle = '#20232a'; x.fillRect(a, b + h * 0.08, w, h * 0.06); x.fillRect(a, b + h * 0.86, w, h * 0.06);
    text('BORON NITRIDE', a + w * 0.04, b + h * 0.42, h * 0.2, '#20232a', { maxW: w * 0.55 }); text('SPRAY II', a + w * 0.04, b + h * 0.64, h * 0.16, '#20232a');
    lines(a + w * 0.62, b + h * 0.24, w * 0.34, h * 0.56, { n: 6, col: '#555' }); lines(a + w * 0.04, b + h * 0.7, w * 0.5, h * 0.14, { n: 2, col: '#777' });
  });
  fill('POUCH', '#ffffff');
  clip('POUCH', (a, b, w, h) => {
    x.fillStyle = 'rgb(214,214,214)'; for (let k = 0; k < 6; k++) x.fillRect(a, b + h * 0.012 * k * 1.6, w, h * 0.008);   // crimped seal
    x.fillStyle = 'rgb(92,80,70)'; x.fillRect(a + w * 0.18, b + h * 0.24, w * 0.64, h * 0.1);
    lines(a + w * 0.22, b + h * 0.4, w * 0.56, h * 0.06, { n: 1, col: 'rgb(120,105,92)', lh: 0.8, min: 0.9 });
    x.fillStyle = '#fbfbf8'; x.fillRect(a + w * 0.2, b + h * 0.52, w * 0.6, h * 0.3);
    lines(a + w * 0.24, b + h * 0.55, w * 0.52, h * 0.16, { n: 3, col: '#777' }); barcode(a + w * 0.3, b + h * 0.73, w * 0.4, h * 0.06, '#333');
  });
  fill('BAGPRINT', '#ffffff');
  clip('BAGPRINT', (a, b, w, h) => {
    x.strokeStyle = '#1d3f8f'; x.lineWidth = 6; x.beginPath(); x.arc(a + w * 0.3, b + h * 0.3, h * 0.17, 0, TAU); x.stroke();
    text('G', a + w * 0.3, b + h * 0.38, h * 0.24, '#1d3f8f', { align: 'center' });
    lines(a + w * 0.52, b + h * 0.18, w * 0.42, h * 0.22, { n: 3, col: '#1d3f8f' });
    x.fillStyle = '#e9e9e9'; x.fillRect(a + w * 0.1, b + h * 0.56, w * 0.8, h * 0.34); barcode(a + w * 0.15, b + h * 0.6, w * 0.7, h * 0.16); lines(a + w * 0.15, b + h * 0.78, w * 0.6, h * 0.1, { n: 1, col: '#333' });
  });
  clip('SCRIBBLE', (a, b, w, h) => {
    x.strokeStyle = '#fff'; x.lineWidth = 3.2; x.lineCap = 'round';
    for (let row = 0; row < 2; row++) { let px = a + 8 + r() * 10; const py = b + h * (0.32 + row * 0.38); x.beginPath(); x.moveTo(px, py); while (px < a + w * (0.75 + 0.2 * r())) { px += 4 + r() * 6; x.lineTo(px, py + (r() - 0.5) * h * 0.4); } x.stroke(); }
  });
  fill('KEYS', '#2a2d33');
  clip('KEYS', (a, b, w, h) => { for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) { x.fillStyle = (i + j) % 5 === 0 ? '#3a74d8' : '#d9dadc'; x.fillRect(a + 10 + i * (w - 20) / 4, b + 10 + j * (h - 20) / 3, (w - 20) / 4 - 8, (h - 20) / 3 - 8); } });
  fill('WHITE', '#ffffff');
  // SPARC regulator carton front
  fill('REG', '#15171a');
  clip('REG', (a, b, w, h) => {
    x.fillStyle = '#e9b44c'; x.fillRect(a + 8, b + 8, 64, 22); text('SPARC', a + 40, b + 25, 15, '#15171a', { align: 'center' });
    text('PREMIUM NITROGEN REGULATOR', a + 10, b + h * 0.62, 15, '#f2f2f2', { maxW: w * 0.55 });
    lines(a + 10, b + h * 0.7, w * 0.45, h * 0.18, { n: 2, col: '#9a9ea4' });
    for (let i = 0; i < 4; i++) { x.fillStyle = ['#7a5b3a', '#c8ccd1', '#9a7b4a', '#d0d3d6'][i]; x.fillRect(a + 12 + i * 34, b + 38, 28, 26); }
    for (const [cx, rr] of [[a + w * 0.72, h * 0.3], [a + w * 0.89, h * 0.3]]) {
      const cy = b + h * 0.42; x.fillStyle = '#c9a54a'; x.beginPath(); x.arc(cx, cy, rr + 4, 0, TAU); x.fill(); x.fillStyle = '#f7f7f4'; x.beginPath(); x.arc(cx, cy, rr, 0, TAU); x.fill();
      x.strokeStyle = '#222'; x.lineWidth = 1.5; for (let k = 0; k < 14; k++) { const an = PI * 0.8 + (k / 13) * PI * 1.4; x.beginPath(); x.moveTo(cx + Math.cos(an) * rr * 0.75, cy + Math.sin(an) * rr * 0.75); x.lineTo(cx + Math.cos(an) * rr * 0.92, cy + Math.sin(an) * rr * 0.92); x.stroke(); }
      x.strokeStyle = '#c62828'; x.lineWidth = 2.5; x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx + Math.cos(-0.6) * rr * 0.8, cy + Math.sin(-0.6) * rr * 0.8); x.stroke();
    }
    x.fillStyle = '#c9a54a'; x.fillRect(a + w * 0.74, b + h * 0.72, w * 0.14, h * 0.16);
  });
  // filament spool label / windings (tinted)
  pix('SPOOL', (i, j) => { const v = 236 + ((j % 3) === 0 ? -14 : 6) + (vnoise(i / 6, j, 31) - 0.5) * 10; return [v, v, v]; });
}

// ---------------------------------------------------------------- shared materials (cached at module level)
const MATS = new Map();
function M(name) {
  if (MATS.has(name)) return MATS.get(name);
  const Std = THREE.MeshStandardMaterial;
  let m;
  switch (name) {
    case 'paper': m = new Std({ map: atlas(), vertexColors: true, alphaTest: 0.5, roughness: 0.9 }); break;
    case 'card': m = new Std({ map: atlas(), vertexColors: true, alphaTest: 0.5, roughness: 0.5 }); break;
    case 'plastic': m = new Std({ vertexColors: true, roughness: 0.55 }); break;
    case 'gloss': m = new Std({ vertexColors: true, roughness: 0.24 }); break;
    case 'rubber': m = new Std({ vertexColors: true, roughness: 0.92 }); break;
    case 'metal': m = new Std({ vertexColors: true, roughness: 0.3, metalness: 0.85 }); break;
    case 'glass': m = new Std({ vertexColors: true, roughness: 0.06, metalness: 0.1 }); break;
    case 'pla': m = new Std({ vertexColors: true, map: layerTex(), roughness: 0.5 }); m.userData.uvMode = 'layer'; break;
    case 'poly': m = new Std({ vertexColors: true, roughness: 0.3, normalMap: wrinkleTex(), normalScale: new THREE.Vector2(0.9, 0.9) }); m.userData.uvMode = 'box'; m.userData.uvScale = 0.2; break;
    case 'bubble': m = new Std({ vertexColors: true, roughness: 0.25, normalMap: bubbleTex(), normalScale: new THREE.Vector2(1, 1) }); m.userData.uvMode = 'box'; m.userData.uvScale = 0.055; break;
    case 'foil': m = new Std({ vertexColors: true, roughness: 0.24, metalness: 0.9, normalMap: wrinkleTex(), normalScale: new THREE.Vector2(1.3, 1.3) }); m.userData.uvMode = 'box'; m.userData.uvScale = 0.1; break;
    case 'acrylic': m = new Std({ vertexColors: true, roughness: 0.05, transparent: true, opacity: 0.3, depthWrite: false }); break;
    case 'led': m = mdMat('ledLight'); break;
    default: throw new Error('no material ' + name);
  }
  if (!m.name) m.name = 'clutter-' + name;
  MATS.set(name, m);
  return m;
}

// ---------------------------------------------------------------- kit: collects parts per material, merges at the end
const _m4 = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _v = new THREE.Vector3(), _s = new THREE.Vector3();
function prep(geo) {
  const g = geo.index ? geo.toNonIndexed() : geo.clone();
  g.userData = { ...geo.userData };
  for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(k)) g.deleteAttribute(k);
  if (!g.attributes.normal) g.computeVertexNormals();
  if (!g.attributes.uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2));
  g.morphAttributes = {}; g.clearGroups();
  return g;
}
function paint(g, c, f) {   // uniform vertex colour, optionally scaled per vertex by f(x, y, z)
  const col = C(c), P = g.attributes.position, n = P.count, a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { const k = f ? f(P.getX(i), P.getY(i), P.getZ(i), i) : 1; a[i * 3] = col.r * k; a[i * 3 + 1] = col.g * k; a[i * 3 + 2] = col.b * k; }
  g.setAttribute('color', new THREE.Float32BufferAttribute(a, 3));
  return g;
}
function planarUV(g, mode, sc) {
  const P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv;
  for (let i = 0; i < P.count; i++) {
    const x = P.getX(i), y = P.getY(i), z = P.getZ(i);
    if (mode === 'layer') { U.setXY(i, (x + z) / 0.05, y / 0.0384); continue; }
    const nx = Math.abs(N.getX(i)), ny = Math.abs(N.getY(i)), nz = Math.abs(N.getZ(i));
    if (mode === 'xz' || (mode === 'box' && ny >= nx && ny >= nz)) U.setXY(i, x / sc, z / sc);
    else if (mode === 'box' && nx >= nz) U.setXY(i, z / sc, y / sc);
    else U.setXY(i, x / sc, y / sc);
  }
}
function remapUV(g, [u0, v0, u1, v1]) { const U = g.attributes.uv; for (let i = 0; i < U.count; i++) U.setXY(i, u0 + (u1 - u0) * U.getX(i), v0 + (v1 - v0) * U.getY(i)); g.userData.atlasUV = true; return g; }
function kit() {
  const parts = new Map();
  const K = {
    add(m, geo, o = {}) {
      const g = prep(geo);
      if (o.region) remapUV(g, typeof o.region === 'string' ? uvr(o.region, 3) : o.region);
      else if (m.map === _atlas && !o.keepUV && !geo.userData.atlasUV) remapUV(g, uvr('WHITE', 6));   // never sample the whole atlas
      if (m.vertexColors) { if (o.c !== undefined && o.c !== null) paint(g, o.c, o.f); else if (!g.attributes.color) paint(g, '#ffffff'); }
      else if (g.attributes.color) g.deleteAttribute('color');
      _e.set(o.rx || 0, o.ry || 0, o.rz || 0, o.order || 'XYZ');
      _m4.compose(_v.set(o.x || 0, o.y || 0, o.z || 0), _q.setFromEuler(_e), _s.set(o.sx ?? 1, o.sy ?? 1, o.sz ?? 1));
      g.applyMatrix4(_m4);
      if (o.m4) g.applyMatrix4(o.m4);
      const um = o.uv || m.userData.uvMode;
      if (um) planarUV(g, um, o.uvScale || m.userData.uvScale || 1);
      if (!parts.has(m)) parts.set(m, []);
      parts.get(m).push(g);
      return g;
    },
    // box by its bottom centre (like assets.js bx); r > 0 rounds the edges
    box(m, w, h, d, c, x = 0, y = 0, z = 0, o = {}) {
      const r = o.r || 0, geo = r > 0 ? new RoundedBoxGeometry(w, h, d, o.rs || 1, Math.min(r, w / 2.01, h / 2.01, d / 2.01)) : new THREE.BoxGeometry(w, h, d);
      return K.add(m, geo, { ...o, c, x, y: y + h / 2, z });
    },
    // cylinder by its bottom centre; rotations (rx, rz) turn it about its own centre
    cyl(m, r, h, c, x = 0, y = 0, z = 0, o = {}) {
      return K.add(m, new THREE.CylinderGeometry(o.rTop ?? r, r, h, o.seg || 16, 1, !!o.open), { ...o, c, x, y: y + h / 2, z });
    },
    rod(m, a, b, r, c, seg = 8, rb = null) {
      const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b), L = va.distanceTo(vb);
      _q.setFromUnitVectors(new THREE.Vector3(0, 1, 0), vb.clone().sub(va).normalize());
      const geo = new THREE.CylinderGeometry(rb ?? r, r, L, seg, 1, false);
      const g = prep(geo); if (m.map === _atlas) remapUV(g, uvr('WHITE', 6)); if (m.vertexColors) paint(g, c);
      _m4.compose(va.clone().add(vb).multiplyScalar(0.5), _q, _s.set(1, 1, 1)); g.applyMatrix4(_m4);
      if (m.userData.uvMode) planarUV(g, m.userData.uvMode, m.userData.uvScale || 1);
      if (!parts.has(m)) parts.set(m, []);
      parts.get(m).push(g);
      return g;
    },
    // fit: [w, h, d] re-centres the footprint, puts the bottom at y = 0 and scales the object uniformly down to that
    // box (up to 25 % up as well with `up`); `exact` scales each axis to match instead (by 0.7-1.4x at most), for soft
    // or loose things (bags, coils, open cartons) where a slight stretch does not show
    group({ fit = null, up = false, exact = false } = {}) {
      if (fit) {
        const bb = new THREE.Box3();
        for (const list of parts.values()) for (const g of list) { g.computeBoundingBox(); bb.union(g.boundingBox); }
        const sz = bb.getSize(new THREE.Vector3()), q = [0, 1, 2].map((i) => fit[i] / Math.max(1e-6, sz.getComponent(i)));
        const k = Math.min(up ? 1.25 : 1, ...q), e = q.map((v) => clamp(v, 0.7, 1.4));
        const cx = (bb.min.x + bb.max.x) / 2, cz = (bb.min.z + bb.max.z) / 2, y0 = bb.min.y;
        for (const list of parts.values()) for (const g of list) {
          g.translate(-cx, -y0, -cz);
          if (exact) g.scale(e[0], e[1], e[2]); else if (k !== 1) g.scale(k, k, k);
        }
      }
      const G = new THREE.Group();
      for (const [m, list] of parts) {
        const geo = list.length === 1 ? list[0] : mergeGeometries(list, false);
        if (!geo) { console.error('assets_clutter: merge failed for', m.name); continue; }
        const mesh = new THREE.Mesh(geo, m);
        mesh.castShadow = true; mesh.receiveShadow = true;
        if (m.transparent) mesh.renderOrder = 3;
        G.add(mesh);
      }
      return G;
    },
  };
  return K;
}

// ---------------------------------------------------------------- geometry helpers
// lathe whose profile corners stay sharp (normals shared only where the profile turns by less than smoothDeg).
// profile [[r, y], ...]; normal = (dy, -dr): walk up the outside, in across the top, down the inside.
function latheG(profile, seg = 20, smoothDeg = 40, phi0 = 0, phiLen = TAU) {
  const P = profile, nS = P.length - 1, segN = [], segL = [];
  for (let i = 0; i < nS; i++) { const dr = P[i + 1][0] - P[i][0], dy = P[i + 1][1] - P[i][1], L = Math.hypot(dr, dy); segL.push(L); segN.push(L > 1e-9 ? [dy / L, -dr / L] : [1, 0]); }
  const total = segL.reduce((a, b) => a + b, 0) || 1, cs = Math.cos((smoothDeg * PI) / 180);
  const endN = (i, k) => { const n = segN[i]; if (k < 0 || k >= nS || segL[k] < 1e-9) return n; const m = segN[k]; if (n[0] * m[0] + n[1] * m[1] < cs) return n; const x = n[0] + m[0], y = n[1] + m[1], L = Math.hypot(x, y) || 1; return [x / L, y / L]; };
  const pos = [], nor = [], uv = [], idx = [];
  let acc = 0;
  for (let i = 0; i < nS; i++) {
    if (segL[i] < 1e-9) continue;
    const base = pos.length / 3;
    for (let e = 0; e < 2; e++) {
      const p = P[i + e], n = endN(i, e ? i + 1 : i - 1), v = (acc + (e ? segL[i] : 0)) / total;
      for (let j = 0; j <= seg; j++) { const a = phi0 + (j / seg) * phiLen, s = Math.sin(a), c = Math.cos(a); pos.push(p[0] * s, p[1], p[0] * c); nor.push(n[0] * s, n[1], n[0] * c); uv.push(j / seg, v); }
    }
    for (let j = 0; j < seg; j++) { const a = base + j, b = base + j + 1, c = base + seg + 1 + j, d = base + seg + 2 + j; idx.push(a, c, b, b, c, d); }
    acc += segL[i];
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return fixWinding(g);
}
// make each triangle's winding agree with its vertex normals (so FrontSide culling is right whatever was built)
function fixWinding(g) {
  const P = g.attributes.position, N = g.attributes.normal, I = g.index;
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3();
  for (let t = 0; t < I.count; t += 3) {
    const i0 = I.getX(t), i1 = I.getX(t + 1), i2 = I.getX(t + 2);
    a.fromBufferAttribute(P, i0); b.fromBufferAttribute(P, i1); c.fromBufferAttribute(P, i2);
    const fn = b.sub(a).cross(c.sub(a));
    n.set(N.getX(i0) + N.getX(i1) + N.getX(i2), N.getY(i0) + N.getY(i1) + N.getY(i2), N.getZ(i0) + N.getZ(i1) + N.getZ(i2));
    if (fn.dot(n) < 0) { I.setX(t + 1, i2); I.setX(t + 2, i1); }
  }
  return g;
}
// flat quad w x h in the XY plane facing +Z, centred; uv rect from the atlas; vertex colour `tint`.
// e > 0 adds an inset ring whose outer vertices are darkened by k (soft edge darkening, cartons and paper).
function panelG(w, h, rect, tint, { e = 0, k = 1, curl = 0, curlX = 0 } = {}) {
  e = Math.min(e, w * 0.3, h * 0.3);
  const xs = e > 0 ? [-w / 2, -w / 2 + e, w / 2 - e, w / 2] : [-w / 2, w / 2];
  const ys = e > 0 ? [-h / 2, -h / 2 + e, h / 2 - e, h / 2] : [-h / 2, h / 2];
  const nx = xs.length, ny = ys.length, pos = [], uv = [], col = [], idx = [], t = C(tint);
  const [u0, v0, u1, v1] = rect;
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const fx = (xs[i] + w / 2) / w, fy = (ys[j] + h / 2) / h;
    pos.push(xs[i], ys[j], curl * fy * fy + curlX * fx * fx);
    uv.push(u0 + (u1 - u0) * fx, v0 + (v1 - v0) * fy);
    const edge = e > 0 && (i === 0 || j === 0 || i === nx - 1 || j === ny - 1) ? k : 1;
    col.push(t.r * edge, t.g * edge, t.b * edge);
  }
  for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) { const a = j * nx + i, b = a + 1, c = a + nx, d = c + 1; idx.push(a, b, d, a, d, c); }
  const g = new THREE.BufferGeometry();
  g.userData.atlasUV = true;
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}
// where a decal / panel goes on a face of a w x h x d box standing at the origin: s along the face (left to right
// as seen from outside), t = height of its centre (sides) or distance back from the centre (top)
function faceAt(face, w, h, d, s, t, off = 0.0008, rot = 0) {
  switch (face) {
    case 'front': return { x: s, y: t, z: d / 2 + off, rz: rot };
    case 'back': return { x: -s, y: t, z: -d / 2 - off, ry: PI, rz: rot };
    case 'right': return { x: w / 2 + off, y: t, z: -s, ry: PI / 2, rz: rot };
    case 'left': return { x: -w / 2 - off, y: t, z: s, ry: -PI / 2, rz: rot };
    case 'top': return { x: s, y: h + off, z: -t, rx: -PI / 2, rz: rot };
    default: return { x: s, y: off, z: t, rx: PI / 2, rz: rot };   // bottom
  }
}
const faceSize = (face, w, h, d) => (face === 'front' || face === 'back' ? [w, h] : face === 'top' || face === 'bottom' ? [w, d] : [d, h]);
// a box's six faces as panels on one atlas region (sub-windowed per face, so one texel ~ the same size everywhere)
function panelBox(K, m, w, h, d, tint, r, { region = 'KRAFT', span = 0.55, e = 0.018, k = 0.8, faces = ['front', 'back', 'right', 'left', 'top', 'bottom'], ox = 0, oy = 0, oz = 0, topTint = null } = {}) {
  for (const f of faces) {
    const [fw, fh] = faceSize(f, w, h, d), o = faceAt(f, w, h, d, 0, f === 'top' || f === 'bottom' ? 0 : h / 2, 0);
    o.x += ox; o.y += oy; o.z += oz;
    K.add(m, panelG(fw, fh, win(region, fw / span, fh / span, r), f === 'top' && topTint ? topTint : tint, { e: f === 'bottom' ? 0 : e, k }), o);
  }
}
// soft top surface of a bag lying flat: w x d footprint, peak height h. Returns geometry with colour.
function pillowG(w, d, h, r, o = {}) {
  const { nx = 16, nz = 12, p = 0.55, lumps = 0, lumpAmp = 0.35, wr = 0.12, wrF = 5, zip = 0, seal = 0.012, tint = '#ffffff', content = null, flat = false, rag = 0.04, plateau = 0 } = o;
  const seed = Math.floor(r() * 1e6), L = [];
  for (let i = 0; i < lumps; i++) L.push([range(r, 0.2, 0.8), range(r, 0.2, 0.8), range(r, 0.12, 0.25), range(r, 0.6, 1)]);
  const pos = [], uv = [], col = [], idx = [], t = C(tint), ct = content ? C(content) : null;
  let ymax = 1e-6;
  const hs = [];
  for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) {
    const u = i / nx, v = j / nz;
    const bu = Math.pow(Math.sin(PI * clamp((u - seal / w) / (1 - 2 * seal / w), 0, 1)), p), zv = zip ? clamp((v - seal / d) / (1 - zip - 2 * seal / d), 0, 1) : clamp((v - seal / d) / (1 - 2 * seal / d), 0, 1);
    const bv = Math.pow(Math.sin(PI * zv), p);
    let y = bu * bv * (plateau ? Math.min(1, 1.6 * bu * bv) : 1), lump = 0;
    for (const [lu, lv, lr, la] of L) lump = Math.max(lump, la * Math.exp(-(((u - lu) ** 2 + (v - lv) ** 2) / (lr * lr))));
    y *= 1 + lumpAmp * lump;
    y += wr * bu * bv * (vnoise(u * wrF, v * wrF, seed) - 0.5) * 2 + wr * 0.5 * bu * bv * (vnoise(u * wrF * 2.3, v * wrF * 2.3, seed + 5) - 0.5);
    if (zip && v > 1 - zip - seal / d) y = Math.max(y, 0.1 * Math.sin(PI * clamp((v - (1 - zip - seal / d)) / (zip + seal / d - seal / d), 0, 1)) * bu);
    y = Math.max(0, y);
    hs.push([y, lump]);
    ymax = Math.max(ymax, y);
  }
  for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) {
    const u = i / nx, v = j / nz, [y, lump] = hs[j * (nx + 1) + i];
    const edgeU = Math.min(u, 1 - u), edgeV = Math.min(v, 1 - v), ragged = rag * (vnoise(u * 7, v * 7, seed + 9) - 0.5) * (edgeU < 0.08 || edgeV < 0.08 ? 1 : 0);
    pos.push((u - 0.5) * w * (1 - Math.abs(ragged)), 0.0012 + (y / ymax) * (h - 0.0012), (v - 0.5) * d * (1 - Math.abs(ragged)));
    uv.push(u, v);
    let c = t.clone();
    if (ct && lump > 0.2) c.lerp(ct, clamp((lump - 0.2) * 1.6, 0, 0.8));
    const k = 0.92 + 0.08 * (y / ymax);
    col.push(c.r * k, c.g * k, c.b * k);
  }
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, dd = c + 1; idx.push(a, c, b, b, c, dd); }
  let g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  if (flat) g = g.toNonIndexed();
  g.computeVertexNormals();
  // surface height at (u, v) in [0, 1]^2, for decals that have to lie on the bag
  g.userData.heightAt = (u, v) => {
    const fi = clamp(u, 0, 1) * nx, fj = clamp(v, 0, 1) * nz, i = Math.min(nx - 1, Math.floor(fi)), j = Math.min(nz - 1, Math.floor(fj)), a = fi - i, b = fj - j;
    const Hh = (ii, jj) => 0.0012 + (hs[jj * (nx + 1) + ii][0] / ymax) * (h - 0.0012);
    return lerp(lerp(Hh(i, j), Hh(i + 1, j), a), lerp(Hh(i, j + 1), Hh(i + 1, j + 1), a), b);
  };
  return g;
}
// a small decal that follows a pillow's surface: centre (cu, cv) in uv, size pw x pd metres, turned by rot
function patchG(pg, w, d, cu, cv, pw, pd, rect, tint, rot = 0, lift = 0.0016) {
  const n = 4, pos = [], uv = [], idx = [], [u0, v0, u1, v1] = rect, cs = Math.cos(rot), sn = Math.sin(rot);
  for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) {
    const lx = (i / n - 0.5) * pw, lz = (0.5 - j / n) * pd, x = (cu - 0.5) * w + lx * cs - lz * sn, z = (cv - 0.5) * d + lx * sn + lz * cs;
    pos.push(x, pg.userData.heightAt(x / w + 0.5, z / d + 0.5) + lift, z);
    uv.push(u0 + (u1 - u0) * (i / n), v0 + (v1 - v0) * (j / n));
  }
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, b = a + 1, c = a + n + 1, e = c + 1; idx.push(a, c, b, b, c, e); }
  const g = new THREE.BufferGeometry();
  g.userData.atlasUV = true;
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return paint(fixUp(g), tint);
}
function fixUp(g) {   // patch triangles must face up
  const P = g.attributes.position, I = g.index, a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  for (let t = 0; t < I.count; t += 3) { a.fromBufferAttribute(P, I.getX(t)); b.fromBufferAttribute(P, I.getX(t + 1)); c.fromBufferAttribute(P, I.getX(t + 2)); if (b.sub(a).cross(c.sub(a)).y < 0) { const k = I.getX(t + 1); I.setX(t + 1, I.getX(t + 2)); I.setX(t + 2, k); } }
  g.computeVertexNormals();
  return g;
}
// a stand-up pouch: front and back skins over a gusseted base, sealed flat across the top
function pouchG(w, d, h, r, { nx = 10, ny = 12, tint = '#ffffff', wr = 0.08 } = {}) {
  const seed = Math.floor(r() * 1e6), pos = [], uv = [], col = [], idx = [], t = C(tint);
  for (const side of [1, -1]) {
    const base = pos.length / 3;
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
      const u = i / nx, tt = j / ny, g = tt < 0.62 ? 1 : tt < 0.9 ? Math.cos(((tt - 0.62) / 0.28) * PI / 2) * 0.92 + 0.08 : 0.04;
      const bulge = Math.pow(Math.sin(PI * u), 0.6) * g, wrk = 1 + wr * (vnoise(u * 4, tt * 6, seed + (side > 0 ? 0 : 7)) - 0.5) * 2;
      pos.push((u - 0.5) * w * (1 - 0.05 * tt), tt * h, side * Math.max(0.0008, (d / 2) * bulge * wrk));
      uv.push(side > 0 ? u : 1 - u, tt);
      const k = tt > 0.9 ? 0.82 : 1;
      col.push(t.r * k, t.g * k, t.b * k);
    }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = base + j * (nx + 1) + i, b = a + 1, c = a + nx + 1, dd = c + 1; if (side > 0) idx.push(a, b, dd, a, dd, c); else idx.push(a, dd, b, a, c, dd); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}
// crumpled sheet heap (packing paper, rag): a lumpy, faceted blob filling w x h x d
function crumpleG(w, h, d, r, { detail = 2, amp = 0.28 } = {}) {
  const seed = Math.floor(r() * 1e6);
  let g = new THREE.IcosahedronGeometry(0.5, detail);
  const P = g.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < P.count; i++) {
    v.fromBufferAttribute(P, i);
    const n = v.clone().normalize(), k = 1 + amp * (vnoise(n.x * 3 + 7, n.y * 3 + n.z * 2.1, seed) - 0.5) * 2 + amp * 0.6 * (vnoise(n.z * 7 + 3, n.x * 7 - n.y * 3, seed + 3) - 0.5) * 2;
    v.multiplyScalar(k); P.setXYZ(i, v.x, Math.max(v.y, -0.38), v.z);
  }
  if (g.index) g = g.toNonIndexed();
  g.computeBoundingBox();
  const bb = g.boundingBox, sz = bb.getSize(new THREE.Vector3());
  g.translate(-(bb.min.x + bb.max.x) / 2, -bb.min.y, -(bb.min.z + bb.max.z) / 2);
  g.scale(w / sz.x, h / sz.y, d / sz.z);
  g.computeVertexNormals();
  // spherical uv (for the atlas fibres)
  const U = g.attributes.uv, Q = g.attributes.position;
  for (let i = 0; i < Q.count; i++) U.setXY(i, 0.5 + Math.atan2(Q.getX(i), Q.getZ(i)) / TAU, Q.getY(i) / h);
  return g;
}
// knurled cap: a cylinder whose side alternates in radius
function capG(r, h, n = 24, depth = 0.05) {
  const g = new THREE.CylinderGeometry(r, r, h, n * 2, 1);
  const P = g.attributes.position, cnt = (n * 2 + 1) * 2;
  for (let i = 0; i < cnt; i++) { const j = i % (n * 2 + 1), k = j % 2 ? 1 - depth : 1; P.setX(i, P.getX(i) * k); P.setZ(i, P.getZ(i) * k); }
  g.computeVertexNormals();
  return g;
}
// a tube along points (CatmullRom), for cables, handles, spouts
function tubeG(pts, r, segs = 24, radial = 6, closed = false) {
  return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), closed, 'catmullrom', 0.5), segs, r, radial, closed);
}
// extruded 2-D outline (x, y) lying flat: extruded along +y by t
function flatShapeG(pts, t, holes = []) {
  const sh = new THREE.Shape(pts.map(([a, b]) => new THREE.Vector2(a, b)));
  for (const hp of holes) sh.holes.push(new THREE.Path(hp.map(([a, b]) => new THREE.Vector2(a, b))));
  const g = new THREE.ExtrudeGeometry(sh, { depth: t, bevelEnabled: false, curveSegments: 6 });
  g.rotateX(-PI / 2);   // shape x -> x, shape y -> -z, extrusion -> +y
  return g;
}
const ring = (n, rx, rz, cx = 0, cz = 0, a0 = 0) => Array.from({ length: n }, (_, i) => { const a = a0 + (i / n) * TAU; return [cx + Math.cos(a) * rx, cz + Math.sin(a) * rz]; });

// ================================================================ boxes and cartons
// box: corrugated kraft carton (taped seam, shipping labels, handling prints) or a printed product box, depending
// on `color`; open = true gives an open carton with its four flaps at seeded angles (opt `flaps`: 'up' | 'splay' |
// 'down' | 'in' | 'mixed', or four angles in degrees: 0 = closed, 90 = upright, 180 = flat out, 270 = hanging down).
// `label` is the colour of the sticker on it, `print` the ink colour of a large brand print. Extra: `seed`.
export function box(opts = {}) {
  const { w = 0.4, d = 0.3, h = 0.3, color = '#b68a58', open = false, label = null, print = null } = opts;
  const r = rngFor('box', opts), K = kit(), tint = C(color);
  const look = opts.look || (isKraft(color) ? 'carton' : /^#?(b9bec3|c5cad0|9aa1a9)$/i.test(String(color).replace('#', '')) ? 'metal' : /dfe6ee/i.test(color) ? 'clear' : 'product');
  if (look === 'metal') return metalTray(K, w, d, h, r);
  if (look === 'clear') return open ? clearTray(K, w, d, h, r) : acrylicBox(K, w, d, h, r);
  if (look === 'tissue') return tissueBox(K, w, d, h, tint, label, r);
  if (look === 'product') return productBox(K, w, d, h, tint, label, print, open, r);
  if (open) {   // decor goes on the body, which the flaps leave smaller than w x h x d
    const [bw, bd, bh] = openCarton(K, w, d, h, tint, r, opts.flaps);
    cartonDecor(K, bw, bd, bh, tint, r, { open, label, print });
    return K.group({ fit: [w, h, d], exact: true });
  }
  closedCarton(K, w, d, h, tint, r);
  cartonDecor(K, w, d, h, tint, r, { open, label, print });
  return K.group();
}
function closedCarton(K, w, d, h, tint, r) {
  const P = M('paper');
  panelBox(K, P, w, h, d, tint, r, { topTint: shade(tint, 1.04) });
  // packing tape over the seam where the long flaps meet, wrapping down the two ends
  const alongX = w >= d, L = alongX ? w : d, tw = Math.min(0.048, (alongX ? d : w) * 0.3), wrap = Math.min(0.06, h * 0.35);
  const tt = shade(tint, 0.93), seamR = uvr('TAPE', 2);
  if (r() < 0.9) {
    K.add(P, panelG(L, tw, seamR, tt), { y: h + 0.0009, rx: -PI / 2, rz: alongX ? 0 : PI / 2 });
    for (const s of [1, -1]) K.add(P, panelG(wrap, tw, seamR, tt), alongX ? { x: s * (w / 2 + 0.0009), y: h - wrap / 2, ry: s * PI / 2, rz: PI / 2 } : { z: s * (d / 2 + 0.0009), y: h - wrap / 2, ry: s > 0 ? 0 : PI, rz: PI / 2 });
  } else {   // flaps closed but untaped: the seam line shows
    K.add(P, panelG(L * 0.98, 0.003, uvr('WHITE'), shade(tint, 0.45)), { y: h + 0.0009, rx: -PI / 2, rz: alongX ? 0 : PI / 2 });
  }
}
// The flaps are part of the size: the body is made shorter and narrower by what the flaps add above the rim and
// beyond the walls, so the whole carton, flaps included, keeps the w x h x d it was given. Returns the body [w, d, h].
function openCarton(K, W, D, H, tint, r, flapsOpt) {
  const P = M('paper'), t = 0.005, inner = shade(tint, 0.74);
  // flap angles: 0 = closed, 90 = upright, 180 = flat out, 270 = hanging down the outside
  const style = Array.isArray(flapsOpt) ? null : flapsOpt || pick(r, ['up', 'up', 'up', 'up', 'down', 'down', 'mixed', 'mixed', 'in']);
  const DEG = { up: [84, 97], splay: [115, 165], down: [262, 270], in: [18, 45] };
  const ths = [0, 1, 2, 3].map((i) => {
    if (Array.isArray(flapsOpt)) return ((flapsOpt[i] ?? 90) * PI) / 180;
    const [a, b] = DEG[style === 'mixed' ? pick(r, ['up', 'up', 'down', 'in']) : style] || DEG.up;
    return (range(r, a, b) * PI) / 180;
  });
  let w = W, d = D, h = H, fl = [];
  for (let it = 0; it < 4; it++) {   // flap length depends on the body and the body on the flaps: a few rounds settle it
    const f0 = Math.min(w, d) / 2 - 0.003;
    fl = ths.map((th) => { const sn = Math.sin(th); return sn > 0.05 ? Math.min(f0, (0.38 * H) / sn) : sn < -0.05 ? Math.max(0.01, Math.min(f0, (h - 0.012) / -sn)) : f0; });
    const rise = Math.max(0, ...fl.map((f, i) => f * Math.sin(ths[i]))), reach = fl.map((f, i) => Math.max(0, -f * Math.cos(ths[i])) + (ths[i] > PI ? 0.0045 : 0.0015));
    h = Math.max(H * 0.45, H - rise - (rise > 0 ? 0.003 : 0));
    d = Math.max(D * 0.6, D - 2 * Math.max(reach[0], reach[1]));
    w = Math.max(W * 0.6, W - 2 * Math.max(reach[2], reach[3]));
  }
  // four walls: outside, inside (darker), and the corrugated edge on top
  const walls = [
    { L: w, o: { z: d / 2 }, ry: 0 }, { L: w, o: { z: -d / 2 }, ry: PI },
    { L: d, o: { x: w / 2 }, ry: PI / 2 }, { L: d, o: { x: -w / 2 }, ry: -PI / 2 },
  ];
  for (const wl of walls) {
    const n = new THREE.Vector3(Math.sin(wl.ry), 0, Math.cos(wl.ry));
    K.add(P, panelG(wl.L, h, win('KRAFT', wl.L / 0.55, h / 0.55, r), tint, { e: 0.018, k: 0.8 }), { ...wl.o, y: h / 2, ry: wl.ry });
    K.add(P, panelG(wl.L - 2 * t, h - t, win('KRAFT', wl.L / 0.55, h / 0.55, r), inner, { e: 0.03, k: 0.75 }), { x: (wl.o.x || 0) - n.x * t, y: (h + t) / 2, z: (wl.o.z || 0) - n.z * t, ry: wl.ry + PI });
    K.add(P, panelG(wl.L, t, uvr('FLUTE'), shade(tint, 1.08)), { x: (wl.o.x || 0) - n.x * t / 2, y: h + 0.0003, z: (wl.o.z || 0) - n.z * t / 2, rx: -PI / 2, rz: 0, order: 'YXZ', ry: wl.ry });
  }
  K.add(P, panelG(w - 2 * t, d - 2 * t, win('KRAFT', w / 0.55, d / 0.55, r), shade(tint, 0.55), { e: 0.04, k: 0.7 }), { y: t, rx: -PI / 2 });
  K.add(P, panelG(w, d, win('KRAFT', w / 0.55, d / 0.55, r), tint), { y: 0, rx: PI / 2 });
  // contents: a crumple of packing paper / foam showing below the rim
  if (r() < 0.75) {
    const fill = range(r, 0.45, 0.85) * h, cw = w - 2 * t - 0.01, cd = d - 2 * t - 0.01;
    const kind = r();
    const ct = kind < 0.5 ? mix(tint, '#d9c4a0', 0.5) : kind < 0.8 ? C('#eef0f2') : C('#dfe6ee');
    K.add(kind < 0.8 ? P : M('poly'), crumpleG(cw, Math.min(fill, h * 0.5) + 0.01, cd, r, { detail: 1, amp: 0.35 }), { y: Math.max(t, fill - Math.min(fill, h * 0.5)), c: ct, region: kind < 0.5 ? 'KRAFT' : 'SMOOTH' });
  }
  // flaps: major flaps on the long walls, minor flaps on the short walls, as long as half the short side unless
  // the size leaves less room; upright ones continue the wall, hanging ones are hinged on its outside face
  const sides = [[w, d / 2, 0], [w, d / 2, PI], [d, w / 2, PI / 2], [d, w / 2, -PI / 2]];
  sides.forEach(([L, hw, psi], i) => {
    const th = ths[i], f = fl[i], half = th > PI ? hw + 0.003 : hw - t / 2;
    const major = (L === Math.max(w, d)) !== (w === d && i > 1), curl = range(r, -0.012, 0.012) * (f / 0.15);
    const place = (g, zoff) => { g.translate(0, f / 2, zoff); g.rotateX(th - PI / 2); g.translate(0, h, half); g.rotateY(psi); return g; };
    K.add(P, place(panelG(L - 0.004, f, win('KRAFT', L / 0.55, f / 0.55, r), tint, { e: 0.016, k: 0.82, curl }), 0.0012));
    const back = panelG(L - 0.004, f, win('KRAFT', L / 0.55, f / 0.55, r), shade(tint, 0.8), { curl }); back.rotateY(PI);
    K.add(P, place(back, -0.0012));
    if (major && r() < 0.7) {   // a strip of cut tape left along the free edge
      const tp = panelG(L * range(r, 0.5, 0.95), 0.024, uvr('TAPE', 2), shade(tint, 0.93), { curl: 0 });
      K.add(P, place(tp.translate(range(r, -0.05, 0.05) * L, f / 2 - 0.012, curl + 0.0022), 0));
    }
  });
  return [w, d, h];
}
// labels and prints on cartons: the measured `label` colour first, then seeded handling marks
const LBL = { SHIP_A: [0.1, 0.15], SHIP_B: [0.1, 0.057], PART: [0.1, 0.05] };
function cartonDecor(K, w, d, h, tint, r, { open, label, print }) {
  const P = M('paper'), sides = ['front', 'right', 'left', 'back'], placed = {};
  let n = 0;
  const spot = (face, lw, lh) => {   // random position fully on a face, clear of what is already there: [s, t, scale]
    const [fw, fh] = faceSize(face, w, h, d), k = Math.min(1, (fw * 0.7) / lw, (fh * 0.62) / lh), hw = (lw * k) / 2, hh = (lh * k) / 2;
    for (let tries = 0; tries < 8; tries++) {
      const s = range(r, -1, 1) * Math.max(0, fw / 2 - hw - 0.015);
      const t = clamp(face === 'top' ? range(r, -1, 1) * Math.max(0, fh / 2 - hh - 0.015) : range(r, 0.3, 0.62) * fh, face === 'top' ? -fh / 2 + hh : hh + 0.01, face === 'top' ? fh / 2 - hh : fh - hh - 0.012);
      const clash = (placed[face] || []).some(([s2, t2, w2, h2]) => Math.abs(s - s2) < hw + w2 + 0.006 && Math.abs(t - t2) < hh + h2 + 0.006);
      if (!clash) { (placed[face] = placed[face] || []).push([s, t, hw, hh]); return [s, t, k]; }
    }
    return null;
  };
  const put = (face, region, lw, lh, c, rot = 0) => { const sp = spot(face, lw * 1.08, lh * 1.08); if (!sp) return; const [s, t, k] = sp; K.add(P, panelG(lw * k, lh * k, uvr(region), c), faceAt(face, w, h, d, s, t, 0.0012 + (n++) * 0.0002, rot)); };
  if (print) {   // brand print, big on the front and the right side
    const pc = C(print);
    for (const face of ['front', 'right']) { const [fw, fh] = faceSize(face, w, h, d), pw = fw * 0.82, ph = Math.min(fh * 0.5, pw * 0.42); K.add(P, panelG(pw, ph, uvr('PRINT_BIG', 3), pc), faceAt(face, w, h, d, 0, h * 0.62, 0.001)); (placed[face] = placed[face] || []).push([0, h * 0.62, pw / 2, ph / 2]); }
    put('front', 'SHIP_B', 0.1, 0.057, '#ffffff');
  }
  if (label) {
    const lc = C(label), white = lumOf(lc) > 0.7, red = hslOf(lc).h < 0.03 || hslOf(lc).h > 0.95;
    const face = pick(r, h > Math.max(w, d) * 0.9 ? ['front', 'front', 'right'] : ['front', 'right', 'top']);
    if (white) { const rg = h > Math.max(w, d) * 0.9 ? 'PART' : pick(r, ['SHIP_A', 'SHIP_B', 'PART']); put(face, rg, ...LBL[rg], '#ffffff'); }
    else if (red) put(face === 'top' ? 'front' : face, 'FRAGILE', 0.11, 0.047, '#ffffff');
    else put(face, 'LABEL_T', 0.1, 0.036, lc);
    if (white && r() < 0.5) put(pick(r, sides), 'HAZARD', 0.06, 0.06, '#ffffff', 0);
  } else if (!print && r() < 0.55) {
    const face = open ? pick(r, sides) : pick(r, ['top', 'front', 'right']);
    const rg = pick(r, ['SHIP_A', 'SHIP_B', 'SHIP_A']); put(face, rg, ...LBL[rg], '#ffffff', face === 'top' ? range(r, -0.3, 0.3) : 0);
  }
  const ink = shade(tint, 0.32);
  if (r() < 0.4) put(pick(r, ['right', 'left', 'front']), 'ARROWS', 0.07, 0.07, ink);
  if (r() < 0.3) put(pick(r, ['right', 'left', 'back']), 'BMC', 0.06, 0.06, ink);
  if (r() < 0.3) put(pick(r, ['front', 'right', 'back']), 'ICONS', 0.16, 0.042, ink);
  if (r() < 0.3) put(pick(r, ['front', 'right', open ? 'left' : 'top']), 'SCRIBBLE', 0.12, 0.04, C('#15161a'), range(r, -0.15, 0.15));
}
// printed product box (white board, kit boxes, glove box, tip boxes): smooth card, a colour band and brand print
function productBox(K, w, d, h, tint, label, print, open, r) {
  const Cd = M('card'), dark = lumOf(tint) < 0.08, white = lumOf(tint) > 0.75, size = [w, h, d];
  if (open) [w, d, h] = openCarton(K, w, d, h, tint, r, 'down');
  else panelBox(K, Cd, w, h, d, tint, r, { region: 'SMOOTH', span: 0.4, e: 0.01, k: white ? 0.88 : 0.75 });
  const band = label ? C(label) : white ? C(pick(r, ['#2563eb', '#1f3a8a', '#0f766e', '#334155'])) : shade(tint, 0.62);
  const inkOnBand = lumOf(band) < 0.3 ? C('#ffffff') : C('#15171a');
  const inkOnBody = dark || (!white && lumOf(tint) < 0.25) ? C('#f4f4f2') : white ? band : C('#ffffff');
  const fronts = ['front', 'back', 'right', 'left'];
  for (const face of fronts) {
    const [fw, fh] = faceSize(face, w, h, d);
    if (fw < 0.03 || fh < 0.02) continue;
    const main = face === 'front' || face === 'back';
    if (label || white || dark) {   // a band across the lower part
      const bh = fh * (main ? 0.34 : 0.26);
      K.add(Cd, panelG(fw - 0.002, bh, uvr('SMOOTH', 6), band), faceAt(face, w, h, d, 0, fh * 0.2 + bh / 2, 0.0007));
      if (main) K.add(Cd, panelG(fw * 0.8, bh * 0.5, uvr('PROD_L', 2), inkOnBand), faceAt(face, w, h, d, 0, fh * 0.2 + bh / 2, 0.0011));
    }
    if (main || r() < 0.5) {
      const ww = Math.min(fw * 0.78, fh * 0.42 * (416 / 56) * 0.5), wh = ww * (56 / 416);
      K.add(Cd, panelG(ww, wh, uvr('PROD_W', 2), inkOnBody), faceAt(face, w, h, d, -fw * 0.05, fh * 0.74, 0.0011));
    }
  }
  if (!open) {
    const ww = Math.min(w * 0.7, d * 0.5 * (416 / 56)), wh = ww * (56 / 416);
    K.add(Cd, panelG(ww, wh, uvr('PROD_W', 2), inkOnBody), faceAt('top', w, h, d, 0, 0, 0.0011));
    if (r() < 0.6) K.add(Cd, panelG(Math.min(0.07, w * 0.4), Math.min(0.04, d * 0.3), uvr('SHIP_B'), '#ffffff'), faceAt(pick(r, ['right', 'left']), w, h, d, 0, h * 0.55, 0.0013));
    if (print) K.add(Cd, panelG(w * 0.8, Math.min(h * 0.5, w * 0.35), uvr('PRINT_BIG', 3), print), faceAt('front', w, h, d, 0, h * 0.55, 0.0015));
  }
  return K.group(open ? { fit: size, exact: true } : {});
}
function tissueBox(K, w, d, h, tint, label, r) {   // wipes box: dispenser slot on top with a tissue popping out
  productBox(K, w, d, h, tint, label, null, false, r);
  const P = M('paper'), long = Math.max(w, d), rot = w >= d ? 0 : PI / 2;
  K.add(P, panelG(long * 0.45, Math.min(w, d) * 0.28, uvr('WHITE'), '#3a3f46'), { y: h + 0.0016, rx: -PI / 2, rz: rot });
  const t = crumpleG(long * 0.22, h * 0.45, Math.min(w, d) * 0.16, r, { detail: 1, amp: 0.4 });
  K.add(P, t, { y: h, c: '#f7f7f5', ry: rot, region: 'SMOOTH' });
  return K.group();
}
function metalTray(K, w, d, h, r) {   // folded sheet-metal tray with rods in it
  const Mt = M('metal'), st = C('#b9bec3'), t = 0.0015;
  K.box(Mt, w, t, d, st);
  for (const [x, z, ww, dd] of [[0, d / 2 - t / 2, w, t], [0, -d / 2 + t / 2, w, t], [w / 2 - t / 2, 0, t, d], [-w / 2 + t / 2, 0, t, d]]) K.box(Mt, ww, h, dd, st, x, 0, z);
  const n = 3 + Math.floor(r() * 4);
  for (let i = 0; i < n; i++) { const rr = range(r, 0.005, 0.009), z = range(r, -d / 2 + 0.015, d / 2 - 0.015); K.add(Mt, new THREE.CylinderGeometry(rr, rr, w * range(r, 0.8, 0.97), 10), { c: pick(r, ['#c5cad0', '#9aa1a9', '#d4c39a']), x: 0, y: t + rr + (i % 2) * rr * 1.6, z, rz: PI / 2, ry: range(r, -0.08, 0.08), order: 'YXZ' }); }
  return K.group();
}
function clearTray(K, w, d, h, r) {   // milky divided parts tray with small parts in the cells
  const G = M('gloss'), c = C('#e8edf2'), t = 0.0025;
  K.box(G, w, t, d, c);
  for (const [x, z, ww, dd] of [[0, d / 2 - t / 2, w, t], [0, -d / 2 + t / 2, w, t], [w / 2 - t / 2, 0, t, d], [-w / 2 + t / 2, 0, t, d]]) K.box(G, ww, h, dd, c, x, 0, z);
  const nx = Math.max(2, Math.round(w / 0.06)), nz = Math.max(1, Math.round(d / 0.08));
  for (let i = 1; i < nx; i++) K.box(G, t, h * 0.9, d - 2 * t, c, -w / 2 + (i * w) / nx, 0, 0);
  for (let j = 1; j < nz; j++) K.box(G, w - 2 * t, h * 0.9, t, c, 0, 0, -d / 2 + (j * d) / nz);
  const Pl = M('pla');
  for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) if (r() < 0.6) { const s = range(r, 0.008, 0.016); K.box(Pl, s, s * 0.8, s, pick(r, ['#2f6fe0', '#1f2226', '#c0262d', '#f4f4f2', '#9aa1a9']), -w / 2 + (i + 0.5) * (w / nx) + range(r, -0.01, 0.01), t, -d / 2 + (j + 0.5) * (d / nz), { ry: r() * PI }); }
  return K.group();
}
function acrylicBox(K, w, d, h, r) {   // clear acrylic cube with a blue printed part inside
  const A = M('acrylic'), c = C('#dfe9f2');
  K.box(A, w, h, d, c);
  const G = M('gloss'), e = 0.003;
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) K.box(G, e, h, e, '#f4f7fa', sx * (w / 2 - e / 2), 0, sz * (d / 2 - e / 2));
  for (const y of [0, h - e]) { K.box(G, w, e, e, '#f4f7fa', 0, y, d / 2 - e / 2); K.box(G, w, e, e, '#f4f7fa', 0, y, -d / 2 + e / 2); K.box(G, e, e, d, '#f4f7fa', w / 2 - e / 2, y, 0); K.box(G, e, e, d, '#f4f7fa', -w / 2 + e / 2, y, 0); }
  const Pl = M('pla');
  K.box(Pl, w * 0.6, 0.01, d * 0.6, '#2f6fe0', 0, 0.002, 0, { r: 0.003 });
  K.box(Pl, w * 0.18, h * 0.55, w * 0.18, '#2f6fe0', -w * 0.12, 0.012, 0, { r: 0.004 });
  K.box(Pl, w * 0.3, w * 0.08, w * 0.12, '#2f6fe0', w * 0.02, 0.012 + h * 0.55, 0, { r: 0.003 });
  return K.group();
}
// models.js stand-ins
export function carton({ w = 0.5, d = 0.45, h = 0.36 } = {}) { return box({ w, d, h, color: '#b68a58', open: true }); }
export function crate(opts = {}) {
  const { w = 0.45, d = 0.35, h = 0.3, m = 'cardboard' } = opts;
  if (m === 'cardboard') return box({ w, d, h, color: '#b68a58', seed: opts.seed });
  const K = kit(), r = rngFor('crate', opts), c = mdMat(m).color.clone(), Pm = M('plastic');
  // moulded plastic case: body, lid with a lip, carrying handle, latches
  K.box(Pm, w, h * 0.78, d, c, 0, 0, 0, { r: 0.012 });
  K.box(Pm, w * 1.01, h * 0.04, d * 1.01, shade(c, 0.8), 0, h * 0.76, 0, { r: 0.006 });
  K.box(Pm, w * 0.99, h * 0.18, d * 0.99, shade(c, 1.05), 0, h * 0.8, 0, { r: 0.015 });
  K.add(Pm, tubeG([[-w * 0.18, h * 0.97, 0], [-w * 0.14, h * 1.0 - 0.012, 0], [w * 0.14, h * 1.0 - 0.012, 0], [w * 0.18, h * 0.97, 0]], 0.009, 16, 6), { c: shade(c, 0.6) });
  for (const s of [-1, 1]) K.box(Pm, 0.04, h * 0.12, 0.012, shade(c, 0.55), s * w * 0.3, h * 0.7, d / 2);
  K.add(M('card'), panelG(Math.min(0.12, w * 0.4), Math.min(0.06, h * 0.25), uvr('SHIP_B'), '#ffffff'), faceAt('front', w, h, d, -w * 0.15, h * 0.4, 0.001));
  void r;
  return K.group();
}

// ================================================================ bags
// bag: picks its look from the colour and shape (opt `look` overrides): 'zip' | 'poly' | 'heap' (clear bags of
// parts), 'bubble', 'padded' (yellow envelope), 'mailer' (paper mailer), 'paper' (crumpled packing paper), 'foil',
// 'pouch' (stand-up), 'printed' (white printed sack), 'black' (black poly / filament bag), 'rag', 'glossy'.
const PARTS_COLS = ['#2f6fe0', '#1f2226', '#9aa1a9', '#f4f4f2', '#c0262d', '#e8772e', '#3a3f46'];
function guessBagLook({ w, d, h, color, opacity }, r) {
  const opaque = opacity === 1, standing = h >= 0.75 * Math.max(w, d);
  if (!color) return h >= 0.1 ? 'heap' : r() < 0.6 ? 'zip' : 'poly';
  const { h: hu, s, l } = hslOf(color);
  if (!opaque) {
    if (l > 0.93 && s > 0.1 && hu > 0.5 && hu < 0.7) return 'bubble';
    return h >= 0.1 ? 'heap' : r() < 0.6 ? 'zip' : 'poly';
  }
  if (isKraft(color)) return h >= 0.15 ? 'paper' : 'mailer';
  if (isDark(color)) return 'black';
  if (s < 0.12 && l > 0.6 && l < 0.85) return 'foil';
  if (l > 0.9) return h <= 0.035 ? 'rag' : standing ? 'pouch' : 'printed';
  if (hu > 0.1 && hu < 0.17 && s > 0.5) return standing ? 'pouch' : 'padded';
  return standing ? 'pouch' : 'glossy';
}
export function bag(opts = {}) {
  const { w = 0.25, d = 0.18, h = 0.06, color = null } = opts;
  const r = rngFor('bag', opts), K = kit(), look = opts.look || guessBagLook({ w, d, h, color, opacity: opts.opacity }, r);
  const base = color ? C(color) : null;
  const clearTint = base ? mix('#e6ebf0', base, 0.45) : C('#e6ebf0');
  const P = M('paper'), Cd = M('card'), rot = 0;
  void rot;
  switch (look) {
    case 'heap': {   // two or three flat bags of parts piled on each other, tilted
      const n = h >= 0.11 ? 3 : 2;
      for (let i = 0; i < n; i++) {
        const bw = w * range(r, 0.72, 0.86), bd = d * range(r, 0.7, 0.85), bh = (h / n) * range(r, 0.9, 1.1);
        const content = base && lumOf(base) < 0.4 ? shade(base, 0.5) : C(pick(r, PARTS_COLS)), zipped = r() < 0.6;
        const pg = pillowG(bw, bd, bh, r, { nx: 12, nz: 9, lumps: 2 + Math.floor(r() * 2), lumpAmp: 0.5, wr: 0.16, wrF: 5, zip: zipped ? 0.14 : 0, tint: clearTint, content, p: 0.45 });
        const o = { x: range(r, -1, 1) * (w - bw) / 2, z: range(r, -1, 1) * (d - bd) / 2, y: i ? (i * h) / n - bh * 0.35 : 0, ry: range(r, -0.25, 0.25), rx: i ? range(r, -0.12, 0.12) : 0, rz: i ? range(r, -0.12, 0.12) : 0 };
        K.add(M('poly'), pg, o);
        if (zipped) K.add(M('gloss'), patchG(pg, bw, bd, 0.5, 1 - 0.14 * 0.55, bw * 0.94, 0.004, uvr('WHITE'), pick(r, ['#3b6fd8', '#c33b3b', '#3b6fd8']), 0, 0.0018), o);
      }
      return K.group({ fit: [w, h, d], exact: true });
    }
    case 'zip': case 'poly': {
      const zip = look === 'zip' ? 0.14 : 0;
      const content = base && lumOf(base) < 0.4 ? shade(base, 0.5) : C(pick(r, PARTS_COLS));
      const pg = pillowG(w, d, h, r, { nx: 14, nz: 10, lumps: 2 + Math.floor(r() * 3), lumpAmp: 0.45, wr: 0.16, wrF: 6, zip, tint: clearTint, content, p: 0.5 });
      K.add(M('poly'), pg);
      if (zip) {
        const zc = pick(r, ['#3b6fd8', '#c33b3b', '#f4f4f2', '#3b6fd8']), zz = 0.5 - (zip * 0.55);
        K.add(M('gloss'), patchG(pg, w, d, 0.5, 1 - zip * 0.55, w * 0.94, 0.004, uvr('WHITE'), zc, 0, 0.0018));
        if (r() < 0.5) K.add(P, patchG(pg, w, d, range(r, 0.3, 0.7), 1 - zip - 0.12, Math.min(0.08, w * 0.35), Math.min(0.03, d * 0.18), uvr('WHITE'), '#fbfbfb', 0, 0.0014));
        void zz;
      }
      if (r() < 0.35) K.add(P, patchG(pg, w, d, range(r, 0.35, 0.65), range(r, 0.3, 0.6), 0.07, 0.04, uvr('SHIP_B'), '#ffffff', range(r, -0.4, 0.4)));
      break;
    }
    case 'bubble': {
      const pg = pillowG(w, d, h, r, { nx: 14, nz: 12, lumps: 2, lumpAmp: 0.3, wr: 0.1, tint: C('#eef2f5'), p: 0.45 });
      K.add(M('bubble'), pg);
      K.add(M('poly'), patchG(pg, w, d, 0.5, 0.94, w * 0.98, d * 0.1, [0, 0, 1, 1], '#e8edf2', 0, 0.0008));
      break;
    }
    case 'padded': case 'mailer': {
      const tint = look === 'padded' ? C(color || '#e9c46a') : C(color || '#b68a58');
      const pg = pillowG(w, d, h, r, { nx: 12, nz: 9, p: 0.35, wr: 0.08, lumps: 1, lumpAmp: 0.25, tint, seal: 0.018 });
      remapUV(pg, win('KRAFT', w / 0.55, d / 0.55, r));
      K.add(P, pg);
      K.add(P, patchG(pg, w, d, 0.5, 0.9, w * 0.96, 0.006, uvr('WHITE'), shade(tint, 0.62)));   // the sealed flap's edge
      const lr = look === 'padded' ? 'SHIP_B' : 'SHIP_A', ld = LBL[lr], k = Math.min(1, (w * 0.5) / ld[0], (d * 0.55) / ld[1]);
      K.add(P, patchG(pg, w, d, range(r, 0.55, 0.68), 0.42, ld[0] * k, ld[1] * k, uvr(lr), '#ffffff', range(r, -0.15, 0.15)));
      if (look === 'mailer') K.add(P, patchG(pg, w, d, 0.26, 0.45, w * 0.32, w * 0.32 * (96 / 224), uvr('AMAZON', 3), '#1b2836', 0));
      break;
    }
    case 'paper': {
      const g = crumpleG(w, h, d, r, { detail: 2, amp: 0.32 });
      remapUV(g, win('KRAFT', 1, 1, r));
      K.add(P, g, { c: C(color || '#8a6a48') });
      break;
    }
    case 'foil': {
      const pg = pillowG(w, d, h, r, { nx: 16, nz: 12, p: 0.4, wr: 0.35, wrF: 9, flat: true, tint: C(color || '#c5cad0'), seal: 0.01 });
      K.add(M('foil'), pg);
      if (r() < 0.7) K.add(Cd, patchG(pg, w, d, 0.5, 0.5, w * 0.45, d * 0.35, uvr('BOTTLE_L'), '#ffffff', range(r, -0.1, 0.1), 0.0025));
      break;
    }
    case 'pouch': {
      const g = pouchG(w, d, h, r, { tint: C(color || '#f4f4f2') });
      remapUV(g, uvr('POUCH', 3));
      K.add(Cd, g);
      break;
    }
    case 'printed': {
      const pg = pillowG(w, d, h, r, { nx: 14, nz: 10, p: 0.5, wr: 0.12, lumps: 2, lumpAmp: 0.3, tint: C(color || '#f4f4f2'), seal: 0.015 });
      remapUV(pg, uvr('BAGPRINT', 3));
      K.add(Cd, pg);
      break;
    }
    case 'black': {
      const spool = w > 0.2 && h > 0.08;
      const pg = pillowG(w, d, h, r, { nx: 16, nz: 12, p: spool ? 0.25 : 0.5, plateau: spool ? 1 : 0, lumps: spool ? 0 : 3, lumpAmp: 0.4, wr: 0.18, wrF: 7, tint: C(color || '#1f2226') });
      K.add(M('poly'), pg);
      if (spool) K.add(P, patchG(pg, w, d, 0.5, 0.5, Math.min(w, d) * 0.4, Math.min(w, d) * 0.25, uvr('SHIP_B'), '#ffffff', range(r, -0.2, 0.2), 0.002));
      break;
    }
    case 'rag': {
      const pg = pillowG(w, d, h, r, { nx: 12, nz: 10, p: 0.3, wr: 0.45, wrF: 4, lumps: 2, lumpAmp: 0.5, tint: C(color || '#f4f4f2'), rag: 0.12, flat: true });
      remapUV(pg, uvr('SMOOTH', 4));
      K.add(P, pg);
      break;
    }
    default: {   // 'glossy': a small printed pouch lying flat
      const tint = C(color || '#e8772e');
      const pg = pillowG(w, d, h, r, { nx: 10, nz: 8, p: 0.4, wr: 0.15, tint, seal: Math.min(0.01, w * 0.08) });
      K.add(M('gloss'), pg);
      K.add(Cd, patchG(pg, w, d, 0.5, 0.45, w * 0.7, w * 0.7 * (56 / 416), uvr('PROD_W', 2), '#ffffff', 0, 0.0015));
    }
  }
  return K.group({ fit: [w, h, d], exact: true });   // soft: stretch the last few percent to the given size
}

// ================================================================ sheets
// sheet: paper (a slightly curled stack, printed top sheet), acrylic plate, rubber mat, manila folder, sticky
// notes / slips, printed card; from the colour (opt `look` overrides: 'paper' | 'tags' | 'acrylic' | 'mat' |
// 'folder' | 'slips' | 'card')
export function sheet(opts = {}) {
  const { w = 0.216, d = 0.279, color = '#fafafa', n = 1 } = opts;
  const r = rngFor('sheet', opts), K = kit(), c = C(color), { h: hu, s, l } = hslOf(color);
  const look = opts.look || (isDark(color) ? 'mat' : l > 0.9 && s > 0.1 && hu > 0.5 && hu < 0.7 ? 'acrylic' : hu > 0.08 && hu < 0.17 && s > 0.35 && l < 0.86 ? 'folder'
    : l > 0.88 ? (w >= 0.4 ? 'tags' : 'paper') : Math.max(w, d) <= 0.13 && l > 0.6 ? 'slips' : 'card');
  const P = M('paper');
  if (look === 'paper' || look === 'tags') {
    const cnt = Math.max(1, Math.min(n, 8));
    for (let i = 0; i < cnt; i++) {
      const top = i === cnt - 1, sw = w * range(r, 0.97, 1), sd = d * range(r, 0.97, 1);
      const rect = top ? (look === 'tags' ? uvr('APRILTAG', 3) : uvr('TEXT_PAGE', 3)) : uvr('SMOOTH', 4);
      K.add(P, panelG(sw, sd, rect, top ? c : shade(c, 0.96), { e: 0.006, k: 0.93, curl: range(r, 0, 0.006), curlX: range(r, 0, 0.003) }), { y: 0.0004 + i * 0.0007, rx: -PI / 2, rz: range(r, -0.03, 0.03), x: range(r, -0.006, 0.006), z: range(r, -0.006, 0.006) });
    }
  } else if (look === 'acrylic') {
    for (let i = 0; i < Math.max(1, Math.min(n, 4)); i++) K.box(M('gloss'), w * (1 - i * 0.02), 0.003, d * (1 - i * 0.02), mix(c, '#ffffff', 0.3), range(r, -0.004, 0.004), i * 0.003, range(r, -0.004, 0.004), { ry: range(r, -0.02, 0.02) });
    if (r() < 0.6) K.add(P, panelG(Math.min(0.08, w * 0.3), Math.min(0.05, d * 0.25), uvr('LABEL_T'), '#ffffff'), { x: w * 0.3, y: Math.max(1, Math.min(n, 4)) * 0.003 + 0.0005, z: d * 0.3, rx: -PI / 2 });
  } else if (look === 'mat') {
    K.box(M('rubber'), w, 0.003, d, c, 0, 0, 0, { r: 0.0012 });
    if (n >= 2) K.box(M('gloss'), w * 0.62, 0.003, d * 0.6, '#eef0f2', range(r, -0.02, 0.02), 0.003, range(r, -0.02, 0.02), { ry: range(r, -0.15, 0.15) });
  } else if (look === 'folder') {
    K.add(P, panelG(w, d, win('SMOOTH', 1, 1, r), c, { e: 0.006, k: 0.85 }), { y: 0.0004, rx: -PI / 2 });
    K.add(P, panelG(w * 0.96, d * 0.95, uvr('TEXT_PAGE', 3), '#fbfbf8'), { y: 0.0012, rx: -PI / 2, x: w * 0.03, z: -d * 0.02, rz: range(r, -0.03, 0.03) });
    K.add(P, panelG(w * 0.97, d * 0.9, win('SMOOTH', 1, 1, r), shade(c, 1.02), { e: 0.006, k: 0.85, curl: 0.012 }), { y: 0.0024, rx: -PI / 2, z: d * 0.05 });
    K.add(P, panelG(w * 0.3, d * 0.06, win('SMOOTH', 0.3, 0.1, r), shade(c, 1.02)), { y: 0.0022, rx: -PI / 2, x: -w * 0.25, z: -d * 0.47 });
  } else if (look === 'slips') {
    const pad = r() < 0.5;
    if (pad) {
      K.box(P, w * 0.92, 0.006, d * 0.92, c, 0, 0, 0, { region: 'FLUTE' });
      K.add(P, panelG(w * 0.92, d * 0.92, uvr('SMOOTH', 4), shade(c, 1.05), { curl: 0.006 }), { y: 0.0062, rx: -PI / 2 });
    } else for (let i = 0; i < 3; i++) K.add(P, panelG(w * 0.75, d * 0.72, uvr('SMOOTH', 4), shade(c, 1 - i * 0.03), { e: 0.004, k: 0.9, curl: range(r, 0, 0.004) }), { y: 0.0004 + i * 0.0006, rx: -PI / 2, x: range(r, -w * 0.1, w * 0.1), z: range(r, -d * 0.1, d * 0.1), rz: range(r, -0.25, 0.25) });
  } else {   // printed card / sticker sheet / tag
    const Cd = M('card');
    K.add(Cd, panelG(w, d, uvr('SMOOTH', 4), c, { e: 0.003, k: 0.85, curl: 0.002 }), { y: 0.0005, rx: -PI / 2 });
    if (Math.max(w, d) > 0.1) K.add(Cd, panelG(w * 0.9, d * 0.85, uvr('HOLES', 2), '#ffffff'), { y: 0.0009, rx: -PI / 2 });
    else K.add(Cd, panelG(w * 0.7, d * 0.3, uvr('PROD_L', 2), '#ffffff'), { y: 0.0009, rx: -PI / 2 });
  }
  return K.group();
}

// ================================================================ 3-D-printed parts (and the odd small device)
// printedPart kinds: 'block' (default), 'disc', 'stand', 'gripper', 'rack'. Within 'block' the look follows
// colour and shape (opt `look` overrides): 'bracket' (PLA), 'tray', 'fittings' (metal), 'slab' (phone / remote),
// 'sticks' (USB drives), 'pole', 'wood', 'strip', 'rod', 'device', 'vise', 'mask'; gripper: 'gripper' | 'arm' |
// 'earmuffs'; rack: 'lattice' | 'frame'.
function guessPartLook(kind, w, d, h, color) {
  const dark = isDark(color), grey = isGrey(color), l = hslOf(color).l;
  if (kind === 'disc' || kind === 'stand') return kind;
  if (kind === 'gripper') return dark && w >= 0.15 && h >= 0.12 ? 'earmuffs' : h >= 0.15 && h >= w ? 'arm' : 'gripper';
  if (kind === 'rack') return h >= 0.35 ? 'frame' : 'lattice';
  if (grey && l > 0.55 && l < 0.85) return 'fittings';
  if (isKraft(color) && hslOf(color).l > 0.55) return 'wood';
  if (h <= 0.012 && Math.max(w, d) <= 0.07) return 'sticks';
  if (h <= 0.022 && Math.max(w, d) >= 0.1 && Math.max(w, d) <= 0.2) return 'slab';
  if (h >= 3 * Math.max(w, d)) return 'pole';
  if (Math.max(w, d) >= 4 * Math.min(w, d) && h <= 0.02) return 'strip';
  if (Math.max(w, d) >= 3 * Math.min(w, d)) return 'rod';
  if (grey && l > 0.35 && l < 0.85 && w >= 0.15) return 'vise';
  if (dark && w >= 0.12 && h >= 0.07 && d >= 0.08) return 'mask';
  if (h <= 0.5 * Math.min(w, d)) return 'tray';
  if (dark || l > 0.9) return 'device';
  return 'bracket';
}
export function printedPart(opts = {}) {
  const { w = 0.08, h = 0.05, color = '#2f6fe0', kind = 'block' } = opts;
  const d = opts.d ?? (kind === 'disc' ? w : 0.06);
  const r = rngFor('printedPart', opts), K = kit(), c = C(color), look = opts.look || guessPartLook(kind, w, d, h, color);
  const Pl = M('pla'), Pm = M('plastic'), Mt = M('metal'), hole = shade(c, 0.28), dk = '#1f2226';
  const holeAt = (x, y, z, rr, face = 'top') => {   // a dark disc on a face (screw holes)
    const o = face === 'top' ? { x, y: y + 0.0004, z, rx: -PI / 2 } : face === 'front' ? { x, y, z: z + 0.0004 } : { x: x + 0.0004, y, z, ry: PI / 2 };
    K.add(Pl, new THREE.CircleGeometry(rr, 10), { ...o, c: hole });
  };
  switch (look) {
    case 'disc': {   // printed disc: rim, recessed face with concentric rings, hub
      const R0 = w / 2, rr = [[0, 0], [R0 * 0.98, 0], [R0, h * 0.06], [R0, h * 0.94], [R0 * 0.98, h], [R0 * 0.88, h], [R0 * 0.86, h * 0.7], [R0 * 0.3, h * 0.7], [R0 * 0.28, h], [R0 * 0.12, h], [R0 * 0.12, h * 0.4], [0, h * 0.4]];
      K.add(Pl, latheG(rr, 28, 30), { c });
      for (let i = 1; i < 4; i++) K.add(Pl, new THREE.RingGeometry(R0 * (0.3 + i * 0.14), R0 * (0.3 + i * 0.14) + 0.0012, 28), { c: shade(c, 0.75), y: h * 0.7 + 0.0004, rx: -PI / 2 });
      break;
    }
    case 'stand': {   // little table: top plate with rounded corners, four round legs, a stretcher
      const t = Math.max(0.006, h * 0.1), lr = Math.max(0.004, Math.min(w, d) * 0.05);
      K.box(Pl, w, t, d, c, 0, h - t, 0, { r: Math.min(0.006, t / 2.1) });
      for (const sx of [-1, 1]) for (const sz of [-1, 1]) K.cyl(Pl, lr, h - t, c, sx * (w / 2 - lr * 2), 0, sz * (d / 2 - lr * 2), { seg: 10 });
      K.box(Pl, w - lr * 4, t * 0.6, lr * 1.4, c, 0, h * 0.25, 0);
      if (r() < 0.6) K.add(M('paper'), panelG(w * 0.25, d * 0.6, uvr('TAPE'), '#3b82f6'), { y: h + 0.0005, rx: -PI / 2, rz: PI / 2, x: w * 0.3 });
      break;
    }
    case 'gripper': {   // parallel gripper: base with a servo, two fingers with grip ridges
      const bh = h * 0.38;
      K.box(Pl, w, bh, d, c, 0, 0, 0, { r: Math.min(0.004, bh / 3) });
      K.box(Pm, w * 0.42, bh * 0.9, d * 0.5, dk, 0, bh, -d * 0.18, { r: 0.002 });
      K.cyl(Pm, d * 0.09, 0.004, '#f4f4f2', 0, bh + bh * 0.9, -d * 0.18 + d * 0.12);
      for (const s of [-1, 1]) {
        K.box(Pl, w * 0.16, h - bh, d * 0.75, c, s * w * 0.32, bh, d * 0.08, { r: 0.002 });
        for (let i = 0; i < 4; i++) K.box(Pl, 0.002, (h - bh) * 0.6, 0.002, shade(c, 0.8), s * (w * 0.24 - 0.001), bh + (h - bh) * 0.3, d * 0.08 - d * 0.3 + i * d * 0.2);
      }
      holeAt(-w * 0.35, bh, d * 0.3, Math.min(0.003, w * 0.03)); holeAt(w * 0.35, bh, d * 0.3, Math.min(0.003, w * 0.03));
      break;
    }
    case 'arm': {   // little servo arm: base, turret, two links, gripper
      const bw = Math.min(w, d), lk = Math.min(w, d) * 0.22;
      K.box(Pl, bw, h * 0.08, d, c, -w / 2 + bw / 2, 0, 0, { r: 0.003 });
      K.cyl(Pl, bw * 0.3, h * 0.1, c, -w / 2 + bw / 2, h * 0.08, 0, { seg: 18 });
      K.box(Pm, lk * 1.3, h * 0.14, lk * 1.6, dk, -w / 2 + bw / 2, h * 0.18, 0);
      const j1 = [-w / 2 + bw / 2, h * 0.32, 0], j2 = [-w / 2 + bw / 2 + w * 0.12, h - lk * 0.3, 0], j3 = [w / 2 - lk * 1.4, h * 0.62, 0];
      for (const [a, b] of [[j1, j2], [j2, j3]]) for (const s of [-1, 1]) K.rod(Pl, [a[0], a[1], s * lk * 0.6], [b[0], b[1], s * lk * 0.6], lk * 0.3, c, 6);
      K.box(Pm, lk * 1.4, lk * 1.4, lk * 2, dk, j2[0], j2[1] - lk * 0.7, 0);
      for (const s of [-1, 1]) K.box(Pl, lk * 1.3, h * 0.24, lk * 0.35, c, j3[0] + lk * 0.6, j3[1] - h * 0.24, s * lk * 0.7, { rz: s * 0.15 });
      break;
    }
    case 'earmuffs': {   // ear defenders resting on their cups, headband arched over
      const cr = Math.min(d / 2, h * 0.36), cw = Math.min(0.04, w * 0.22);
      for (const s of [-1, 1]) {
        K.add(Pm, new THREE.CylinderGeometry(cr, cr * 1.04, cw, 20), { c, x: s * (w / 2 - cw / 2), y: cr, rz: PI / 2 });
        K.add(M('rubber'), new THREE.TorusGeometry(cr * 0.8, cw * 0.18, 6, 20), { c: '#111214', x: s * (w / 2 - cw - 0.002), y: cr, ry: PI / 2 });
      }
      const R0 = w / 2 - cw / 2;
      K.add(Pm, new THREE.TorusGeometry(R0, 0.006, 6, 18, PI), { c: shade(c, 1.2), y: Math.max(cr, h - R0 - 0.006), sz: 2.2 });
      break;
    }
    case 'lattice': {   // open printed rack: corner posts and square frames, a grid of cells
      const t = Math.max(0.004, Math.min(w, d) * 0.06), nx = w > 0.12 ? 2 : 1, nz = d > 0.12 ? 2 : 1, lv = h > 0.1 ? 3 : 2;
      for (let i = 0; i <= nx; i++) for (let j = 0; j <= nz; j++) K.box(Pl, t, h, t, c, -w / 2 + t / 2 + (i * (w - t)) / nx, 0, -d / 2 + t / 2 + (j * (d - t)) / nz);
      for (let k = 0; k < lv; k++) {
        const y = k === lv - 1 ? h - t : (k * (h - t)) / (lv - 1);
        for (let j = 0; j <= nz; j++) K.box(Pl, w, t, t, c, 0, y, -d / 2 + t / 2 + (j * (d - t)) / nz);
        for (let i = 0; i <= nx; i++) K.box(Pl, t, t, d, c, -w / 2 + t / 2 + (i * (w - t)) / nx, y, 0);
      }
      break;
    }
    case 'frame': {   // printed uprights and bridge on a base plate (the doser's frame)
      const t = Math.min(w, d) * 0.09;
      K.box(Pl, w, t * 0.5, d, c, 0, 0, 0, { r: 0.003 });
      for (const s of [-1, 1]) { K.box(Pl, t, h * 0.92, t * 1.4, c, s * (w / 2 - t / 2), t * 0.5, 0, { r: 0.002 }); K.box(Pl, t * 2, t * 1.2, d * 0.5, c, s * (w / 2 - t), t * 0.5, 0); }
      K.box(Pl, w, t * 1.2, t * 1.6, c, 0, h - t * 1.2, 0, { r: 0.002 });
      K.box(Pm, t * 1.6, t * 1.2, t * 1.4, dk, 0, h - t * 2.4, 0);
      for (const s of [-1, 1]) holeAt(s * w * 0.3, h, 0, t * 0.18);
      break;
    }
    case 'fittings': {   // a few metal fittings: tees, nipples, hex nuts
      const n = 3 + Math.floor(r() * 3), u = Math.min(w, d) * 0.26;
      let top = 0;
      for (let i = 0; i < n; i++) {
        let x = (i % 2 ? 1 : -1) * range(r, 0.1, 0.32) * w, z = ((i >> 1) % 2 ? 1 : -1) * range(r, 0.05, 0.28) * d, y0 = 0;
        const cc = pick(r, ['#c5cad0', '#b9bec3', '#c9a54a']), rr = Math.min(h / 2, u * range(r, 0.6, 1));
        if (i === n - 1 && top < h * 0.7) { x *= 0.3; z *= 0.3; y0 = top * 0.6; }   // the last one rests on the pile
        const t = r();
        if (t < 0.4) K.add(Mt, new THREE.CylinderGeometry(rr, rr, u * 2.2, 6), { c: cc, x, y: y0 + rr * 0.87, z, rz: PI / 2, ry: r() * PI, order: 'YXZ' });
        else if (t < 0.7) K.add(Mt, new THREE.CylinderGeometry(rr * 1.2, rr * 1.2, rr * 0.9, 6), { c: cc, x, y: y0 + rr * 0.45, z, ry: r() });
        else { K.add(Mt, new THREE.TorusGeometry(u * 0.9, rr * 0.7, 6, 8, PI / 2), { c: cc, x, y: y0 + rr * 0.7, z, rx: -PI / 2, rz: r() * TAU }); }
        top = Math.max(top, y0 + (t < 0.4 ? rr * 1.74 : t < 0.7 ? rr * 0.9 : rr * 1.4));
      }
      return K.group({ fit: [w, h, d], up: true });
    }
    case 'slab': {   // phone or remote: rounded slab, a dark screen or a key pad
      K.box(M('gloss'), w, h, d, c, 0, 0, 0, { r: Math.min(0.004, h / 2.1), rs: 2 });
      const long = Math.max(w, d), rz = d > w ? PI / 2 : 0;
      if (h < 0.014) K.add(M('card'), panelG(long * 0.9, Math.min(w, d) * 0.88, uvr('WHITE'), '#0b0f16'), { y: h + 0.0004, rx: -PI / 2, rz });
      else { K.add(M('card'), panelG(long * 0.4, Math.min(w, d) * 0.7, uvr('KEYS'), '#ffffff'), { y: h + 0.0004, rx: -PI / 2, rz, x: d > w ? 0 : -long * 0.15, z: d > w ? long * 0.15 : 0 }); K.add(M('card'), panelG(long * 0.25, Math.min(w, d) * 0.7, uvr('LCD'), '#ffffff'), { y: h + 0.0004, rx: -PI / 2, rz, x: d > w ? 0 : long * 0.25, z: d > w ? -long * 0.25 : 0 }); }
      break;
    }
    case 'sticks': {   // USB drives
      const n = 2 + Math.floor(r() * 2);
      for (let i = 0; i < n; i++) { const z = -d / 2 + (i + 0.5) * (d / n) * 1.0, ww = w * range(r, 0.75, 1); K.box(M('gloss'), ww * 0.75, h, Math.min(d / n, 0.018) * 0.9, c, -w / 2 + ww * 0.375, 0, z, { r: 0.002 }); K.box(Mt, ww * 0.25, h * 0.45, Math.min(d / n, 0.018) * 0.6, '#c5cad0', -w / 2 + ww * 0.875, h * 0.25, z); }
      break;
    }
    case 'pole': {   // camera pole: foot, square post, clamp at the top
      const s = Math.min(w, d);
      K.box(Pl, s, s * 0.3, s, c, 0, 0, 0, { r: 0.002 });
      K.box(Pl, s * 0.6, h * 0.9, s * 0.6, c, 0, s * 0.3, 0);
      K.box(Pl, s, h * 0.1, s, c, 0, h * 0.9, 0, { r: 0.002 });
      break;
    }
    case 'wood': {   // a sawn block, grain on the long faces, darker end grain
      panelBox(K, M('paper'), w, h, d, c, r, { region: 'WOOD', span: 0.3, e: 0.004, k: 0.86 });
      for (const s of [-1, 1]) K.add(M('paper'), panelG(d, h, uvr('KRAFT', 20), shade(c, 0.8)), { x: s * (w / 2 + 0.0005), y: h / 2, ry: s * PI / 2 });
      break;
    }
    case 'strip': {   // long printed strip with notches
      K.box(Pl, w, h, d, c, 0, 0, 0, { r: Math.min(0.002, h / 2.1) });
      const n = Math.max(3, Math.round(Math.max(w, d) / 0.04));
      for (let i = 1; i < n; i++) K.box(Pl, w > d ? 0.003 : w * 0.8, h * 0.5, w > d ? d * 0.8 : 0.003, shade(c, 0.6), w > d ? -w / 2 + (i * w) / n : 0, h * 0.55, w > d ? 0 : -d / 2 + (i * d) / n);
      break;
    }
    case 'rod': {   // a white rod held in a blue printed cradle
      const long = Math.max(w, d), rr = Math.min(Math.min(w, d), h) * 0.35, ry = w >= d ? 0 : PI / 2;
      for (const s of [-0.3, 0.3]) K.box(Pl, Math.min(w, d) * 0.25 + 0.01, h * 0.55, Math.min(w, d), '#2f6fe0', s * long * (w >= d ? 1 : 0), 0, s * long * (w >= d ? 0 : 1), { r: 0.002, ry });
      K.add(Pl, new THREE.CylinderGeometry(rr, rr, long, 16), { c, y: h - rr, rz: PI / 2, ry, order: 'YXZ' });
      K.box(Pl, long * 0.95, h * 0.12, Math.min(w, d) * 0.9, shade('#d9b27c', 1), 0, 0, 0, { ry });
      break;
    }
    case 'vise': {   // bench vise: base, fixed and moving jaws, screw, orange tommy bar
      const g = C(color);
      K.box(Pm, w * 0.8, h * 0.15, d * 0.9, g, -w * 0.1, 0, 0, { r: 0.004 });
      K.box(Pm, w * 0.22, h * 0.85, d * 0.8, g, -w * 0.22, h * 0.15, 0, { r: 0.004 });
      K.box(Pm, w * 0.2, h * 0.55, d * 0.75, g, w * 0.1, h * 0.15, 0, { r: 0.004 });
      for (const x of [-w * 0.11 + 0.002, w * 0.0 - 0.002]) K.box(Mt, 0.004, h * 0.22, d * 0.7, '#9aa1a9', x, h * 0.75 - (x > -w * 0.05 ? h * 0.3 : 0), 0);
      K.add(Mt, new THREE.CylinderGeometry(0.006, 0.006, w * 0.42, 10), { c: '#c5cad0', x: w * 0.28, y: h * 0.45, rz: PI / 2 });
      K.add(Pm, new THREE.CylinderGeometry(0.007, 0.007, d, 10), { c: '#e8772e', x: w / 2 - 0.007, y: h * 0.45, rx: PI / 2 });
      break;
    }
    case 'mask': {   // half-face respirator: soft dome with two filter cartridges
      K.add(Pm, new THREE.SphereGeometry(0.5, 14, 8, 0, TAU, 0, PI / 2), { c, sx: w * 0.62, sy: h * 1.9, sz: d * 0.9, z: -d * 0.05 });
      for (const s of [-1, 1]) K.add(Pm, new THREE.CylinderGeometry(d * 0.24, d * 0.24, w * 0.16, 16), { c: '#e2a51b', x: s * w * 0.38, y: d * 0.24, z: d * 0.12, rz: PI / 2 });
      K.add(Pm, new THREE.CylinderGeometry(d * 0.13, d * 0.13, 0.01, 14), { c: shade(c, 0.7), y: h * 0.35, z: d * 0.42, rx: PI / 2 });
      break;
    }
    case 'tray': {   // printed tray / rack: floor, walls, a divider or holes
      const t = Math.max(0.0025, Math.min(w, d) * 0.05);
      K.box(Pl, w, t, d, c, 0, 0, 0, { r: 0.0015 });
      for (const [x, z, ww, dd] of [[0, d / 2 - t / 2, w, t], [0, -d / 2 + t / 2, w, t], [w / 2 - t / 2, 0, t, d], [-w / 2 + t / 2, 0, t, d]]) K.box(Pl, ww, h, dd, c, x, 0, z);
      if (r() < 0.6) K.box(Pl, t, h * 0.8, d - 2 * t, c, range(r, -0.2, 0.2) * w, 0, 0);
      break;
    }
    case 'device': {   // small device or adapter: rounded body, a window or a port, a seam line
      const Gm = lumOf(c) > 0.5 ? Pm : M('gloss');
      K.box(Gm, w, h, d, c, 0, 0, 0, { r: Math.min(0.006, h / 3), rs: 2 });
      K.box(Gm, w * 1.002, h * 0.04, d * 1.002, shade(c, 0.7), 0, h * 0.55, 0);
      if (lumOf(c) > 0.5) { K.add(M('card'), panelG(w * 0.35, h * 0.4, uvr('LCD'), '#ffffff'), { x: -w * 0.18, y: h * 0.62, z: d / 2 + 0.0006 }); K.box(Pm, w * 0.12, h * 0.12, 0.004, '#2563eb', w * 0.25, h * 0.5, d / 2); }
      else { K.box(Mt, Math.min(0.012, w * 0.2), h * 0.25, 0.003, '#c5cad0', w * 0.2, h * 0.35, d / 2); K.add(M('gloss'), new THREE.CircleGeometry(0.0018, 8), { c: '#34d399', x: -w * 0.3, y: h * 0.7, z: d / 2 + 0.0005 }); }
      break;
    }
    default: {   // 'bracket': printed L / stepped block with screw holes and chamfers
      const t = Math.min(w, d, h) * range(r, 0.3, 0.45), v = r();
      if (v < 0.5) {   // L bracket
        K.box(Pl, w, t, d, c, 0, 0, 0, { r: Math.min(0.0015, t / 3) });
        K.box(Pl, t, h, d, c, -w / 2 + t / 2, 0, 0, { r: Math.min(0.0015, t / 3) });
        K.box(Pl, w * 0.3, h * 0.5, 0.003, c, -w / 2 + t + w * 0.1, t, 0, { rz: -0.6 });
        holeAt(w * 0.2, t, 0, Math.min(w, d) * 0.08);
        holeAt(-w / 2 + t, h * 0.65, 0, Math.min(h, d) * 0.08, 'side');
      } else {   // stepped block with a bore
        K.box(Pl, w, h * 0.55, d, c, 0, 0, 0, { r: Math.min(0.002, h / 8) });
        K.box(Pl, w * 0.55, h * 0.45, d * 0.8, c, -w * 0.2, h * 0.55, 0, { r: Math.min(0.002, h / 8) });
        holeAt(-w * 0.2, h, 0, Math.min(w, d) * 0.14);
        holeAt(w * 0.3, h * 0.55, d * 0.22, Math.min(w, d) * 0.06); holeAt(w * 0.3, h * 0.55, -d * 0.22, Math.min(w, d) * 0.06);
      }
    }
  }
  return K.group();
}

// ================================================================ hand tools lying flat (long axis along x)
// tool kinds: 'screwdriver' (a long one becomes a hacksaw), 'pliers' (cutters), 'scissors', 'tape' (a roll),
// 'flashlight', 'marker' (steel colour: tweezers; very short: batteries), 'wrench', 'knife'; extra kinds / looks:
// 'hacksaw', 'cutters', 'tweezers', 'batteries', 'lanyard', 'tapeMeasure'.
export function tool(opts = {}) {
  const { color = '#e8772e', l = 0.2 } = opts;
  let kind = opts.look || opts.kind || 'screwdriver';
  if (!opts.look) {
    if (kind === 'screwdriver' && l >= 0.3) kind = 'hacksaw';
    if (kind === 'marker' && isGrey(color) && hslOf(color).l > 0.6) kind = 'tweezers';
    else if (kind === 'marker' && l <= 0.07) kind = 'batteries';
  }
  const r = rngFor('tool', opts), K = kit(), c = C(color), Pm = M('plastic'), Gl = M('gloss'), Mt = M('metal'), steel = C('#c9ced4');
  const along = (geo) => geo.rotateZ(-PI / 2);   // lathe built along +y -> lie along +x
  switch (kind) {
    case 'tape': {   // roll of tape on a cardboard core, lying on its side
      const ro = 0.052, ri = 0.038, wd = 0.036 * (opts.wide ?? 1), core = 0.003;
      K.add(Gl, latheG([[ri + core, 0], [ro, 0], [ro, wd], [ri + core, wd]], 28, 20), { c });
      K.add(M('paper'), latheG([[ri, wd], [ri + core, wd], [ri + core, wd - 0.0001], [ri + core, 0], [ri, 0], [ri, wd]], 28, 20), { c: '#c9a678', region: 'KRAFT' });
      break;
    }
    case 'flashlight': {
      const rb = Math.max(0.011, l * 0.07), rh = rb * 1.35;
      const prof = [[0, 0], [rb * 0.9, 0], [rb, 0.004], [rb, l * 0.62], [rh, l * 0.8], [rh, l * 0.99], [rh * 0.86, l], [0, l]];
      K.add(Pm, along(latheG(prof, 18, 30)), { c, x: -l / 2, y: rh });
      K.add(Mt, along(latheG([[rh * 1.01, l * 0.93], [rh * 1.01, l * 0.995]], 18)), { c: steel, x: -l / 2, y: rh });
      K.add(Gl, along(new THREE.CircleGeometry(rh * 0.84, 18).rotateX(-PI / 2).translate(0, l + 0.0004, 0)), { c: '#e8eef4', x: -l / 2, y: rh });
      K.add(Pm, along(latheG([[rb * 1.05, l * 0.28], [rb * 1.05, l * 0.48]], 18)), { c: shade(c, 0.55), x: -l / 2, y: rh });
      K.box(Pm, 0.012, 0.005, 0.01, '#3a3f46', l * 0.1, rh + rb - 0.002, 0);
      break;
    }
    case 'marker': {
      const rr = 0.0075;
      K.add(Pm, along(latheG([[0, 0], [rr * 0.9, 0], [rr, 0.002], [rr, l * 0.62], [rr * 0.96, l * 0.64]], 14)), { c, x: -l / 2, y: rr });
      K.add(Pm, along(latheG([[rr * 1.05, l * 0.6], [rr * 1.05, l * 0.97], [rr * 0.7, l], [0, l]], 14)), { c: shade(c, 0.8), x: -l / 2, y: rr });
      K.box(Pm, l * 0.22, 0.002, 0.004, shade(c, 0.8), l * 0.25, rr * 2 - 0.0005, 0);
      K.add(Pm, along(latheG([[rr * 1.01, l * 0.2], [rr * 1.01, l * 0.45]], 14)), { c: '#e9e9e6', x: -l / 2, y: rr });
      break;
    }
    case 'tweezers': {   // tweezers and a probe side by side
      for (const s of [-1, 1]) K.box(Mt, l * 0.95, 0.0015, 0.004, steel, 0, 0.001 + (s > 0 ? 0.0012 : 0), s * 0.004, { ry: s * 0.025 });
      K.box(Mt, l * 0.12, 0.003, 0.012, steel, -l * 0.42, 0, 0);
      K.add(Mt, new THREE.CylinderGeometry(0.0012, 0.0005, l * 0.5, 6), { c: steel, x: l * 0.15, y: 0.004, z: 0.02, rz: PI / 2 });
      K.add(Pm, new THREE.CylinderGeometry(0.004, 0.004, l * 0.4, 10), { c: '#2563eb', x: -l * 0.28, y: 0.004, z: 0.02, rz: PI / 2 });
      break;
    }
    case 'batteries': {   // AA cells
      const n = 2 + Math.floor(r() * 2), rr = 0.007;
      for (let i = 0; i < n; i++) {
        const z = (i - (n - 1) / 2) * rr * 2.05, x = range(r, -0.004, 0.004);
        K.add(Gl, along(latheG([[rr, 0], [rr, l * 0.62]], 14)), { c, x: -l / 2 + x, y: rr, z });
        K.add(Gl, along(latheG([[rr, l * 0.62], [rr, l * 0.97]], 14)), { c: '#1f2226', x: -l / 2 + x, y: rr, z });
        K.add(Mt, along(latheG([[0, 0], [rr * 0.95, 0], [rr, 0.0005]], 14)), { c: steel, x: -l / 2 + x, y: rr, z });
        K.add(Mt, along(latheG([[rr, l * 0.97], [rr * 0.9, l], [rr * 0.3, l], [rr * 0.3, l + 0.0015], [0, l + 0.0015]], 14)), { c: steel, x: -l / 2 + x, y: rr, z });
      }
      break;
    }
    case 'lanyard': {   // a flat strap loop with a clip
      K.add(Pm, new THREE.TorusGeometry(l * 0.38, 0.0016, 4, 28), { c, rx: PI / 2, sz: 1, sy: 1, sx: 1, y: 0.002, m4: new THREE.Matrix4().makeScale(1, 1, 0.35) });
      K.box(Mt, 0.02, 0.006, 0.012, steel, l * 0.42, 0, 0, { r: 0.002 });
      break;
    }
    case 'pliers': case 'cutters': {
      const cut = kind === 'cutters' || l < 0.17, jl = l * (cut ? 0.25 : 0.36), hl = l - jl, open = 0.13;
      for (const s of [-1, 1]) {
        const pts = [[0, 0.007, s * 0.004], [-hl * 0.35, 0.007, s * (0.012 + hl * 0.04)], [-hl * 0.75, 0.007, s * (0.016 + hl * open)], [-hl, 0.007, s * (0.014 + hl * open * 1.15)]];
        K.add(Mt, tubeG(pts.slice(0, 2), 0.0045, 4, 6), { c: steel, x: l / 2 - jl });
        K.add(Pm, tubeG(pts.slice(1), 0.0068, 10, 8), { c, x: l / 2 - jl });
        const jaw = cut ? [[0, -0.008], [jl * 0.7, -0.0055], [jl, 0], [jl * 0.65, 0.001], [0, 0.001]] : [[0, -0.007], [jl * 0.5, -0.004], [jl, -0.0015], [jl, 0.0005], [0, 0.0005]];
        K.add(Mt, flatShapeG(jaw.map(([a, b]) => [a, s * b]), 0.007), { c: steel, x: l / 2 - jl, y: 0.0035 });
      }
      K.add(Mt, new THREE.CylinderGeometry(0.0065, 0.0065, 0.0145, 14), { c: '#9aa1a9', x: l / 2 - jl, y: 0.0072 });
      break;
    }
    case 'scissors': {
      const bl = l * 0.55, hl = l - bl;
      for (const s of [-1, 1]) {
        K.add(Mt, flatShapeG([[0, 0], [bl, s * 0.001], [bl * 0.15, s * 0.009], [0, s * 0.007]].map(([a, b]) => [a, b]), 0.0018), { c: steel, x: l / 2 - bl, y: 0.004 + (s > 0 ? 0.0018 : 0), ry: s * 0.06 });
        K.add(Pm, new THREE.TorusGeometry(hl * 0.32, 0.0045, 6, 16), { c, x: l / 2 - bl - hl * 0.55, y: 0.0045, z: s * hl * 0.3, rx: PI / 2, m4: null, sz: 1, sy: s > 0 ? 0.75 : 0.6 });
        K.rod(Pm, [l / 2 - bl - hl * 0.25, 0.0045, s * hl * 0.15], [l / 2 - bl, 0.0045, s * 0.002], 0.0042, c, 6);
      }
      K.add(Mt, new THREE.CylinderGeometry(0.0035, 0.0035, 0.0075, 10), { c: '#9aa1a9', x: l / 2 - bl, y: 0.0045 });
      break;
    }
    case 'hacksaw': {   // frame, blade and a pistol grip in the tool's colour
      const fz = 0.09;
      K.box(Mt, l * 0.82, 0.0008, 0.012, steel, l * 0.05, 0.004, -fz / 2 + 0.006);
      K.add(Pm, tubeG([[l / 2 - 0.01, 0.006, -fz / 2 + 0.008], [l / 2 - 0.012, 0.006, fz / 2], [-l / 2 + 0.07, 0.006, fz / 2], [-l / 2 + 0.06, 0.006, -fz / 2 + 0.01]], 0.0055, 20, 6), { c });
      K.add(Pm, flatShapeG([[-l / 2, -0.01], [-l / 2 + 0.07, -0.015], [-l / 2 + 0.08, 0.035], [-l / 2 + 0.01, 0.045], [-l / 2 + 0.004, 0.03]], 0.02), { c, y: 0, z: 0.0 });
      break;
    }
    case 'wrench': {
      const t = 0.005, wd = l * 0.09;
      K.box(Mt, l * 0.72, t, wd, steel, 0, 0, 0, { r: 0.002 });
      K.add(Mt, flatShapeG(ring(14, wd * 1.1, wd * 1.1, 0, 0), t, [ring(6, wd * 0.6, wd * 0.6, 0, 0)]), { c: steel, x: -l * 0.4 });
      K.add(Mt, flatShapeG([[0, -wd * 1.2], [wd * 1.4, -wd * 1.0], [wd * 1.4, -wd * 0.45], [wd * 0.5, -wd * 0.45], [wd * 0.5, wd * 0.45], [wd * 1.4, wd * 0.45], [wd * 1.4, wd * 1.0], [0, wd * 1.2]], t), { c: steel, x: l * 0.36 });
      break;
    }
    case 'knife': {   // utility knife
      K.box(Pm, l * 0.7, 0.014, 0.022, c, -l * 0.15, 0, 0, { r: 0.005 });
      K.box(Pm, l * 0.4, 0.003, 0.016, '#2a2d31', -l * 0.2, 0.013, 0);
      K.add(Mt, flatShapeG([[0, -0.008], [l * 0.3, -0.008], [l * 0.22, 0.008], [0, 0.008]], 0.001), { c: steel, x: l * 0.2, y: 0.006 });
      break;
    }
    case 'tapeMeasure': {
      K.box(Pm, 0.07, 0.035, 0.068, c, 0, 0, 0, { r: 0.012, rs: 2 });
      K.box(Mt, 0.012, 0.002, 0.026, '#f2c230', 0.04, 0.012, 0);
      K.box(Pm, 0.02, 0.01, 0.012, '#1f2226', -0.01, 0.033, 0);
      break;
    }
    default: {   // screwdriver: fluted handle (often two-tone), ferrule, shaft, tip
      const rh = clamp(l * 0.065, 0.009, 0.016), hl = l * 0.42, rs = clamp(l * 0.016, 0.0022, 0.004);
      const hp = latheG([[0, 0], [rh * 0.8, 0], [rh, rh * 0.5], [rh, hl * 0.7], [rh * 0.8, hl * 0.95], [rh * 0.55, hl]], 16, 35);
      const P = hp.attributes.position;
      for (let i = 0; i < P.count; i++) { const a = Math.atan2(P.getX(i), P.getZ(i)), k = 1 - 0.07 * Math.max(0, Math.cos(a * 6)); P.setX(i, P.getX(i) * k); P.setZ(i, P.getZ(i) * k); }
      const twoTone = r() < 0.55;
      K.add(Pm, along(hp), { c, x: -l / 2, y: rh, f: twoTone ? (x) => (x > hl * 0.62 ? 0.22 : 1) : null });
      K.add(Mt, along(latheG([[rh * 0.5, hl], [rs * 1.6, hl + 0.008], [rs, hl + 0.012]], 10)), { c: steel, x: -l / 2, y: rh });
      K.add(Mt, new THREE.CylinderGeometry(rs, rs, l - hl - 0.012, 8), { c: steel, x: -l / 2 + hl + 0.012 + (l - hl - 0.012) / 2, y: rh, rz: PI / 2 });
      K.box(Mt, 0.006, rs * 0.6, rs * 2.2, steel, l / 2 - 0.003, rh - rs * 0.3, 0);
    }
  }
  return K.group();
}

// ================================================================ bottles, jugs, cans, tubs, buckets
// a paper label wrapped part-way round a body of radius rad: white printed body plus a band in `band` colour
function wrapLabel(K, rad, y0, hh, band, r, { arc = 1.55 * PI, region = 'BOTTLE_L', tint = '#ffffff', mat = M('paper'), rad1 = rad } = {}) {
  const t0 = -arc / 2, bandH = band ? hh * 0.3 : 0, rm = lerp(rad, rad1, (hh - bandH) / hh);   // rad at the bottom, rad1 at the top
  const body = new THREE.CylinderGeometry(rm, rad, hh - bandH, 22, 1, true, t0, arc);
  remapUV(body, uvr(region, 3));
  K.add(mat, body, { c: tint, y: y0 + (hh - bandH) / 2 });
  if (band) { const b = new THREE.CylinderGeometry(rad1, rm, bandH, 22, 1, true, t0, arc); remapUV(b, uvr('SMOOTH', 6)); K.add(mat, b, { c: band, y: y0 + hh - bandH / 2 }); }
}
// bottle kinds: 'round' (HDPE / media), 'square' (chemical), 'wash' (bent spout), 'amber' (glass), 'jar'
export function bottle(opts = {}) {
  const { d = 0.07, h = 0.18, body = '#f2f2ee', cap = '#ffffff', capH = 0, label = null, kind = 'round' } = opts;
  const r = rngFor('bottle', opts), K = kit(), rad = d / 2, bc = C(body), cc = C(cap);
  const glass = kind === 'amber' || (kind === 'jar' && (opts.opacity ?? 1) < 1);
  const bm = glass ? M('glass') : isDark(body) ? M('plastic') : M('plastic');
  const Pm = M('plastic');
  if (kind === 'square') {
    const ch = capH || h * 0.11, neckR = rad * 0.4, bodyH = h * 0.7;
    K.box(bm, d, bodyH, d * 0.98, bc, 0, 0, 0, { r: Math.min(0.008, d * 0.12), rs: 2 });
    K.add(bm, new THREE.CylinderGeometry(neckR * 1.05, d * 0.62, h - ch - bodyH - 0.012, 4, 1), { c: bc, y: bodyH + (h - ch - bodyH - 0.012) / 2, ry: PI / 4, sz: 0.9 });
    K.add(bm, new THREE.CylinderGeometry(neckR, neckR, 0.014, 16), { c: bc, y: h - ch - 0.007 });
    K.add(Pm, capG(neckR * 1.25, ch, 18), { c: cc, y: h - ch / 2 });
    const lh = bodyH * 0.62;
    K.add(M('paper'), panelG(d * 0.84, lh * 0.7, uvr('BOTTLE_L', 3), '#ffffff'), { y: bodyH * 0.12 + lh * 0.35, z: d * 0.49 + 0.0006 });
    if (label) K.add(M('paper'), panelG(d * 0.84, lh * 0.3, uvr('SMOOTH', 6), label), { y: bodyH * 0.12 + lh * 0.85, z: d * 0.49 + 0.0006 });
    return K.group();
  }
  if (kind === 'wash') {   // squat LDPE wash bottle, cap, bent delivery tube
    const ch = capH || h * 0.12, sh = h * 0.62, neckR = rad * 0.42;
    K.add(bm, latheG([[0, 0], [rad * 0.94, 0], [rad, 0.005], [rad, sh * 0.82], [rad * 0.9, sh * 0.95], [rad * 0.62, sh * 1.04], [neckR, sh * 1.1], [neckR, h * 0.66], [0, h * 0.66]], 20, 45), { c: bc });
    K.add(Pm, capG(neckR * 1.3, ch, 14), { c: cc, y: h * 0.66 + ch / 2 });
    const y0 = h * 0.66 + ch, top = h - 0.006, tr = Math.max(0.0025, d * 0.04);
    K.add(Pm, tubeG([[0, y0 - 0.002, 0], [0, top - 0.012, 0], [0, top, 0.01], [0, top - 0.004, d * 0.38], [0, top - 0.016, d * 0.48]], tr, 16, 6), { c: cc });
    if (r() < 0.8) wrapLabel(K, rad + 0.0006, sh * 0.2, sh * 0.5, label ? C(label) : null, r, { arc: 1.1 * PI });
    return K.group();
  }
  // round, amber, jar: one lathe body
  const jar = kind === 'jar', ch = capH || (jar ? h * 0.12 : h * 0.1);
  const neckR = jar ? rad * 0.86 : kind === 'amber' ? rad * 0.36 : rad * 0.42, bodyH = jar ? h - ch - 0.01 : h * 0.68;
  const prof = jar
    ? [[0, 0], [rad * 0.9, 0], [rad, 0.006], [rad, bodyH * 0.86], [rad * 0.95, bodyH * 0.95], [neckR, bodyH], [neckR, h - ch], [0, h - ch]]
    : [[0, 0], [rad * 0.93, 0], [rad, 0.005], [rad, bodyH], [rad * 0.92, bodyH + rad * 0.32], [rad * 0.65, bodyH + rad * 0.62], [neckR * 1.05, h - ch - 0.012], [neckR, h - ch - 0.006], [neckR, h - ch], [0, h - ch]];
  K.add(bm, latheG(prof, 22, 40), { c: bc });
  if (jar) for (const yy of [h - ch - 0.005]) K.add(bm, new THREE.TorusGeometry(neckR * 1.01, 0.0016, 4, 22), { c: bc, y: yy, rx: PI / 2 });
  const capC = jar && /c9a54a/i.test(cap) ? M('metal') : Pm;
  K.add(capC, capG(neckR * (jar ? 1.06 : 1.22), ch, jar ? 30 : 18, jar ? 0.02 : 0.05), { c: cc, y: h - ch / 2 });
  K.add(capC, new THREE.CircleGeometry(neckR * (jar ? 1.0 : 1.15), 18), { c: shade(cc, 0.94), y: h + 0.0003, rx: -PI / 2 });
  if (!jar || !glass) {
    const lab = label || r() < 0.75;
    if (lab && d > 0.035) wrapLabel(K, rad + 0.0006, bodyH * (jar ? 0.25 : 0.14), bodyH * (jar ? 0.5 : 0.68), label ? C(label) : null, r);
  }
  return K.group();
}
export function jug(opts = {}) {
  const { w = 0.15, d = 0.15, h = 0.27, body = '#eef1f3', cap = '#ffffff', label = null } = opts;
  const r = rngFor('jug', opts), K = kit(), bc = C(body), G = M('gloss'), Pm = M('plastic');
  void r;
  if (h > 0.4) {   // square carboy: body, recessed top, a moulded handle at the back, cap at the front
    K.box(G, w, h * 0.84, d, bc, 0, 0, 0, { r: Math.min(0.03, w * 0.12), rs: 2 });
    K.add(G, new THREE.CylinderGeometry(w * 0.5, w * 0.7, h * 0.06, 4, 1), { c: bc, y: h * 0.87, ry: PI / 4 });
    K.add(G, tubeG([[-w * 0.2, h * 0.88, -d * 0.18], [-w * 0.12, h * 0.985, -d * 0.18], [w * 0.12, h * 0.985, -d * 0.18], [w * 0.2, h * 0.88, -d * 0.18]], 0.012, 16, 8), { c: bc });
    K.add(G, new THREE.CylinderGeometry(w * 0.1, w * 0.1, h * 0.05, 18), { c: bc, y: h * 0.92, z: d * 0.22 });
    K.add(Pm, capG(w * 0.12, h * 0.045, 18), { c: cap, y: h * 0.96, z: d * 0.22 });
    if (label) {
      K.add(M('card'), panelG(w * 0.72, h * 0.32, uvr('SMOOTH', 6), label), { y: h * 0.42, z: d / 2 + 0.0008 });
      K.add(M('card'), panelG(w * 0.62, w * 0.62 * (56 / 416), uvr('PROD_W', 2), '#ffffff'), { y: h * 0.5, z: d / 2 + 0.0012 });
      K.add(M('card'), panelG(w * 0.62, h * 0.06, uvr('PROD_L', 2), '#ffffff'), { y: h * 0.36, z: d / 2 + 0.0012 });
    }
    return K.group();
  }
  // gallon jug: rounded body, a sloping shoulder, neck over one corner, hollow handle over the other
  K.box(G, w, h * 0.62, d, bc, 0, 0, 0, { r: Math.min(0.025, w * 0.16), rs: 2 });
  K.add(G, new THREE.CylinderGeometry(w * 0.36, w * 0.66, h * 0.16, 4, 1), { c: bc, y: h * 0.7, ry: PI / 4, sz: d / w });
  K.add(G, new THREE.CylinderGeometry(w * 0.13, w * 0.15, h * 0.12, 16), { c: bc, x: w * 0.12, y: h * 0.82, z: d * 0.12 });
  K.add(Pm, capG(w * 0.16, h * 0.07, 16), { c: cap, x: w * 0.12, y: h * 0.915, z: d * 0.12 });
  K.add(G, tubeG([[-w * 0.3, h * 0.62, -d * 0.22], [-w * 0.3, h * 0.93, -d * 0.12], [-w * 0.05, h * 0.97, -d * 0.02], [w * 0.05, h * 0.84, d * 0.05]], w * 0.07, 14, 8), { c: bc });
  if (label) K.add(M('paper'), panelG(w * 0.7, h * 0.28, uvr('BOTTLE_L', 3), '#ffffff'), { y: h * 0.3, z: d / 2 + 0.0008 });
  return K.group();
}
export function can(opts = {}) {   // aerosol: printed body, domed shoulder, valve cup, cap
  const { d = 0.065, h = 0.2, body = '#d8d8d8', cap = '#3b3b3b' } = opts;
  const K = kit(), rad = d / 2, bh = h * 0.8, Mt = M('metal');
  K.add(Mt, latheG([[0, 0.006], [rad * 0.7, 0.004], [rad * 0.96, 0], [rad, 0.004], [rad, 0.01]], 22, 40), { c: '#c5cad0' });
  const wrap = new THREE.CylinderGeometry(rad, rad, bh - 0.01, 24, 1, true);
  remapUV(wrap, uvr(lumOf(body) > 0.8 ? 'CAN' : 'BOTTLE_L', 3));
  K.add(M('card'), wrap, { c: body, y: 0.01 + (bh - 0.01) / 2 });
  K.add(Mt, latheG([[rad, bh], [rad * 0.9, bh + rad * 0.3], [rad * 0.55, bh + rad * 0.55], [rad * 0.42, bh + rad * 0.6], [rad * 0.42, bh + rad * 0.66], [0, bh + rad * 0.66]], 22, 40), { c: '#d4d8dc' });
  K.add(M('gloss'), latheG([[rad * 0.97, bh + 0.004], [rad * 0.97, h * 0.985], [rad * 0.9, h], [0, h]], 22, 40), { c: cap });
  return K.group();
}
// tub: lidded tub when lid and body differ; same colour: an open cup, a shallow dish, or (grey) a coil of wire
export function tub(opts = {}) {
  const { d = 0.12, h = 0.1, body = '#ffffff', lid = '#2563eb' } = opts;
  const r = rngFor('tub', opts), K = kit(), rad = d / 2, bc = C(body), Pm = M('plastic'), same = C(body).equals(C(lid));
  if (same && isGrey(body) && hslOf(body).l < 0.75) {   // coil of wire
    const turns = 7, pts = [], rr = Math.max(0.0018, h * 0.03);
    for (let i = 0; i <= turns * 14; i++) { const a = (i / 14) * TAU, k = 1 + 0.04 * Math.sin(i * 0.9 + 1); pts.push([Math.cos(a) * (rad - rr) * k * 0.96, rr + (h - 2 * rr) * (i / (turns * 14)), Math.sin(a) * (rad - rr) * k * 0.95]); }
    K.add(M('metal'), tubeG(pts, rr, turns * 16, 4), { c: bc });
    return K.group();
  }
  if (same) {   // open vessel: thin wall with a rolled rim
    const shallow = h < d * 0.5, t = 0.0015, rb = shallow ? rad * 0.85 : rad * 0.72;
    K.add(Pm, latheG([[0, 0], [rb, 0], [rad - 0.002, h - 0.003], [rad, h], [rad - t - 0.001, h], [rb - t, t], [0, t]], 26, 40), { c: bc });
    K.add(Pm, new THREE.TorusGeometry(rad - 0.0008, 0.0014, 5, 26), { c: shade(bc, 1.03), y: h - 0.0012, rx: PI / 2 });
    const cr = (y) => lerp(rb, rad - 0.002, y / (h - 0.003)) + 0.0012;
    if (!shallow && r() < 0.5) wrapLabel(K, cr(h * 0.3), h * 0.3, h * 0.3, null, r, { arc: 0.8 * PI, region: 'SMOOTH', tint: '#3b82f6', rad1: cr(h * 0.6) });
    return K.group();
  }
  // lidded tub: tapered body, rim, lid with a raised centre
  const bh = h * 0.86;
  K.add(Pm, latheG([[0, 0], [rad * 0.86, 0], [rad * 0.88, 0.003], [rad * 0.97, bh - 0.006], [rad * 0.99, bh - 0.004], [rad * 0.99, bh], [0, bh]], 26, 30), { c: bc });
  K.add(Pm, latheG([[rad * 1.02, bh - 0.002], [rad * 1.02, h - 0.004], [rad * 0.98, h - 0.001], [rad * 0.8, h - 0.001], [rad * 0.78, h], [0, h]], 26, 30), { c: lid });
  const wr = (y) => rad * (0.88 + 0.09 * clamp((y - 0.003) / (bh - 0.009), 0, 1)) + 0.0012;
  if (d > 0.07) wrapLabel(K, wr(bh * 0.25), bh * 0.25, bh * 0.5, C(lid), r, { arc: 0.9 * PI, rad1: wr(bh * 0.75) });
  return K.group();
}
export function bucket(opts = {}) {   // pail with stacking ribs, rim, bail handle; optional lid with tabs
  let { d = 0.3, h = 0.36, body = '#1f2226', lid = null } = opts;
  const K = kit(), r = rngFor('bucket', opts), rad = d / 2 - (lid ? 0.012 : 0.008), bc = C(body), Pm = M('plastic'), rb = rad * 0.88;
  h = lid ? h - 0.016 : h;
  const at = (y) => rb + (rad * 0.98 - rb) * (y / h);
  K.add(Pm, latheG([[0, 0.004], [rb * 0.96, 0.004], [rb * 0.97, 0], [rb, 0.004], [at(h * 0.8), h * 0.8], [at(h * 0.8) + 0.006, h * 0.81], [at(h * 0.84) + 0.006, h * 0.84], [at(h * 0.85), h * 0.85], [at(h * 0.9), h * 0.9], [at(h * 0.9) + 0.007, h * 0.905], [rad, h - 0.006], [rad, h], [rad - 0.003, h], [rb - 0.003, 0.008], [0, 0.008]], 20, 30), { c: bc });
  if (lid) {
    K.add(Pm, latheG([[rad + 0.004, h - 0.012], [rad + 0.006, h + 0.004], [rad * 0.92, h + 0.006], [rad * 0.9, h + 0.016], [0, h + 0.016]], 20, 30), { c: lid });
    for (let i = 0; i < 8; i++) { const a = (i / 8) * TAU + 0.2; K.box(Pm, 0.03, 0.02, 0.005, lid, Math.sin(a) * (rad + 0.0085), h - 0.014, Math.cos(a) * (rad + 0.0085), { ry: a }); }
  }
  for (const s of [-1, 1]) K.add(Pm, new THREE.CylinderGeometry(0.012, 0.012, 0.012, 12), { c: shade(bc, 0.85), x: s * (at(h * 0.86) + 0.004), y: h * 0.86, rz: PI / 2 });
  const tilt = range(r, 0.9, 1.25), pts = [];
  for (let i = 0; i <= 12; i++) { const a = PI * (i / 12), x = -Math.cos(a) * (at(h * 0.86) + 0.008), drop = Math.sin(a) * rad * 0.9; pts.push([x, h * 0.86 - drop * Math.cos(tilt) * 0.5, Math.sin(tilt) * drop * 0.55 + Math.sin(a) * 0.02]); }
  K.add(M('metal'), tubeG(pts, 0.0024, 24, 5), { c: '#9aa1a9' });
  K.add(Pm, new THREE.CylinderGeometry(0.009, 0.009, 0.1, 10), { c: '#2a2d31', x: pts[6][0], y: pts[6][1], z: pts[6][2], rz: PI / 2 });
  if (lumOf(bc) > 0.5) wrapLabel(K, at(h * 0.28) + 0.0015, h * 0.28, h * 0.36, lid ? C(lid) : null, r, { arc: 0.7 * PI, region: 'BOTTLE_L', rad1: at(h * 0.64) + 0.0015 });
  return K.group();
}

// ================================================================ cables, clamps, tubes, scales and small kit
export function cableCoil(opts = {}) {   // loose loops of cable / hose lying flat, one end trailing with its plug
  const { d = 0.35, color = '#2563eb', t = 0.05 } = opts;
  const r = rngFor('cableCoil', opts), K = kit(), rc = clamp(t * 0.15, 0.0028, 0.014), n = clamp(Math.round(t / (1.5 * rc)), 3, 6);
  const pts = [], per = 16, R0 = d / 2 - rc;
  const ph = r() * TAU;
  for (let i = 0; i <= n * per; i++) {
    const u = i / per, a = ph + u * TAU, k = 1 - 0.1 * vnoise(u * 2.3, 0.5, 3) - 0.05 * Math.sin(u * 5.1);
    const cx = Math.sin(u * 1.7) * d * 0.03, cz = Math.cos(u * 1.3) * d * 0.03;
    pts.push([cx + Math.cos(a) * R0 * k, rc + (t - 2 * rc) * (0.5 + 0.5 * Math.sin(u * 2.1 + i * 0.03)) * (i / (n * per)), cz + Math.sin(a) * R0 * k]);
  }
  const last = pts[pts.length - 1], a1 = ph + n * TAU;
  pts.push([last[0] - Math.sin(a1) * d * 0.15, rc, last[2] + Math.cos(a1) * d * 0.15]);
  pts.push([last[0] * 0.3 - Math.sin(a1) * d * 0.25, rc, last[2] * 0.3 + Math.cos(a1) * d * 0.25]);
  const hose = rc > 0.006;
  K.add(hose ? M('gloss') : M('plastic'), tubeG(pts, rc, n * 22 + 8, 5), { c: color });
  const e = pts[pts.length - 1], p = pts[pts.length - 2], ang = Math.atan2(e[2] - p[2], e[0] - p[0]);
  if (hose) K.add(M('metal'), new THREE.CylinderGeometry(rc * 1.15, rc * 1.15, rc * 3, 8), { c: '#c9a54a', x: e[0], y: rc, z: e[2], rz: PI / 2, ry: -ang, order: 'YXZ' });
  else K.box(M('gloss'), rc * 4.5, rc * 2.6, rc * 3.4, '#dfe6ee', e[0], rc * 0.2, e[2], { ry: -ang });
  return K.group({ fit: [d, t, d], exact: true });
}
export function clamp_(opts = {}) {   // F-clamp lying flat: steel bar, fixed jaw, sliding jaw, screw and handle
  const { l = 0.3, color = '#e8772e' } = opts;
  const K = kit(), c = C(color), Pm = M('plastic'), Mt = M('metal'), reach = Math.min(0.12, l * 0.4);
  K.box(Mt, l, 0.006, 0.018, '#aeb4ba', 0, 0.004, 0);
  K.box(Pm, 0.022, 0.016, reach, c, -l / 2 + 0.011, 0, reach / 2 - 0.004, { r: 0.003 });
  const xs = -l / 2 + l * 0.55;
  K.box(Pm, 0.022, 0.016, reach, c, xs, 0, reach / 2 - 0.004, { r: 0.003 });
  for (const x of [-l / 2 + 0.024, xs - 0.026]) K.box(M('rubber'), 0.004, 0.014, 0.022, '#1f2226', x, 0.001, reach - 0.018);
  K.add(Mt, new THREE.CylinderGeometry(0.004, 0.004, 0.05, 8), { c: '#aeb4ba', x: xs - 0.012, y: 0.008, z: reach - 0.018, rz: PI / 2 });
  const hc = isDark(color) ? C('#2a2d31') : c;
  K.add(Pm, latheG([[0, 0], [0.011, 0.004], [0.013, 0.02], [0.012, 0.075], [0.008, 0.08], [0, 0.08]], 12, 40).rotateZ(-PI / 2), { c: hc, x: xs + 0.012, y: 0.013, z: reach - 0.018 });
  return K.group();
}
export function tube(opts = {}) {   // spiral-wound cardboard tube leaning on the wall (top end leans toward -z)
  const { d = 0.08, l = 1.6, color = '#b68a58', lean = 0.12 } = opts;
  const K = kit(), rad = d / 2, a = new THREE.Vector3(0, rad, lean), b = new THREE.Vector3(0, l, 0), L = a.distanceTo(b);
  const body = new THREE.CylinderGeometry(rad, rad, L, 18, 1, true);
  remapUV(body, uvr('TUBE', 3));
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
  const m4 = new THREE.Matrix4().compose(a.clone().add(b).multiplyScalar(0.5), q, new THREE.Vector3(1, 1, 1));
  K.add(M('paper'), body, { c: color, m4 });
  for (const s of [-1, 1]) {   // open ends: a rim and the dark inside
    K.add(M('paper'), new THREE.RingGeometry(rad * 0.9, rad, 18).rotateX(s > 0 ? -PI / 2 : PI / 2).translate(0, (s * L) / 2, 0), { c: shade(color, 0.9), m4 });
    K.add(M('paper'), new THREE.CircleGeometry(rad * 0.9, 18).rotateX(s > 0 ? -PI / 2 : PI / 2).translate(0, (s * L) / 2 - s * 0.03, 0), { c: shade(color, 0.25), m4 });
  }
  return K.group();
}
export function benchScale(opts = {}) {   // balance with a round pan (narrow) or a platform scale (wide)
  const { w = 0.3, d = 0.35, h = 0.1, pan = true, color = '#f2f2ef' } = opts;
  const K = kit(), c = C(color), Pm = M('plastic'), Mt = M('metal'), Cd = M('card'), bh = h * 0.62;
  K.box(Pm, w, bh, d, c, 0, 0, 0, { r: 0.012, rs: 2 });
  // sloped display panel at the front
  const ph = h * 0.42, pd = Math.min(0.07, d * 0.24);
  K.box(Pm, w * 0.92, ph, pd, c, 0, bh * 0.25, d / 2 - pd / 2, { r: 0.008, rx: -0.35 });
  const fy = bh * 0.25 + ph * 0.55, fz = d / 2 - pd / 2 + Math.sin(0.35) * ph * 0.1 + pd / 2 * Math.cos(0.35) + 0.001;
  K.add(Cd, panelG(w * 0.42, ph * 0.42, uvr('LCD'), '#ffffff'), { x: -w * 0.12, y: fy, z: fz, rx: -0.35 });
  K.add(Cd, panelG(w * 0.3, ph * 0.3, uvr('KEYS'), '#ffffff'), { x: w * 0.25, y: fy, z: fz, rx: -0.35 });
  if (pan) {
    const round = w < 0.25;
    if (round) { const pr = Math.min(w, d) * 0.4; K.cyl(Mt, 0.012, h - bh - 0.006, '#9aa1a9', 0, bh, -d * 0.08, { seg: 10 }); K.add(Mt, latheG([[0, 0], [pr * 0.96, 0], [pr, 0.006], [pr * 0.98, 0.006], [0, 0.002]], 28), { c: '#cfd4d9', y: h - 0.006, z: -d * 0.08 }); }
    else { K.box(Mt, w * 0.86, 0.012, d * 0.62, '#cfd4d9', 0, h - 0.012, -d * 0.12, { r: 0.004 }); }
  }
  return K.group();
}
export function pipeBundle(opts = {}) {   // PVC offcuts, nested in two layers, open ends
  const { l = 1.2, n = 6, d = 0.027, color = '#f3f3ee' } = opts;
  const r = rngFor('pipeBundle', opts), K = kit(), ro = d / 2, ri = ro * 0.82, Pm = M('plastic');
  const row = Math.ceil(n / 2) || 1;
  for (let i = 0; i < n; i++) {
    const layer = i < row ? 0 : 1, k = layer ? i - row : i, z = (k - (row - 1) / 2) * d * 1.02 + (layer ? d * 0.51 : 0), y = ro + layer * d * 0.87;
    const len = l * range(r, 0.9, 1), x = range(r, -0.02, 0.02);
    const g = latheG([[ri, 0], [ro, 0], [ro, len], [ri, len], [ri, 0]], 12, 10).rotateZ(-PI / 2);
    K.add(Pm, g, { c: shade(color, range(r, 0.93, 1)), x: x - len / 2, y, z });
  }
  K.box(M('paper'), l * 0.25, 0.0006, 0.004, '#1f3a8a', 0, ro * 2 + 0.0002, -((row - 1) / 2) * d * 1.02, {});
  return K.group();
}
export function pcbBoard(opts = {}) {   // a populated board: traces, chips, headers, terminals, capacitors
  const { w = 0.1, d = 0.07, color = '#1e7a3c' } = opts;
  const r = rngFor('pcbBoard', opts), K = kit(), t = 0.0016, Cd = M('card'), Pm = M('plastic'), Mt = M('metal');
  K.add(Cd, panelG(w, d, uvr('PCB', 3), color), { y: t, rx: -PI / 2 });
  K.box(Pm, w, t, d, shade(color, 0.7), 0, 0, 0);
  K.box(Pm, w * 0.2, 0.0025, w * 0.2, '#1a1a1a', -w * 0.15, t, 0);
  K.box(Pm, w * 0.1, 0.002, w * 0.06, '#1a1a1a', w * 0.12, t, -d * 0.2);
  K.box(Pm, w * 0.55, 0.0085, 0.005, '#111214', 0, t, -d / 2 + 0.005);
  K.box(Pm, 0.016, 0.01, 0.008, '#2f7d4a', w / 2 - 0.01, t, d / 2 - 0.006);
  K.box(Mt, 0.012, 0.006, 0.009, '#c5cad0', -w / 2 + 0.007, t, d * 0.2);
  for (let i = 0; i < 3; i++) K.cyl(Pm, 0.003, 0.009, '#1f2a44', w * (0.05 + i * 0.1), t, d * 0.25, { seg: 10 });
  void r;
  return K.group();
}
export function rackVials({ n = 6, pitch = 0.04, cap = '#c0262d' } = {}) {   // white rack of capped glass vials
  const K = kit(), W = n * pitch + 0.02;
  K.box(M('plastic'), W, 0.03, 0.05, '#f4f4f2', 0, 0, 0, { r: 0.003 });
  K.add(M('card'), panelG(W * 0.95, 0.04, uvr('HOLES', 2), '#55595f'), { y: 0.0305, rx: -PI / 2 });
  for (let i = 0; i < n; i++) {
    const x = -((n - 1) * pitch) / 2 + i * pitch;
    K.add(M('glass'), latheG([[0.0125, 0.03], [0.0125, 0.06], [0.0095, 0.063], [0.0095, 0.068]], 10), { c: '#dfe7ee', x, y: 0.0 });
    K.add(M('plastic'), capG(0.0115, 0.013, 8), { c: cap, x, y: 0.0745 });
  }
  return K.group();
}
export function funnel({ d = 0.25, h = 0.28, color = '#f2f2ef' } = {}) {   // thick-walled funnel with a rim bead and a stem
  const K = kit(), R0 = d / 2, t = 0.003;
  K.add(M('plastic'), latheG([[0.011, 0], [0.013, 0], [0.014, h * 0.38], [R0 - 0.004, h - 0.008], [R0, h - 0.004], [R0, h], [R0 - t, h], [R0 - t - 0.003, h - 0.008], [0.011, h * 0.4], [0.009, 0.002], [0.011, 0]], 30, 30), { c: color });
  for (let i = 0; i < 3; i++) { const a = (i / 3) * TAU; K.box(M('plastic'), 0.003, h * 0.2, 0.006, color, Math.sin(a) * 0.014, h * 0.06, Math.cos(a) * 0.014, { ry: a }); }
  return K.group();
}
export function regulatorBox({ w = 0.42, d = 0.2, h = 0.17 } = {}) {   // SPARC nitrogen regulator carton
  const K = kit(), r = mulberry(5), Cd = M('card'), body = C('#17191c');
  panelBox(K, Cd, w, h, d, body, r, { region: 'SMOOTH', span: 0.4, e: 0.008, k: 0.7 });
  K.add(Cd, panelG(w * 0.98, h * 0.94, uvr('REG', 2), '#ffffff'), { y: h / 2, z: d / 2 + 0.0008 });
  K.add(Cd, panelG(d * 0.9, h * 0.5, uvr('PROD_W', 2), '#e9b44c'), { x: w / 2 + 0.0008, y: h * 0.6, ry: PI / 2 });
  K.add(Cd, panelG(w * 0.6, d * 0.5, uvr('PROD_L', 2), '#9aa1a9'), { y: h + 0.0008, rx: -PI / 2 });
  return K.group();
}
export function spool({ d = 0.2, w = 0.07, color = '#e6e2da', hub = '#1f2226' } = {}) {   // filament spool on edge
  const K = kit(), R0 = d / 2, core = new THREE.CylinderGeometry(R0 * 0.86, R0 * 0.86, w * 0.84, 28, 1, true);
  remapUV(core, uvr('SPOOL', 3));
  K.add(M('paper'), core, { c: color, y: R0, rz: PI / 2 });
  for (const s of [-1, 1]) {
    K.add(M('plastic'), latheG([[R0 * 0.3, 0], [R0, 0], [R0, 0.003], [R0 * 0.3, 0.003], [R0 * 0.3, 0]], 28, 10).rotateZ(-PI / 2), { c: hub, x: s > 0 ? w / 2 - 0.003 : -w / 2, y: R0 });
    K.add(M('plastic'), new THREE.CircleGeometry(R0 * 0.3, 18), { c: shade(hub, 0.5), x: s * (w / 2 - 0.002), y: R0, ry: s * PI / 2 });
  }
  return K.group();
}
export function breadboard({ w = 0.3, d = 0.3, h = 0.012, color = '#1f2226' } = {}) {   // tapped-hole plate
  const K = kit();
  K.box(M('metal'), w, h, d, mix(color, '#3a3f46', 0.3), 0, 0, 0, { r: 0.002 });
  K.add(M('card'), panelG(w * 0.97, d * 0.97, uvr('HOLES', 2), '#050506'), { y: h + 0.0005, rx: -PI / 2 });
  return K.group();
}
// models.js bin: one generic box used for many small things, told apart by material name `m`
export function bin(opts = {}) {
  const { w = 0.4, d = 0.3, h = 0.25, m = 'white' } = opts;
  const r = rngFor('bin', opts), K = kit(), c = mdMat(m).color.clone(), Pm = M('plastic');
  if (m === 'ledLight') {   // LED strip: aluminium channel with a glowing diffuser
    K.box(M('metal'), w, h * 0.7, d, '#c5cad0', 0, h * 0.3, 0, { r: 0.004 });
    K.box(M('led'), w * 0.99, h * 0.32, d * 0.8, null, 0, 0, 0);
    return K.group();
  }
  if (m === 'plywood') {
    if (h < 0.05) {   // a sheet / offcut: veneer faces, layered edges
      panelBox(K, M('paper'), w, h, d, c, r, { region: 'WOOD', span: 0.8, e: 0.006, k: 0.85, faces: ['top', 'bottom'] });
      for (const f of ['front', 'back', 'right', 'left']) { const [fw] = faceSize(f, w, h, d); K.add(M('paper'), panelG(fw, h, uvr('FLUTE'), shade(c, 0.9)), faceAt(f, w, h, d, 0, h / 2, 0)); }
    } else {   // open plywood box
      const t = 0.012;
      panelBox(K, M('paper'), w, t, d, c, r, { region: 'WOOD', span: 0.6, e: 0.004, k: 0.85 });
      for (const [x, z, ww, dd] of [[0, d / 2 - t / 2, w, t], [0, -d / 2 + t / 2, w, t], [w / 2 - t / 2, 0, t, d - 2 * t], [-w / 2 + t / 2, 0, t, d - 2 * t]]) panelBox(K, M('paper'), ww, h - t, dd, c, r, { region: 'WOOD', span: 0.6, e: 0.003, k: 0.8, oy: t, ox: x, oz: z, faces: ['front', 'back', 'right', 'left', 'top'] });
    }
    return K.group();
  }
  if (m === 'pcb') {   // Raspberry Pi-sized board with ports
    K.add(M('card'), panelG(w, d, uvr('PCB', 3), c), { y: 0.0016, rx: -PI / 2 });
    K.box(Pm, w, 0.0016, d, shade(c, 0.7), 0, 0, 0);
    K.box(M('metal'), w * 0.2, Math.min(h, 0.016), d * 0.22, '#c5cad0', w / 2 - w * 0.1, 0.0016, -d * 0.25);
    K.box(M('metal'), w * 0.2, Math.min(h, 0.014), d * 0.22, '#c5cad0', w / 2 - w * 0.1, 0.0016, d * 0.2);
    K.box(Pm, w * 0.55, 0.0085, 0.005, '#111214', -w * 0.05, 0.0016, -d / 2 + 0.004);
    K.box(Pm, w * 0.15, 0.0015, w * 0.15, '#1a1a1a', -w * 0.15, 0.0016, d * 0.05);
    K.box(M('metal'), w * 0.13, 0.002, w * 0.13, '#c5cad0', w * 0.08, 0.0016, d * 0.05);
    return K.group();
  }
  if (m === 'yellow' && Math.abs(w - d) < 0.02 && h > 0.05) {   // E-stop: yellow box, red mushroom head
    K.box(Pm, w, h * 0.7, d, c, 0, 0, 0, { r: 0.006, rs: 2 });
    K.cyl(Pm, w * 0.2, h * 0.08, '#d0d3d6', 0, h * 0.7, 0, { seg: 18 });
    K.add(M('gloss'), latheG([[w * 0.32, 0], [w * 0.35, h * 0.08], [w * 0.3, h * 0.2], [0, h * 0.22]], 20, 50), { c: '#c0262d', y: h * 0.78 });
    K.add(M('paper'), panelG(w * 0.8, h * 0.18, uvr('PROD_L', 2), '#1f2226'), { y: h * 0.35, z: d / 2 + 0.0008 });
    return K.group();
  }
  if (m === 'steelDark') {   // wall rack: steel strap, three hooks, short chains
    K.box(M('metal'), w, h, d * 0.25, c, 0, 0, -d * 0.35);
    for (let i = 0; i < 3; i++) {
      const x = (i - 1) * w * 0.33;
      K.box(M('metal'), 0.012, h * 0.7, d * 0.7, c, x, h * 0.15, d * 0.05);
      for (let k = 0; k < 3; k++) K.add(M('metal'), new THREE.TorusGeometry(0.008, 0.0018, 4, 10), { c: '#aeb4ba', x: x + 0.016 + k * 0.012, y: h * 0.4, z: d * 0.35, rx: k % 2 ? 0 : PI / 2, ry: PI / 2 });
    }
    return K.group();
  }
  if (h < Math.min(w, d) * 0.22 || m === 'bluePlate') {   // plate / flat slab
    K.box(m === 'bluePlate' ? M('gloss') : Pm, w, h, d, c, 0, 0, 0, { r: Math.min(0.002, h / 3) });
    return K.group();
  }
  // plastic storage bin: tapered walls, rolled rim, ribs, open top showing the inside
  const t = Math.max(0.0025, Math.min(w, d) * 0.015), rim = Math.min(0.012, h * 0.08);
  K.box(Pm, w * 0.9, t, d * 0.9, shade(c, 0.85), 0, 0, 0);
  for (const [nx, nz, L, deep] of [[0, 1, w, d], [0, -1, w, d], [1, 0, d, w], [-1, 0, d, w]]) {
    const tiltA = Math.atan2(deep * 0.05, h), ry = Math.atan2(nx, nz);
    K.add(Pm, new THREE.BoxGeometry(L * 0.95, h, t), { c, x: nx * (w / 2 - w * 0.025 - t / 2), y: h / 2, z: nz * (d / 2 - d * 0.025 - t / 2), ry, rx: -tiltA, order: 'YXZ' });
  }
  for (const [x, z, ww, dd] of [[0, d / 2 - rim / 2, w, rim], [0, -d / 2 + rim / 2, w, rim], [w / 2 - rim / 2, 0, rim, d], [-w / 2 + rim / 2, 0, rim, d]]) K.box(Pm, ww, rim * 0.6, dd, shade(c, 1.05), x, h - rim * 0.6, z, { r: rim * 0.25 });
  if (w > 0.25) for (const s of [-1, 1]) for (let i = 1; i < 4; i++) K.box(Pm, 0.006, h * 0.6, 0.004, shade(c, 0.92), -w / 2 + (i * w) / 4, h * 0.2, s * (d / 2 - d * 0.02));
  return K.group();
}

// ---------------------------------------------------------------- exports
export const BUILDERS = {
  box, bag, sheet, printedPart, tool, bottle, jug, can, tub, bucket, cableCoil, clamp: clamp_, tube, benchScale,
  pipeBundle, pcbBoard, rackVials, funnel, regulatorBox, spool, breadboard, bin, crate, carton,
};
export const SAMPLES = [
  { kind: 'box', opts: { w: 0.45, d: 0.35, h: 0.3, open: true, flaps: 'up' }, label: 'open carton, flaps up' },
  { kind: 'box', opts: { w: 0.45, d: 0.35, h: 0.3, open: true, flaps: 'down' }, label: 'open carton, flaps down' },
  { kind: 'box', opts: { w: 0.4, d: 0.3, h: 0.25, label: '#f4f4f2' }, label: 'taped carton, label' },
  { kind: 'box', opts: { w: 0.3, d: 0.24, h: 0.2, label: '#c0262d' }, label: 'FRAGILE carton' },
  { kind: 'box', opts: { w: 0.12, d: 0.22, h: 0.1, color: '#f4f4f2', label: '#2f9e7a', look: 'tissue' }, label: 'wipes box (look: tissue)' },
  { kind: 'box', opts: { w: 0.24, d: 0.12, h: 0.09, color: '#1f2226', label: '#e8772e' }, label: 'glove box' },
  { kind: 'bag', opts: { w: 0.3, d: 0.2, h: 0.05, look: 'zip' }, label: 'zip bag' },
  { kind: 'bag', opts: { w: 0.3, d: 0.3, h: 0.1, color: '#eef2f5' }, label: 'bubble bag' },
  { kind: 'bag', opts: { w: 0.25, d: 0.18, h: 0.03, color: '#e9c46a', opacity: 1 }, label: 'padded envelope' },
  { kind: 'bag', opts: { w: 0.3, d: 0.22, h: 0.06, color: '#b68a58', opacity: 1 }, label: 'paper mailer' },
  { kind: 'bag', opts: { w: 0.2, d: 0.15, h: 0.03, color: '#c5cad0', opacity: 1 }, label: 'foil bag' },
  { kind: 'bag', opts: { w: 0.12, d: 0.06, h: 0.2, color: '#e9c46a', opacity: 1 }, label: 'stand-up pouch' },
  { kind: 'tool', opts: { kind: 'screwdriver', color: '#2f7d4a', l: 0.22 }, label: 'screwdriver' },
  { kind: 'tool', opts: { kind: 'pliers', color: '#c0262d', l: 0.2 }, label: 'pliers' },
  { kind: 'tool', opts: { kind: 'scissors', color: '#e8772e', l: 0.18 }, label: 'scissors' },
  { kind: 'tool', opts: { kind: 'hacksaw', color: '#e8772e', l: 0.34 }, label: 'hacksaw' },
  { kind: 'tool', opts: { kind: 'flashlight', color: '#1f2226', l: 0.25 }, label: 'flashlight' },
  { kind: 'tool', opts: { kind: 'wrench', l: 0.2 }, label: 'wrench' },
  { kind: 'tool', opts: { kind: 'tapeMeasure', color: '#f2c230' }, label: 'tape measure' },
  { kind: 'tool', opts: { kind: 'marker', color: '#e8772e', l: 0.12, look: 'lanyard' }, label: 'lanyard (look)' },
  { kind: 'printedPart', opts: { w: 0.16, d: 0.1, h: 0.18, color: '#2f6fe0', kind: 'gripper' }, label: 'printed arm' },
  { kind: 'printedPart', opts: { w: 0.14, d: 0.14, h: 0.12, color: '#17191c', kind: 'rack' }, label: 'printed rack' },
  { kind: 'bottle', opts: { d: 0.07, h: 0.19, cap: '#c0262d', kind: 'wash' }, label: 'wash bottle' },
  { kind: 'spool', opts: { d: 0.2, w: 0.07, color: '#2f6fe0' }, label: 'filament spool' },
  { kind: 'breadboard', opts: {}, label: 'breadboard' },
  { kind: 'crate', opts: { w: 0.3, d: 0.22, h: 0.2, m: 'grey' }, label: 'crate (grey)' },
];
