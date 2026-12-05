// Procedural surface textures and position-mapped ("triplanar", box-projected) materials for CB154's shell and
// built-ins: painted block walls, the sealed concrete floor, oak casework, black epoxy tops, galvanized sheet, ...
//
// Every texture is generated here when it is first used, from a seeded PRNG (the same room on every run), as two
// RGBA textures: albedo (sRGB) with roughness in alpha, and a tangent-space normal map. Materials map them by
// POSITION instead of UV, so a 9.6 m wall, a 2.6 m bench and a 0.1 m drawer front all get texels of the same size,
// and merged geometry without UVs (populate.js keeps only position and normal) still works. `scale` is metres per
// texture tile. The rest is a stock MeshStandardMaterial (lights, shadows, tone mapping, envMap all as usual).
//
//   import { MATERIALS, triMaterial, TEXTURES } from './tex.js';
//   mesh.material = MATERIALS.woodCab;                    // built on first access, then shared
//   const m = triMaterial(TEXTURES.oak(), { scale: 1.2 }); // your own
//
// space: 'object' (default) sticks the pattern to the geometry, so things can move, scale and be merged.
//        'world' lines it up across separate meshes and is right only for what never moves: the wall slabs (block
//        courses start at the floor and run on across doors, transoms and corners) and the floor.
// Projection: each fragment uses the axis its normal is closest to. Vertical faces show (x or z, y), so wood grain
// and block courses run the right way; horizontal faces show (z, x), so grain runs along local x (a bench's length).
import * as THREE from 'three';

// ---------------------------------------------------------------- deterministic noise
export function rng(seed) {   // mulberry32
  let a = (seed >>> 0) || 1;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);

// tileable value noise: px x py lattice cells across the N x N texture, added into `out` with weight amp
function vnoise(out, N, px, py, seed, amp) {
  const r = rng(seed), lat = new Float32Array(px * py);
  for (let i = 0; i < lat.length; i++) lat[i] = r() * 2 - 1;
  const ix0 = new Int32Array(N), ix1 = new Int32Array(N), tx = new Float32Array(N);
  for (let x = 0; x < N; x++) {
    const f = (x * px) / N, i = Math.floor(f), t = f - i;
    ix0[x] = i % px; ix1[x] = (i + 1) % px; tx[x] = t * t * (3 - 2 * t);
  }
  for (let y = 0; y < N; y++) {
    const f = (y * py) / N, j = Math.floor(f), t = f - j, ty = t * t * (3 - 2 * t);
    const r0 = (j % py) * px, r1 = ((j + 1) % py) * px, o = y * N;
    for (let x = 0; x < N; x++) {
      const a = lat[r0 + ix0[x]], b = lat[r0 + ix1[x]], c = lat[r1 + ix0[x]], d = lat[r1 + ix1[x]], t2 = tx[x];
      const top = a + (b - a) * t2;
      out[o + x] += amp * (top + (c + (d - c) * t2 - top) * ty);
    }
  }
  return out;
}
function zscore(f) {   // to mean 0, standard deviation 1
  let s = 0, s2 = 0;
  for (let i = 0; i < f.length; i++) { s += f[i]; s2 += f[i] * f[i]; }
  const m = s / f.length, sd = Math.sqrt(Math.max(1e-12, s2 / f.length - m * m));
  for (let i = 0; i < f.length; i++) f[i] = (f[i] - m) / sd;
  return f;
}
// fractal value noise, z-scored; px/py set the coarsest lattice (anisotropic if they differ)
function fbm(N, px, py, oct, seed, gain = 0.5) {
  const out = new Float32Array(N * N);
  let a = 1;
  for (let o = 0; o < oct; o++) { vnoise(out, N, Math.min(N, px << o), Math.min(N, py << o), seed * 7919 + o * 104729, a); a *= gain; }
  return zscore(out);
}
// draw on a 2D canvas (black background, 3 x 3 copies so strokes wrap) and read one channel or RGB back
function canvasDraw(N, bg, draw) {
  const c = document.createElement('canvas');
  c.width = c.height = N;
  const g = c.getContext('2d', { willReadFrequently: true });
  g.fillStyle = bg; g.fillRect(0, 0, N, N);
  for (const dx of [-N, 0, N]) for (const dy of [-N, 0, N]) { g.save(); g.translate(dx, dy); draw(g); g.restore(); }
  return g.getImageData(0, 0, N, N).data;
}
function canvasField(N, draw) {
  const d = canvasDraw(N, '#000', draw), f = new Float32Array(N * N);
  for (let i = 0; i < N * N; i++) f[i] = d[i * 4] / 255;
  return f;
}

// ---------------------------------------------------------------- packing into textures
function dataTexture(data, N, srgb, aniso) {
  const t = new THREE.DataTexture(data, N, N, THREE.RGBAFormat, THREE.UnsignedByteType);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = aniso;
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.needsUpdate = true;
  return t;
}
// col: sRGB 0..1 (3 per texel), rough 0..1, height in metres; ps = metres per texel (or [along u, along v])
function pack(N, col, rough, height, ps, aniso = 1) {
  const psu = Array.isArray(ps) ? ps[0] : ps, psv = Array.isArray(ps) ? ps[1] : ps;
  const a = new Uint8Array(N * N * 4), n = new Uint8Array(N * N * 4);
  const b = (v) => Math.max(0, Math.min(255, Math.round(v * 255)));
  for (let i = 0; i < N * N; i++) { a[i * 4] = b(col[i * 3]); a[i * 4 + 1] = b(col[i * 3 + 1]); a[i * 4 + 2] = b(col[i * 3 + 2]); a[i * 4 + 3] = b(rough[i]); }
  for (let y = 0; y < N; y++) {
    const yr = y * N, yu = ((y + 1) % N) * N, yd = ((y - 1 + N) % N) * N;
    for (let x = 0; x < N; x++) {
      const dx = (height[yr + ((x + 1) % N)] - height[yr + ((x - 1 + N) % N)]) / (2 * psu);
      const dy = (height[yu + x] - height[yd + x]) / (2 * psv);
      const k = 1 / Math.sqrt(dx * dx + dy * dy + 1), o = (yr + x) * 4;
      n[o] = b(0.5 - 0.5 * dx * k); n[o + 1] = b(0.5 - 0.5 * dy * k); n[o + 2] = b(0.5 + 0.5 * k); n[o + 3] = 255;
    }
  }
  return { map: dataTexture(a, N, true, aniso), normalMap: dataTexture(n, N, false, aniso), size: N };
}
const rgb = (hex) => [((hex >> 16) & 255) / 255, ((hex >> 8) & 255) / 255, (hex & 255) / 255];
function stamp(H, N, cx, cy, rad, depth, f) {   // a soft dimple, wrapping
  const R = Math.ceil(rad * 2.5);
  for (let dy = -R; dy <= R; dy++) for (let dx = -R; dx <= R; dx++) {
    const x = (Math.round(cx) + dx + N) % N, y = (Math.round(cy) + dy + N) % N;
    const w = Math.exp(-(dx * dx + dy * dy) / (rad * rad));
    if (w > 0.02) { H[y * N + x] -= depth * w; if (f) f(y * N + x, w); }
  }
}

// ---------------------------------------------------------------- generators
// Each returns { map, normalMap, size } for one tile; the tile's size in metres is the material's `scale`.

// Painted concrete block, running bond: 15 5/8 x 7 5/8 in faces, 3/8 in tooled (concave) joints, 16 x 8 in module.
// Tile = 6 blocks x 12 courses = 2.4384 m square. Semi-gloss off-white paint over the block's open texture: pits,
// slightly eased arrises, joints a few millimetres back and a shade darker.
function genCMU() {
  const N = 1024, T = 2.4384, ps = T / N, MOD = 0.4064, CH = 0.2032, HW = 0.0047625;
  const fine = fbm(N, 256, 256, 2, 3), mid = fbm(N, 40, 40, 3, 4), lo = fbm(N, 5, 5, 3, 5);
  const r = rng(77), shade = new Float32Array(72), rr = new Float32Array(72), tilt = new Float32Array(144);
  for (let i = 0; i < 72; i++) { shade[i] = r() * 2 - 1; rr[i] = r() * 2 - 1; tilt[2 * i] = r() * 2 - 1; tilt[2 * i + 1] = r() * 2 - 1; }
  const P = rgb(0xedeae1);
  const col = new Float32Array(N * N * 3), rough = new Float32Array(N * N), H = new Float32Array(N * N);
  for (let y = 0; y < N; y++) {
    const v = (y + 0.5) * ps, c = Math.floor(v / CH), lv = v - c * CH, dv = Math.min(lv, CH - lv), off = (c & 1) ? MOD / 2 : 0;
    for (let x = 0; x < N; x++) {
      const i = y * N + x, u = (x + 0.5) * ps + off, b = Math.floor(u / MOD), lu = u - b * MOD, du = Math.min(lu, MOD - lu);
      const bi = (c % 12) * 6 + (b % 6), d = Math.min(du, dv);
      let h, k, ro;
      if (d < HW) {   // mortar: concave, recessed, rougher, in its own shadow
        const t = d / HW;
        h = -0.0026 - 0.0016 * (1 - t * t) + 0.00025 * fine[i];
        k = 0.86 + 0.025 * fine[i]; ro = 0.74;
      } else {        // block face: eased arris, faint per-block tilt and shade, open texture
        const e = (d - HW) / 0.0035, s = e < 1 ? (1 - e) * (1 - e) : 0;
        h = -0.0026 * s + 0.0002 * fine[i] + 0.0003 * mid[i] + 0.0006 * (tilt[2 * bi] * (lu / MOD - 0.5) + tilt[2 * bi + 1] * (lv / CH - 0.5));
        k = 1 + 0.012 * shade[bi] + 0.009 * mid[i] + 0.007 * fine[i] - 0.05 * s;
        ro = 0.55 + 0.035 * rr[bi] + 0.03 * fine[i];
      }
      k *= 1 + 0.008 * lo[i];
      col[i * 3] = P[0] * k; col[i * 3 + 1] = P[1] * k; col[i * 3 + 2] = P[2] * k;
      rough[i] = ro; H[i] = h;
    }
  }
  const nP = Math.round(T * T * 900);   // pores in the block face that the paint bridges only partly
  for (let p = 0; p < nP; p++) {
    const cx = r() * N, cy = r() * N, rad = (0.0007 + r() * 0.0016) / ps, dep = 0.0003 + r() * 0.0008, dk = 0.05 + r() * 0.08;
    stamp(H, N, cx, cy, rad, dep, (i, w) => { const m = 1 - dk * w; col[i * 3] *= m; col[i * 3 + 1] *= m; col[i * 3 + 2] *= m; rough[i] = Math.min(0.9, rough[i] + 0.2 * w); });
  }
  return pack(N, col, rough, H, ps, 4);
}

// Sealed concrete slab: grey-beige, mottled at several scales, fine aggregate specks, faint power-trowel arcs (a
// shade darker and glossier), a few stains, and a saw-cut control joint along two edges of the 4 m tile.
function genConcrete() {
  const N = 1024, T = 4.0, ps = T / N;
  const big = fbm(N, 4, 4, 5, 11), mid = fbm(N, 18, 18, 4, 12), fine = fbm(N, 220, 220, 2, 13), blot = fbm(N, 7, 7, 4, 14), scuff = fbm(N, 40, 10, 3, 16);
  const r = rng(15);
  const trowel = canvasField(N, (g) => {
    const q = rng(16);
    g.globalCompositeOperation = 'lighter';
    for (let k = 0; k < 320; k++) {
      const cx = q() * N, cy = q() * N, rad = 50 + q() * 110, a0 = q() * Math.PI * 2;
      g.strokeStyle = `rgba(255,255,255,${0.025 + q() * 0.045})`;
      g.lineWidth = 6 + q() * 22;
      g.beginPath(); g.arc(cx, cy, rad, a0, a0 + 0.8 + q() * 2.2); g.stroke();
    }
  });
  let tm = 0; for (const v of trowel) tm = Math.max(tm, v);
  const crack = canvasField(N, (g) => {
    const q = rng(17);
    for (let k = 0; k < 2; k++) {
      let x = q() * N, y = q() * N, a = q() * Math.PI * 2;
      g.strokeStyle = 'rgba(255,255,255,0.8)'; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y);
      for (let j = 0; j < 60; j++) { a += (q() - 0.5) * 0.9; x += Math.cos(a) * 6; y += Math.sin(a) * 6; g.lineTo(x, y); }
      g.stroke();
    }
  });
  const B = rgb(0xc6c0b5);
  const col = new Float32Array(N * N * 3), rough = new Float32Array(N * N), H = new Float32Array(N * N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const i = y * N + x, t = trowel[i] / tm;
    let k = (1 + 0.07 * big[i] + 0.04 * mid[i] + 0.025 * fine[i] - 0.04 * t) * (1 - 0.35 * crack[i]);
    const s = r();
    if (s < 0.01) k *= 0.8; else if (s < 0.016) k *= 1.07;
    const st = smooth(1.35, 2.3, blot[i]), sc = smooth(1.2, 2.6, scuff[i]);
    const cr = B[0] * k * (1 - 0.1 * st), cg = B[1] * k * (1 - 0.12 * st), cb = B[2] * k * (1 - 0.15 * st);
    col[i * 3] = cr * (1 - 0.04 * sc); col[i * 3 + 1] = cg * (1 - 0.04 * sc); col[i * 3 + 2] = cb * (1 - 0.04 * sc);
    rough[i] = clamp01(0.4 + 0.05 * mid[i] + 0.025 * fine[i] - 0.13 * t + 0.08 * st + 0.12 * sc);
    H[i] = 0.00005 * fine[i] + 0.00012 * t;
  }
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {   // the saw cut, ~5 mm wide, darkened by grime
    const dd = Math.min(Math.min(x + 0.5, N - x - 0.5), Math.min(y + 0.5, N - y - 0.5)) * ps;
    if (dd > 0.012) continue;
    const i = y * N + x, cut = dd < 0.0025, m = cut ? 0.5 : 1 - 0.12 * (1 - dd / 0.012);
    col[i * 3] *= m; col[i * 3 + 1] *= m; col[i * 3 + 2] *= m;
    if (cut) { H[i] = -0.004; rough[i] = 0.85; }
  }
  return pack(N, col, rough, H, ps, 4);
}

// Wood. Grain runs along the texture's v; tile = [width, length] in metres (or one number). rings: growth rings
// across the tile's width; cathedral > 0 slices the log off-centre so the rings arch (plain-sliced veneer), the
// arches' spine on the tile's centre line. Oak is ring-porous: each ring shows as a thin dark line of pores.
function genWood(o) {
  const N = o.N || 512, T = Array.isArray(o.tile) ? o.tile : [o.tile, o.tile], seed = o.seed || 1;
  const w1 = fbm(N, 2, 2, 3, seed + 1), w2 = fbm(N, 7, 4, 2, seed + 2), fib = fbm(N, N / 4, 6, 2, seed + 3);
  const por = fbm(N, N / 2, N / 20, 1, seed + 4), tone = fbm(N, 2, 2, 3, seed + 5), ray = fbm(N, N / 8, N / 2, 1, seed + 6);
  const L = rgb(o.light), D = rgb(o.dark), R0 = o.rough[0], R1 = o.rough[1], lw = o.line ?? 0.1;
  const col = new Float32Array(N * N * 3), rough = new Float32Array(N * N), H = new Float32Array(N * N);
  for (let y = 0; y < N; y++) {
    // the slice's distance from the pith along the grain: a smooth wave gives closed loops; 'saw' climbs steadily
    // (nested arches, as on a door leaf) and jumps back at v = 0.5, i.e. at the ends of a leaf centred on the tile
    const v = y / N, dist = !o.cathedral ? 0 : o.arch === 'saw' ? o.cathedral * (0.12 + 2 * (((v + 0.5) % 1))) : o.cathedral * (1.15 + Math.cos(2 * Math.PI * v));
    for (let x = 0; x < N; x++) {
      const i = y * N + x, u = x / N;
      let s;
      if (o.cathedral) { const U = Math.sin(Math.PI * (u - 0.5)) / Math.PI; s = Math.sqrt(U * U + dist * dist) * o.rings; }
      else s = u * o.rings;
      s += (o.warp ?? 1) * (0.75 * w1[i] + 0.25 * w2[i]);
      const f = s - Math.floor(s), e = (f - 0.5) / lw;
      const line = Math.exp(-e * e), late = smooth(0.25, 0.5, f) * (1 - smooth(0.5, 0.95, f));
      const p = (o.pores ?? 0.5) * smooth(1.3, 2.2, por[i]) * (0.25 + 0.75 * line);
      const t = clamp01((o.contrast ?? 0.6) * (0.75 * line + 0.25 * late) + (o.fiber ?? 0.3) * 0.25 * fib[i] + 0.1 * tone[i] + 0.12);
      const k = (1 + 0.035 * tone[i] + 0.012 * ray[i]) * (1 - 0.3 * p);
      col[i * 3] = (L[0] + (D[0] - L[0]) * t) * k; col[i * 3 + 1] = (L[1] + (D[1] - L[1]) * t) * k; col[i * 3 + 2] = (L[2] + (D[2] - L[2]) * t) * k;
      rough[i] = R0 + (R1 - R0) * clamp01(0.3 * line + 1.2 * p + 0.1 * fib[i]);
      H[i] = -0.00002 * line - 0.00008 * p + 0.000006 * fib[i];
    }
  }
  return pack(N, col, rough, H, [T[0] / N, T[1] / N], 2);
}

// Black epoxy-resin bench top: charcoal, faint mottling, a fine orange peel, hairline scratches and a few dull
// rings and blotches where beakers and solvents sat.
function genEpoxy() {
  const N = 512, T = 1.2, ps = T / N;
  const mott = fbm(N, 5, 5, 4, 31), fine = fbm(N, 128, 128, 2, 32), smudge = fbm(N, 3, 3, 4, 33), peel = fbm(N, 96, 96, 2, 34);
  const scr = canvasField(N, (g) => {
    const q = rng(35);
    for (let k = 0; k < 90; k++) {
      const x = q() * N, y = q() * N, a = q() * Math.PI, l = 20 + q() * 140;
      g.strokeStyle = `rgba(255,255,255,${0.2 + q() * 0.4})`; g.lineWidth = 0.5 + q() * 0.8;
      g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * l * 0.5 + (q() - 0.5) * 12, y + Math.sin(a) * l * 0.5, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
    }
  });
  const stain = canvasField(N, (g) => {
    const q = rng(36);
    for (let k = 0; k < 7; k++) { g.strokeStyle = `rgba(255,255,255,${0.15 + q() * 0.2})`; g.lineWidth = 1.5 + q() * 2; g.beginPath(); g.arc(q() * N, q() * N, 12 + q() * 26, 0, Math.PI * 2); g.stroke(); }
    for (let k = 0; k < 5; k++) {
      const x = q() * N, y = q() * N, rad = 20 + q() * 50, gr = g.createRadialGradient(x, y, 0, x, y, rad);
      gr.addColorStop(0, `rgba(255,255,255,${0.12 + q() * 0.15})`); gr.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gr; g.fillRect(x - rad, y - rad, 2 * rad, 2 * rad);
    }
  });
  const B = rgb(0x33363b);
  const col = new Float32Array(N * N * 3), rough = new Float32Array(N * N), H = new Float32Array(N * N);
  for (let i = 0; i < N * N; i++) {
    const k = 1 + 0.07 * mott[i] + 0.035 * fine[i];
    const w = 0.035 * stain[i] + 0.03 * scr[i];
    for (let c = 0; c < 3; c++) col[i * 3 + c] = B[c] * k + w;
    rough[i] = clamp01(0.3 + 0.045 * smudge[i] + 0.2 * scr[i] + 0.15 * stain[i]);
    H[i] = 0.000025 * peel[i] - 0.00006 * scr[i];
  }
  return pack(N, col, rough, H, ps, 2);
}

// Whiteboard: glossy white with wiping smudges and the ghosts of old marker in blue, green and black.
function genBoard() {
  const N = 512, T = 1.6, ps = T / N;
  const smudge = fbm(N, 3, 3, 4, 41), fine = fbm(N, 64, 64, 2, 42);
  const d = canvasDraw(N, '#fafaf7', (g) => {
    const q = rng(43), inks = ['40,80,200', '30,140,110', '40,40,45'];
    g.lineCap = 'round'; g.lineJoin = 'round';
    for (let k = 0; k < 26; k++) {   // a "line of writing": a run of small loops
      let x = q() * N, y = q() * N;
      g.strokeStyle = `rgba(${inks[Math.floor(q() * 3)]},${0.035 + q() * 0.05})`; g.lineWidth = 1.6 + q() * 1.2;
      g.beginPath(); g.moveTo(x, y);
      const n = 6 + Math.floor(q() * 18);
      for (let j = 0; j < n; j++) { const nx = x + 4 + q() * 8, ny = y + (q() - 0.5) * 10; g.quadraticCurveTo((x + nx) / 2, y + (q() < 0.5 ? -9 : 9), nx, ny); x = nx; y = ny * 0.3 + y * 0.7; }
      g.stroke();
    }
  });
  const col = new Float32Array(N * N * 3), rough = new Float32Array(N * N), H = new Float32Array(N * N);
  for (let i = 0; i < N * N; i++) {
    const s = Math.max(0, smudge[i]), k = 1 - 0.012 * s - 0.004 * fine[i];
    for (let c = 0; c < 3; c++) col[i * 3 + c] = (d[i * 4 + c] / 255) * k;
    const ghost = 1 - d[i * 4] / 250;
    rough[i] = clamp01(0.13 + 0.07 * s + 0.6 * Math.max(0, ghost));
    H[i] = 0.000004 * fine[i];
  }
  return pack(N, col, rough, H, ps, 2);
}

// Hot-dip galvanized sheet: dull silver with a faint spangle (zinc crystals ~2-3 cm, each a slightly different
// sheen, feathered inside), rolling streaks, and a few duller handling marks.
function genGalv() {
  const N = 512, T = 0.8, ps = T / N, G = 32, r = rng(51);
  const sx = new Float32Array(G * G), sy = new Float32Array(G * G), sh = new Float32Array(G * G), sr = new Float32Array(G * G), sa = new Float32Array(G * G), sf = new Float32Array(G * G);
  for (let i = 0; i < G * G; i++) { sx[i] = r(); sy[i] = r(); sh[i] = r() * 2 - 1; sr[i] = r() * 2 - 1; sa[i] = r() * Math.PI; sf[i] = 1.2 + r() * 1.6; }
  const roll = fbm(N, 2, 64, 2, 52), blot = fbm(N, 3, 3, 4, 53), fine = fbm(N, 128, 128, 1, 54);
  const B = rgb(0xcfd3d7), cell = N / G;
  const col = new Float32Array(N * N * 3), rough = new Float32Array(N * N), H = new Float32Array(N * N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const gx = x / cell, gy = y / cell, cx = Math.floor(gx), cy = Math.floor(gy);
    let d1 = 1e9, d2 = 1e9, id = 0, ox = 0, oy = 0;
    for (let j = -1; j <= 1; j++) for (let k = -1; k <= 1; k++) {
      const qx = cx + k, qy = cy + j, ii = (((qy % G) + G) % G) * G + (((qx % G) + G) % G);
      const px = qx + sx[ii], py = qy + sy[ii], dd = (gx - px) ** 2 + (gy - py) ** 2;
      if (dd < d1) { d2 = d1; d1 = dd; id = ii; ox = gx - px; oy = gy - py; } else if (dd < d2) d2 = dd;
    }
    const edge = smooth(0, 0.08, Math.sqrt(d2) - Math.sqrt(d1));
    const feather = Math.sin((ox * Math.cos(sa[id]) + oy * Math.sin(sa[id])) * sf[id] * 18);
    const i = y * N + x, bl = smooth(1.1, 2.4, blot[i]);
    const k = 1 + 0.012 * sh[id] + 0.004 * feather + 0.01 * roll[i] - 0.008 * (1 - edge) + 0.012 * bl + 0.005 * fine[i];
    col[i * 3] = B[0] * k; col[i * 3 + 1] = B[1] * k; col[i * 3 + 2] = B[2] * k * 1.005;
    rough[i] = clamp01(0.34 + 0.035 * sr[id] + 0.01 * feather + 0.06 * bl + 0.02 * (1 - edge));
    H[i] = 0.000005 * feather - 0.000008 * (1 - edge);
  }
  return pack(N, col, rough, H, ps, 2);
}

// Brushed stainless: long fine streaks along u.
function genBrushed() {
  const N = 512, T = 0.5, ps = T / N;
  const s1 = fbm(N, 2, N / 2, 2, 61), s2 = fbm(N, 6, N / 4, 2, 62), blot = fbm(N, 3, 3, 3, 63);
  const B = rgb(0xc5cad0);
  const col = new Float32Array(N * N * 3), rough = new Float32Array(N * N), H = new Float32Array(N * N);
  for (let i = 0; i < N * N; i++) {
    const k = 1 + 0.03 * s1[i] + 0.02 * s2[i] + 0.015 * blot[i];
    for (let c = 0; c < 3; c++) col[i * 3 + c] = B[c] * k;
    rough[i] = clamp01(0.3 + 0.05 * s2[i] + 0.04 * blot[i]);
    H[i] = 0.000004 * s1[i];
  }
  return pack(N, col, rough, H, ps, 2);
}

// Paint on steel or plastic: orange peel, slight mottle, a few dull scuffs.
function genPaint(base, seed, r0 = 0.38, tile = 0.6) {
  const N = 256, ps = tile / N;
  const peel = fbm(N, 48, 48, 2, seed), mott = fbm(N, 4, 4, 3, seed + 1), sc = fbm(N, 12, 3, 3, seed + 2);
  const B = rgb(base);
  const col = new Float32Array(N * N * 3), rough = new Float32Array(N * N), H = new Float32Array(N * N);
  for (let i = 0; i < N * N; i++) {
    const s = smooth(1.3, 2.5, sc[i]), k = 1 + 0.02 * mott[i] + 0.05 * s;
    for (let c = 0; c < 3; c++) col[i * 3 + c] = B[c] * k;
    rough[i] = clamp01(r0 + 0.03 * mott[i] + 0.2 * s);
    H[i] = 0.000012 * peel[i];
  }
  return pack(N, col, rough, H, ps, 1);
}

// Canvas drop cloth: plain weave, soft folds, a few paint and dirt spots.
function genCanvas() {
  const N = 512, T = 0.6, ps = T / N;
  const fold = fbm(N, 3, 5, 4, 71), mott = fbm(N, 8, 8, 3, 72), slub = fbm(N, N / 2, 8, 1, 73);
  const spots = canvasField(N, (g) => {
    const q = rng(74);
    for (let k = 0; k < 14; k++) { const x = q() * N, y = q() * N, rad = 1.5 + q() * 6; g.fillStyle = `rgba(255,255,255,${0.3 + q() * 0.5})`; g.beginPath(); g.ellipse(x, y, rad, rad * (0.5 + q()), q() * 3, 0, Math.PI * 2); g.fill(); }
  });
  const B = rgb(0xe2d9c4);
  const col = new Float32Array(N * N * 3), rough = new Float32Array(N * N), H = new Float32Array(N * N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const i = y * N + x, wx = Math.sin((x * Math.PI * 2) / 3), wy = Math.sin((y * Math.PI * 2) / 3);
    const weave = (((x / 3) | 0) + ((y / 3) | 0)) & 1 ? wx : wy;
    const k = 1 + 0.04 * mott[i] + 0.025 * weave + 0.02 * slub[i] - 0.18 * spots[i];
    col[i * 3] = B[0] * k; col[i * 3 + 1] = B[1] * k; col[i * 3 + 2] = B[2] * k * (1 - 0.05 * spots[i]);
    rough[i] = 0.93;
    H[i] = 0.0025 * fold[i] + 0.00012 * weave;
  }
  return pack(N, col, rough, H, ps, 1);
}

// Anti-fatigue rubber mat: small raised bubbles on a 12 mm hex grid, dust settled between them.
function genRubber() {
  const N = 256, T = 0.3, ps = T / N, pitch = 0.012 / ps;
  const mott = fbm(N, 6, 6, 3, 81);
  const B = rgb(0x50545a);
  const col = new Float32Array(N * N * 3), rough = new Float32Array(N * N), H = new Float32Array(N * N);
  const cols = Math.round(N / pitch), rows = Math.round(N / (pitch * 0.866)) & ~1, px = N / cols, py = N / rows;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    let best = 1e9;
    for (let j = -1; j <= 1; j++) {
      const row = Math.floor(y / py) + j, cy = (row + 0.5) * py, shift = (((row % 2) + 2) % 2) * px * 0.5;
      const cx = Math.round((x - shift) / px) * px + shift;
      for (const ddx of [-px, 0, px]) best = Math.min(best, (x - cx - ddx) ** 2 + (y - cy) ** 2);
    }
    const d = Math.sqrt(best) / (px * 0.36), bump = d < 1 ? Math.sqrt(1 - d * d) : 0, i = y * N + x;
    const k = (1 + 0.04 * mott[i]) * (bump > 0 ? 1 : 1.12);
    for (let c = 0; c < 3; c++) col[i * 3 + c] = B[c] * k;
    rough[i] = bump > 0 ? 0.78 : 0.95;
    H[i] = 0.0018 * bump;
  }
  return pack(N, col, rough, H, ps, 1);
}

// Corrugated cardboard: kraft liner, fibres, a faint telegraph of the flutes (8 mm), a few darker patches.
function genCardboard() {
  const N = 256, T = 0.5, ps = T / N;
  const mott = fbm(N, 5, 5, 3, 91), fibre = fbm(N, N / 2, N / 8, 1, 92), blot = fbm(N, 4, 4, 3, 93);
  const B = rgb(0xb68a58);
  const col = new Float32Array(N * N * 3), rough = new Float32Array(N * N), H = new Float32Array(N * N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const i = y * N + x, flute = Math.cos(((x * ps) / 0.008) * Math.PI * 2), bl = smooth(1.2, 2.4, blot[i]);
    const k = 1 + 0.05 * mott[i] + 0.035 * fibre[i] + 0.012 * flute - 0.1 * bl;
    col[i * 3] = B[0] * k; col[i * 3 + 1] = B[1] * k; col[i * 3 + 2] = B[2] * k * (1 - 0.04 * bl);
    rough[i] = 0.88;
    H[i] = 0.00006 * flute + 0.00002 * fibre[i];
  }
  return pack(N, col, rough, H, ps, 1);
}

// White PVC pipe: almost uniform, extrusion lines along u, satin.
function genPVC() {
  const N = 256, T = 0.5, ps = T / N;
  const s = fbm(N, 2, 64, 2, 101), m = fbm(N, 4, 4, 2, 102);
  const B = rgb(0xf2f2ec);
  const col = new Float32Array(N * N * 3), rough = new Float32Array(N * N), H = new Float32Array(N * N);
  for (let i = 0; i < N * N; i++) {
    const k = 1 + 0.006 * s[i] + 0.008 * m[i];
    for (let c = 0; c < 3; c++) col[i * 3 + c] = B[c] * k;
    rough[i] = 0.42 + 0.04 * m[i];
    H[i] = 0.000003 * s[i];
  }
  return pack(N, col, rough, H, ps, 1);
}

// a small shared noise for large-scale variation (sampled at the material's macro scale, decorrelated from the tile)
let MACRO = null;
function macroTex() {
  if (MACRO) return MACRO;
  const N = 256, a = fbm(N, 3, 3, 5, 201), b = fbm(N, 7, 7, 4, 202), d = new Uint8Array(N * N * 4);
  for (let i = 0; i < N * N; i++) {
    d[i * 4] = Math.max(0, Math.min(255, Math.round(127.5 + 40 * (0.75 * a[i] + 0.35 * b[i]))));
    d[i * 4 + 1] = Math.max(0, Math.min(255, Math.round(127.5 + 40 * b[i])));
    d[i * 4 + 2] = 128; d[i * 4 + 3] = 255;
  }
  MACRO = dataTexture(d, N, false, 1);
  return MACRO;
}

const TCACHE = new Map();
const cached = (key, f) => () => { if (!TCACHE.has(key)) TCACHE.set(key, f()); return TCACHE.get(key); };
// Texture sets by name. The wood ones take options (see genWood) and are cached per option set.
export const TEXTURES = {
  cmu: cached('cmu', genCMU),
  concrete: cached('concrete', genConcrete),
  epoxy: cached('epoxy', genEpoxy),
  board: cached('board', genBoard),
  galv: cached('galv', genGalv),
  brushed: cached('brushed', genBrushed),
  canvas: cached('canvas', genCanvas),
  rubber: cached('rubber', genRubber),
  cardboard: cached('cardboard', genCardboard),
  pvc: cached('pvc', genPVC),
  paint: (base = 0x26282d, seed = 111, rough = 0.38) => cached(`paint${base}|${seed}|${rough}`, () => genPaint(base, seed, rough))(),
  wood: (o) => cached('wood' + JSON.stringify(o), () => genWood(o))(),
  // red-oak veneer: casework (rift-ish, straight) and doors (plain-sliced, cathedral arches)
  oak: () => TEXTURES.wood({ tile: [0.6, 1.2], rings: 60, light: 0xbb7a46, dark: 0x7d4521, seed: 7, warp: 1.5, pores: 0.7, contrast: 0.45, fiber: 0.5, line: 0.12, rough: [0.42, 0.6] }),
  oakDoor: () => TEXTURES.wood({ tile: [1.0, 2.2], rings: 120, cathedral: 0.06, arch: 'saw', light: 0xb8743d, dark: 0x7a3f18, seed: 9, warp: 0.35, pores: 0.6, contrast: 0.5, fiber: 0.45, rough: [0.4, 0.58] }),
};

// ---------------------------------------------------------------- the material
const VERT_DECL = 'varying vec3 vTriP;\nvarying vec3 vTriN;\n';
const VERT_MAIN = `
#ifdef TRI_WORLD
  vTriP = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;
  vTriN = normalize( mat3( modelMatrix ) * objectNormal );
#else
  vTriP = transformed;
  vTriN = objectNormal;
#endif
`;
const FRAG_DECL = `
uniform sampler2D triAlb;
uniform sampler2D triNrm;
uniform sampler2D triMac;
uniform vec2 triScale;
uniform float triMacScale;
uniform vec3 triMacAmp;
uniform float triNScale;
#ifndef TRI_WORLD
uniform mat3 normalMatrix;
#endif
#ifdef TRI_BASE
uniform vec4 triBase;
uniform float triBaseRough;
#endif
varying vec3 vTriP;
varying vec3 vTriN;
`;
// replaces map_fragment: pick the projection, sample albedo + roughness and the macro noise
const FRAG_MAP = `
vec3 triNo = normalize( vTriN );
vec3 triAb = abs( triNo );
vec3 triPx = dFdx( vTriP ), triPy = dFdy( vTriP );
vec2 triM, triGx, triGy;
vec3 triT, triB;
if ( triAb.y > triAb.x && triAb.y > triAb.z ) { triM = vTriP.zx; triGx = triPx.zx; triGy = triPy.zx; triT = vec3( 0.0, 0.0, 1.0 ); triB = vec3( 1.0, 0.0, 0.0 ); }
else if ( triAb.x > triAb.z ) { triM = vTriP.zy; triGx = triPx.zy; triGy = triPy.zy; triT = vec3( 0.0, 0.0, 1.0 ); triB = vec3( 0.0, 1.0, 0.0 ); }
else { triM = vTriP.xy; triGx = triPx.xy; triGy = triPy.xy; triT = vec3( 1.0, 0.0, 0.0 ); triB = vec3( 0.0, 1.0, 0.0 ); }
vec2 triUv = triM / triScale, triDx = triGx / triScale, triDy = triGy / triScale;
vec4 triCol = textureGrad( triAlb, triUv, triDx, triDy );
vec2 triMv = textureGrad( triMac, triM / triMacScale, triGx / triMacScale, triGy / triMacScale ).rg - 0.5;
diffuseColor.rgb *= triCol.rgb * ( 1.0 + triMacAmp.x * triMv.x );
float triRough = triCol.a * ( 1.0 + triMacAmp.y * triMv.y );
float triFlat = 0.0;
#ifdef TRI_BASE
if ( triAb.y < 0.5 ) {   // the vinyl cove base along the foot of the wall
  float hb = triBase.a, fw = max( fwidth( vTriP.y ), 0.0005 );
  float inB = 1.0 - smoothstep( hb - fw, hb + fw, vTriP.y );
  float lip = smoothstep( hb - 0.007 - fw, hb - 0.004, vTriP.y ) * inB;
  vec3 bc = triBase.rgb * ( 1.0 - 0.22 * lip ) * ( 0.9 + 0.1 * smoothstep( 0.0, 0.04, vTriP.y ) ) * ( 1.0 + 0.5 * triMacAmp.x * triMv.x );
  diffuseColor.rgb = mix( diffuseColor.rgb, bc, inB );
  triRough = mix( triRough, triBaseRough, inB );
  triFlat = inB;
}
#endif
`;
const FRAG_ROUGH = 'float roughnessFactor = clamp( roughness * triRough, 0.03, 1.0 );\n';
const FRAG_NORMAL = `
vec3 triTn = textureGrad( triNrm, triUv, triDx, triDy ).xyz * 2.0 - 1.0;
vec3 triD = ( triT * triTn.x + triB * triTn.y ) * triNScale * ( 1.0 - triFlat );
triD -= triNo * dot( triD, triNo );
vec3 triN2 = normalize( triNo * max( triTn.z, 0.1 ) + triD );
#ifdef TRI_WORLD
normal = normalize( ( viewMatrix * vec4( triN2, 0.0 ) ).xyz );
#else
normal = normalize( normalMatrix * triN2 );
#endif
#ifdef DOUBLE_SIDED
normal *= faceDirection;
#endif
`;

/**
 * A MeshStandardMaterial that maps `tex` ({ map, normalMap } from TEXTURES) by position.
 * @param tex     texture set: map = albedo (sRGB) + roughness in alpha, normalMap = tangent-space normals
 * @param opts.scale        metres per texture tile (default 1), or [along u, along v] for a rectangular tile
 * @param opts.space        'object' (default) or 'world' (see the file header)
 * @param opts.normalScale  strength of the normal map (default 1)
 * @param opts.macro        { scale (m), amp, rough }: large-scale albedo / roughness variation from a shared noise
 * @param opts.base         { height (m), color, roughness }: a coloured band from the floor up on vertical faces
 *                          (the wall's vinyl cove base; needs space 'world' or geometry whose y = 0 is the floor)
 * Everything else (color, roughness, metalness, transparent, opacity, side, envMapIntensity...) goes to the
 * MeshStandardMaterial; color tints the texture and roughness multiplies the texture's roughness.
 */
export function triMaterial(tex, { scale = 1, space = 'object', normalScale = 1, macro = null, base = null, ...params } = {}) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 0, ...params });
  const world = space === 'world';
  const u = {
    triAlb: { value: tex.map }, triNrm: { value: tex.normalMap }, triMac: { value: macroTex() },
    triScale: { value: Array.isArray(scale) ? new THREE.Vector2(scale[0], scale[1]) : new THREE.Vector2(scale, scale) }, triMacScale: { value: macro ? macro.scale : 10 },
    triMacAmp: { value: new THREE.Vector3(macro ? macro.amp ?? 0 : 0, macro ? macro.rough ?? 0 : 0, 0) },
    triNScale: { value: normalScale },
  };
  if (base) {
    const c = new THREE.Color(base.color ?? 0xc8b9a5);
    u.triBase = { value: new THREE.Vector4(c.r, c.g, c.b, base.height ?? 0.1016) };
    u.triBaseRough = { value: base.roughness ?? 0.45 };
  }
  const defs = (world ? '#define TRI_WORLD\n' : '') + (base ? '#define TRI_BASE\n' : '');
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = defs + sh.vertexShader
      .replace('#include <common>', '#include <common>\n' + VERT_DECL)
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n' + VERT_MAIN);
    sh.fragmentShader = defs + sh.fragmentShader
      .replace('#include <common>', '#include <common>\n' + FRAG_DECL)
      .replace('#include <map_fragment>', FRAG_MAP)
      .replace('#include <roughnessmap_fragment>', FRAG_ROUGH)
      .replace('#include <normal_fragment_maps>', FRAG_NORMAL);
  };
  const key = `tri2|${world ? 'w' : 'o'}|${base ? 'b' : ''}`;
  m.customProgramCacheKey = () => key;
  // live uniforms: m.userData.tri.triScale.value = 2 etc. Non-enumerable, so clone()/toJSON() don't JSON-copy the textures.
  Object.defineProperty(m.userData, 'tri', { value: u, enumerable: false, configurable: true });
  // Material.copy() drops onBeforeCompile, so a plain clone() would silently lose the texture: rebuild instead.
  m.clone = function () {
    const c = triMaterial(tex, { scale, space, normalScale, macro, base }), cu = c.userData.tri;
    THREE.MeshStandardMaterial.prototype.copy.call(c, this);   // colour, roughness, flags, name
    for (const k in cu) { const s = u[k].value; if (s && s.isVector2 || s && s.isVector4 || s && s.isVector3) cu[k].value.copy(s); else cu[k].value = s; }
    Object.defineProperty(c.userData, 'tri', { value: cu, enumerable: false, configurable: true });
    return c;
  };
  return m;
}

// ---------------------------------------------------------------- the room's materials, by models.js name
// Colours stay near models.js SPEC; where the walk's frames disagree they win (the doors and casework are a more
// saturated orange oak than SPEC's grey-brown, the epoxy is nearer black).
const DEFS = {
  // floor and walls: world space (they never move), so the pattern runs on across slabs, doors and corners
  floor: () => triMaterial(TEXTURES.concrete(), { scale: 4.0, space: 'world', macro: { scale: 13.7, amp: 0.12, rough: 0.35 } }),
  wall: () => triMaterial(TEXTURES.cmu(), { scale: 2.4384, space: 'world', macro: { scale: 7.3, amp: 0.035, rough: 0.15 }, base: { height: 0.1016, color: 0xc7b8a3, roughness: 0.42 } }),
  wallTop: () => new THREE.MeshStandardMaterial({ color: 0x4b5563, roughness: 0.9 }),
  door: () => triMaterial(TEXTURES.oakDoor(), { scale: [1.0, 2.2], macro: { scale: 3.1, amp: 0.06, rough: 0.1 } }),
  doorFrame: () => triMaterial(TEXTURES.paint(0x24262b, 111, 0.36), { scale: 0.6 }),
  woodCab: () => triMaterial(TEXTURES.oak(), { scale: [0.6, 1.2], macro: { scale: 2.9, amp: 0.06 } }),
  woodLight: () => triMaterial(TEXTURES.wood({ tile: [0.6, 1.2], rings: 45, cathedral: 0.05, light: 0xd4a46b, dark: 0xb07b48, seed: 21, warp: 0.5, pores: 0.1, contrast: 0.35, fiber: 0.5, line: 0.14, rough: [0.5, 0.62] }), { scale: [0.6, 1.2], macro: { scale: 2.3, amp: 0.05 } }),
  woodDesk: () => triMaterial(TEXTURES.wood({ tile: [0.8, 1.6], rings: 95, cathedral: 0.05, light: 0x93552d, dark: 0x55280f, seed: 31, warp: 0.4, pores: 0.5, contrast: 0.55, fiber: 0.45, rough: [0.16, 0.28] }), { scale: [0.8, 1.6], macro: { scale: 3.3, amp: 0.07, rough: 0.2 } }),
  plywood: () => triMaterial(TEXTURES.wood({ tile: [1.22, 2.44], rings: 24, cathedral: 0.1, light: 0xdcb47c, dark: 0xb3824c, seed: 41, warp: 1.1, pores: 0.04, contrast: 0.55, fiber: 0.5, line: 0.22, rough: [0.66, 0.8] }), { scale: [1.22, 2.44], macro: { scale: 2.7, amp: 0.06 } }),
  counterBlack: () => triMaterial(TEXTURES.epoxy(), { scale: 1.2, macro: { scale: 3.7, amp: 0.08, rough: 0.2 } }),
  boardWhite: () => triMaterial(TEXTURES.board(), { scale: 1.6, macro: { scale: 4.1, amp: 0.01, rough: 0.3 } }),
  galvSheet: () => triMaterial(TEXTURES.galv(), { scale: 0.8, metalness: 0.5, macro: { scale: 2.9, amp: 0.08, rough: 0.25 } }),
  galvSeam: () => triMaterial(TEXTURES.galv(), { scale: 0.8, color: 0xd0d3d6, metalness: 0.5, roughness: 1.1, macro: { scale: 2.9, amp: 0.08, rough: 0.25 } }),
  galvTrim: () => triMaterial(TEXTURES.galv(), { scale: 0.5, color: 0xf2f4f6, metalness: 0.55, roughness: 0.85, macro: { scale: 2.9, amp: 0.06, rough: 0.2 } }),
  pvc: () => triMaterial(TEXTURES.pvc(), { scale: 0.5 }),
  canvasSolid: () => triMaterial(TEXTURES.canvas(), { scale: 0.6, macro: { scale: 1.7, amp: 0.08 } }),
  canvas: () => triMaterial(TEXTURES.canvas(), { scale: 0.6, transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide }),
  rubber: () => triMaterial(TEXTURES.rubber(), { scale: 0.3, macro: { scale: 1.3, amp: 0.1 } }),
  cardboard: () => triMaterial(TEXTURES.cardboard(), { scale: 0.5, macro: { scale: 1.1, amp: 0.08 } }),
  steel: () => triMaterial(TEXTURES.brushed(), { scale: 0.5, metalness: 0.6 }),
  steelDark: () => triMaterial(TEXTURES.brushed(), { scale: 0.5, color: 0x8d949b, metalness: 0.5, roughness: 1.25 }),
};
// Lazy: a material (and its textures) is generated the first time it is read. Object.keys(MATERIALS) is free.
export const MATERIALS = {};
for (const [k, f] of Object.entries(DEFS)) {
  let m = null;
  Object.defineProperty(MATERIALS, k, { enumerable: true, get: () => { if (!m) { m = f(); m.name = k; } return m; } });
}
