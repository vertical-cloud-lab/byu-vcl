// The room's fixed fittings, rebuilt with tex.js's materials: the sink counter, the built-in L-desk and its open
// shelves, the pass-through shutter, whiteboards, the towel dispensers, fire alarm, signs, disconnect switches, the
// coat rail, the chilled-water drops and the free-standing pillar. Same names and options as the builders they
// replace (models.js, assets.js) and the same envelopes; conventions as there: metres, Y up, origin at the centre of
// the footprint on the floor (or the wall-mounted thing's own bottom), front +Z, back against the wall at -Z.
// Sources: the 30 November walk (t0021_B L-desk and shutter, t0037_B shelves, t0043_B shutter hood, t0201/t0209/
// t0241/t0247/t0489_B sink counter, t0007_B fire alarm, coat rail and doors, t0229_B disconnects, t0349_B drops).
//
// Every part's placement is baked into its geometry (meshes sit at the identity), so object-space texture mapping
// is the same before and after populate.js merges an object's meshes into the object's own frame.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { MATERIALS } from './tex.js';

// ---------------------------------------------------------------- materials
// tex.js names (woodCab, counterBlack, wall, ...) come from MATERIALS; the rest are plain finishes here
const PAL = {
  chrome: [0xe2e6ea, 0.14, 0.9], satin: [0xc4c9cf, 0.28, 0.85], alu: [0xc9cdd1, 0.34, 0.7], hood: [0xdcdedf, 0.36, 0.35],
  black: [0x1d1e21, 0.55, 0], kick: [0x19191b, 0.75, 0], reveal: [0x16140f, 0.9, 0], blackMetal: [0x222325, 0.42, 0.35],
  bronze: [0x2c2926, 0.45, 0.5], greyCap: [0x8f959b, 0.5, 0], greyBox: [0x7d858c, 0.45, 0.3],
  white: [0xf3f3f0, 0.38, 0], plastic: [0xf1f1ee, 0.3, 0], slat: [0xe6e7e4, 0.38, 0.2],
  red: [0xc0262d, 0.42, 0], orange: [0xe8772e, 0.45, 0], yellow: [0xf2c230, 0.45, 0], blue: [0x2f7fd0, 0.4, 0],
  brass: [0xc9a54a, 0.3, 0.8], copper: [0xb8734a, 0.32, 0.85], hose: [0xb7bcc1, 0.45, 0.7], tube: [0x3c8fd8, 0.35, 0],
  marker: [0x2b4fb8, 0.4, 0], eraser: [0x3a3d42, 0.8, 0], paper: [0xf6f4ee, 0.85, 0],
};
const FLAT = new Map();
function flat(c, rough = 0.5, metal = 0, extra = {}) {
  const key = `${c}|${rough}|${metal}|${JSON.stringify(extra)}`;
  if (!FLAT.has(key)) FLAT.set(key, new THREE.MeshStandardMaterial({ color: new THREE.Color(c), roughness: rough, metalness: metal, ...extra }));
  return FLAT.get(key);
}
const LENS = () => flat(0xf7f7f2, 0.25, 0, { emissive: new THREE.Color(0xffffff), emissiveIntensity: 0.25 });
const SMOKE = () => flat(0x17202a, 0.12, 0, { transparent: true, opacity: 0.85 });
function mat(m) {
  if (typeof m !== 'string') return m;
  if (m in MATERIALS) return MATERIALS[m];
  if (PAL[m]) return flat(...PAL[m]);
  return flat(m);   // a colour string
}

// ---------------------------------------------------------------- geometry helpers (transforms baked in)
const V = (p) => new THREE.Vector3(...p);
function add(g, geo, m, cast = true) {
  const mesh = new THREE.Mesh(geo, mat(m));
  mesh.castShadow = cast; mesh.receiveShadow = true;
  g.add(mesh);
  return mesh;
}
// box from its bottom centre; r > 0 rounds the edges; rot = [rx, ry, rz] about its own centre
function box(g, w, h, d, m, x = 0, y = 0, z = 0, r = 0, rot = null) {
  const geo = r > 0 ? new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2 - 1e-4, h / 2 - 1e-4, d / 2 - 1e-4)) : new THREE.BoxGeometry(w, h, d);
  if (rot) geo.applyQuaternion(new THREE.Quaternion().setFromEuler(new THREE.Euler(...rot)));
  geo.translate(x, y + h / 2, z);
  return add(g, geo, m);
}
// box between two x and two y and two z limits
function slab(g, x0, x1, y0, y1, z0, z1, m) {
  if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4 || z1 - z0 < 1e-4) return null;
  return box(g, x1 - x0, y1 - y0, z1 - z0, m, (x0 + x1) / 2, y0, (z0 + z1) / 2);
}
// cylinder: axis 'y' from its bottom centre, 'x' / 'z' centred on (x, y, z)
function cyl(g, r, h, m, x = 0, y = 0, z = 0, seg = 16, axis = 'y', rTop = null) {
  const geo = new THREE.CylinderGeometry(rTop ?? r, r, h, seg);
  if (axis === 'x') { geo.rotateZ(-Math.PI / 2); geo.translate(x, y, z); }
  else if (axis === 'z') { geo.rotateX(Math.PI / 2); geo.translate(x, y, z); }
  else geo.translate(x, y + h / 2, z);
  return add(g, geo, m);
}
function rod(g, a, b, r, m, seg = 10) {
  const va = V(a), vb = V(b), geo = new THREE.CylinderGeometry(r, r, va.distanceTo(vb), seg);
  geo.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), vb.clone().sub(va).normalize()));
  const c = va.add(vb).multiplyScalar(0.5);
  geo.translate(c.x, c.y, c.z);
  return add(g, geo, m);
}
function tube(g, pts, r, m, seg = 24, radial = 8) {
  return add(g, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(V)), seg, r, radial, false), m);
}
function ball(g, r, m, x, y, z) { const geo = new THREE.SphereGeometry(r, 10, 8); geo.translate(x, y, z); return add(g, geo, m); }
// a profile drawn in the (z, y) plane (z out from the wall, y up), extruded along x over [x0, x1]
function extrudeX(g, pts, x0, x1, m, opts = {}) {
  const sh = new THREE.Shape();
  pts.forEach(([z, y, c], i) => { if (i === 0) sh.moveTo(z, y); else if (c) sh.quadraticCurveTo(c[0], c[1], z, y); else sh.lineTo(z, y); });
  sh.closePath();
  const bt = opts.bevel || 0;
  const geo = new THREE.ExtrudeGeometry(sh, { depth: x1 - x0 - 2 * bt, bevelEnabled: bt > 0, bevelSize: bt, bevelThickness: bt, bevelSegments: 3, curveSegments: opts.seg || 10 });
  geo.rotateY(-Math.PI / 2);   // shape x -> +z, extrusion -> -x
  geo.translate(x1 - bt, 0, 0);
  return add(g, geo, m);
}
// satin wire pull, 96 mm centres, standing 25 mm off a face at z0; horizontal or vertical
function pull(g, x, y, z0, vertical = false, len = 0.128) {
  const c = 0.096, so = 0.026, r = 0.0045;
  if (vertical) {
    rod(g, [x, y - len / 2, z0 + so], [x, y + len / 2, z0 + so], r, 'satin', 8);
    for (const s of [-1, 1]) rod(g, [x, y + s * c / 2, z0], [x, y + s * c / 2, z0 + so], 0.004, 'satin', 6);
  } else {
    rod(g, [x - len / 2, y, z0 + so], [x + len / 2, y, z0 + so], r, 'satin', 8);
    for (const s of [-1, 1]) rod(g, [x + s * c / 2, y, z0], [x + s * c / 2, y, z0 + so], 0.004, 'satin', 6);
  }
}
const group = () => new THREE.Group();

// ---------------------------------------------------------------- the sink and eye-rinse counter
// Lab casework: black epoxy top (32 mm) with a 4 in splash, oak base cabinets on a black recessed toe kick, 3 mm
// reveals, satin wire pulls. Bays from the -x end: a bank of drawers (a shallow one over three), then door bays
// (a drawer over one or two doors), the sink base (false front over two doors) under an undermount stainless bowl
// with a gooseneck faucet, wrist blades and an eye-rinse beside it. upperW/upperDx: the wall cabinet's width and
// centre (the real one is two doors over the sink end); sinkDx: the bowl's centre (default 0.95 m in from +x).
export function counter({ w = 1.8, d = 0.66, h = 0.91, top = 'counterBlack', base = 'woodCab', sink = false, upper = false, upperH = 0.75, upperY = 1.45, legs = false, upperW = 0, upperDx = 0, sinkDx = null } = {}) {
  const g = group();
  const tt = 0.032, zb = -d / 2, zf = d / 2, zc = zf - 0.025 - 0.019;   // carcass face: 25 mm overhang + 19 mm fronts
  const SW = 0.56, SD = 0.41, SDEP = 0.19, sz = 0.02;
  const sx = sink ? Math.min(w / 2 - SW / 2 - 0.08, Math.max(-w / 2 + SW / 2 + 0.08, sinkDx ?? w / 2 - 0.95)) : 0;
  // top, cut round the bowl
  const yT = h - tt;
  if (sink) {
    slab(g, -w / 2, sx - SW / 2, yT, h, zb, zf, top);
    slab(g, sx + SW / 2, w / 2, yT, h, zb, zf, top);
    slab(g, sx - SW / 2, sx + SW / 2, yT, h, sz + SD / 2, zf, top);
    slab(g, sx - SW / 2, sx + SW / 2, yT, h, zb, sz - SD / 2, top);
  } else slab(g, -w / 2, w / 2, yT, h, zb, zf, top);
  slab(g, -w / 2, w / 2, h, h + 0.1, zb, zb + 0.019, top);   // splash
  if (legs) {
    for (const s of [-1, 1]) box(g, 0.04, yT, 0.04, 'steelDark', s * (w / 2 - 0.06), 0, zb + 0.08);
    slab(g, -w / 2 + 0.04, w / 2 - 0.04, yT - 0.08, yT, zb + 0.02, zb + 0.04, 'steelDark');
  } else {
    // carcass (hollow under the bowl), a dark plane behind the reveals, the black toe kick
    const yBowl = yT - SDEP - 0.02;
    if (sink) {
      slab(g, -w / 2, w / 2, 0.1, yBowl, zb, zc, base);
      slab(g, -w / 2, sx - SW / 2 - 0.01, yBowl, yT, zb, zc, base);
      slab(g, sx + SW / 2 + 0.01, w / 2, yBowl, yT, zb, zc, base);
      slab(g, sx - SW / 2 - 0.01, sx + SW / 2 + 0.01, yBowl, yT, zb, zb + 0.02, base);
    } else slab(g, -w / 2, w / 2, 0.1, yT, zb, zc, base);
    slab(g, -w / 2 + 0.002, w / 2 - 0.002, 0.1, yT, zc, zc + 0.001, 'reveal');
    slab(g, -w / 2 + 0.004, w / 2 - 0.004, 0, 0.1, zb + 0.02, zc - 0.07, 'kick');
    // bays
    const bays = [];
    let x0 = -w / 2;
    const fill = (a, b) => {
      if (b - a < 0.2) { if (bays.length) bays[bays.length - 1].x1 = b; return; }
      const n = Math.ceil((b - a) / 1.0 - 1e-6);
      for (let i = 0; i < n; i++) { const p = a + ((b - a) * i) / n, q = a + ((b - a) * (i + 1)) / n; bays.push({ x0: p, x1: q, type: q - p >= 0.7 ? 'double' : 'single' }); }
    };
    const dw = Math.min(0.6, w * 0.3);
    bays.push({ x0, x1: x0 + dw, type: 'drawers' }); x0 += dw;
    if (sink) {
      const s0 = Math.max(x0, sx - 0.47), s1 = Math.min(w / 2, sx + 0.47);
      fill(x0, s0); bays.push({ x0: s0, x1: s1, type: 'sink' }); x0 = s1;
    }
    fill(x0, w / 2);
    const rv = 0.003, f0 = zc + 0.001, yb = 0.1, yt = yT - 0.002, TD = 0.15;   // reveal, front plane, front zone
    const front = (a, b, y0, y1) => slab(g, a + rv / 2, b - rv / 2, y0 + rv / 2, y1 - rv / 2, f0, f0 + 0.019, base);
    for (const bay of bays) {
      const { x0: a, x1: b } = bay, cx = (a + b) / 2, zp = f0 + 0.019;
      if (bay.type === 'drawers') {
        const hh = (yt - yb - TD) / 3;
        const ys = [yb, yb + hh, yb + 2 * hh, yt - TD, yt];
        for (let i = 0; i < 4; i++) { front(a, b, ys[i], ys[i + 1]); pull(g, cx, (ys[i] + ys[i + 1]) / 2 + (i === 3 ? 0 : 0.02), zp); }
      } else {
        front(a, b, yt - TD, yt);
        if (bay.type !== 'sink') pull(g, cx, yt - TD / 2, zp);
        const nd = bay.type === 'single' ? 1 : 2;
        for (let i = 0; i < nd; i++) {
          const p = a + ((b - a) * i) / nd, q = a + ((b - a) * (i + 1)) / nd;
          front(p, q, yb, yt - TD);
          const px = nd === 2 ? (i === 0 ? q - 0.045 : p + 0.045) : (cx > sx ? p + 0.045 : q - 0.045);
          pull(g, px, yt - TD - 0.1, zp, true);
        }
      }
    }
  }
  if (sink) {
    // undermount bowl: bottom and four walls in stainless, drain, and the overflow-free flange hidden under the top
    const bx0 = sx - SW / 2, bx1 = sx + SW / 2, bz0 = sz - SD / 2, bz1 = sz + SD / 2, by = yT - SDEP, t = 0.008;
    slab(g, bx0, bx1, by - t, by, bz0, bz1, 'steel');
    slab(g, bx0 - t, bx0, by - t, yT, bz0 - t, bz1 + t, 'steel'); slab(g, bx1, bx1 + t, by - t, yT, bz0 - t, bz1 + t, 'steel');
    slab(g, bx0, bx1, by - t, yT, bz0 - t, bz0, 'steel'); slab(g, bx0, bx1, by - t, yT, bz1, bz1 + t, 'steel');
    cyl(g, 0.043, 0.004, 'chrome', sx, by, sz - 0.05, 24);
    cyl(g, 0.03, 0.005, 'black', sx, by + 0.0005, sz - 0.05, 20);
    // gooseneck faucet with wrist blades
    const fz = zb + 0.019 + 0.09, fy = h;
    cyl(g, 0.032, 0.018, 'chrome', sx, fy, fz, 24);
    tube(g, [[sx, fy + 0.01, fz], [sx, fy + 0.2, fz], [sx, fy + 0.3, fz + 0.012], [sx, fy + 0.365, fz + 0.065], [sx, fy + 0.37, fz + 0.12], [sx, fy + 0.335, fz + 0.175], [sx, fy + 0.27, fz + 0.19]], 0.011, 'chrome', 32, 10);
    cyl(g, 0.013, 0.025, 'chrome', sx, fy + 0.245, fz + 0.19, 12);
    for (const s of [-1, 1]) {
      cyl(g, 0.02, 0.06, 'chrome', sx + s * 0.1, fy, fz, 16);
      box(g, 0.012, 0.012, 0.125, 'chrome', sx + s * 0.1, fy + 0.055, fz + 0.055, 0, [-0.35, s * 0.25, 0]);
    }
    // eye rinse: a swing-down pair of heads on a riser left of the bowl (orange heads, yellow dust caps)
    const ex = sx - SW / 2 - 0.16, ez = fz;
    cyl(g, 0.026, 0.012, 'chrome', ex, fy, ez, 16);
    cyl(g, 0.011, 0.2, 'chrome', ex, fy, ez, 10);
    rod(g, [ex - 0.06, fy + 0.2, ez], [ex + 0.06, fy + 0.2, ez], 0.01, 'chrome', 8);
    for (const s of [-1, 1]) { cyl(g, 0.024, 0.035, 'orange', ex + s * 0.06, fy + 0.2, ez, 14, 'y', 0.028); cyl(g, 0.026, 0.008, 'yellow', ex + s * 0.06, fy + 0.235, ez, 14); }
    box(g, 0.05, 0.012, 0.03, 'yellow', ex, fy + 0.13, ez + 0.02);
    // the EMT conduit along the wall above the splash, with two outlet boxes
    const cx0 = -w / 2 + 0.03, cx1 = ex - 0.05, cyy = h + 0.27;
    if (cx1 - cx0 > 0.3) {
      cyl(g, 0.011, cx1 - cx0, 'alu', (cx0 + cx1) / 2, cyy, zb + 0.013, 10, 'x');
      for (const bx of [cx0 + 0.45, cx1 - 0.35]) {
        box(g, 0.075, 0.12, 0.05, 'alu', bx, cyy - 0.06, zb + 0.025, 0.004);
        box(g, 0.07, 0.115, 0.004, 'greyCap', bx, cyy - 0.0575, zb + 0.052);
        for (const dy of [-0.022, 0.022]) box(g, 0.035, 0.03, 0.006, 'plastic', bx, cyy - 0.015 + dy - 0.015, zb + 0.056, 0.005);
      }
    }
  }
  if (upper) {
    const uw = upperW || w, ux = upperDx || 0, ud = 0.33, z1 = zb + ud - 0.02;
    slab(g, ux - uw / 2, ux + uw / 2, upperY, upperY + upperH, zb, z1, base);
    slab(g, ux - uw / 2 + 0.002, ux + uw / 2 - 0.002, upperY + 0.002, upperY + upperH - 0.002, z1, z1 + 0.001, 'reveal');
    const nd = 2 * Math.max(1, Math.round(uw / 0.9)), rv = 0.003;
    for (let i = 0; i < nd; i++) {
      const p = ux - uw / 2 + (uw * i) / nd, q = ux - uw / 2 + (uw * (i + 1)) / nd;
      slab(g, p + rv / 2, q - rv / 2, upperY + rv / 2, upperY + upperH - rv / 2, z1 + 0.001, z1 + 0.02, base);
      pull(g, i % 2 ? p + 0.04 : q - 0.04, upperY + 0.12, z1 + 0.02, true);
    }
  }
  return g;
}

// ---------------------------------------------------------------- the built-in L-desk
// A glossy dark-stained top (38 mm, eased edges) on slotted wall standards and steel brackets, no base cabinets
// (t0031_B, t0021_B). shelves: the open boxes above run A: light wood inside, black-painted front frame and outer
// skins, a fixed middle shelf and a cleat across the back (t0037_B). Shelf tops sit where the inventory puts things:
// shelfY + 0.025 and shelfY + shelfH / 2 + 0.025. bays: the bays' widths left to right (default: equal, about 0.8 m).
export function wallDesk({ w = 2.8, d = 0.8, h = 0.86, shelves = false, shelfY = 1.3, shelfH = 0.62, shelfW = 0, shelfDx = 0, bays = null } = {}) {
  const g = group();
  const tt = 0.038, zb = -d / 2;
  box(g, w, tt, d, 'woodDesk', 0, h - tt, 0, 0.005);
  slab(g, -w / 2 + 0.02, w / 2 - 0.02, h - tt - 0.07, h - tt, zb, zb + 0.022, 'woodDesk');   // wall cleat
  const n = Math.max(2, Math.round(w / 0.8));
  for (let i = 0; i < n; i++) {
    const x = -w / 2 + 0.16 + (i * (w - 0.32)) / (n - 1), y1 = h - tt;
    box(g, 0.026, 0.5, 0.016, 'satin', x, y1 - 0.52, zb + 0.008);               // standard
    box(g, 0.008, 0.48, 0.002, 'black', x, y1 - 0.51, zb + 0.0165);             // its slots
    box(g, 0.012, 0.035, d * 0.72, 'grey', x, y1 - 0.035, zb + d * 0.36);       // bracket arm
    rod(g, [x, y1 - 0.4, zb + 0.02], [x, y1 - 0.03, zb + d * 0.55], 0.008, 'grey', 8);   // brace
  }
  if (shelves) {
    const sw = shelfW || w, sd = 0.3, sH = shelfH, y0 = shelfY, t = 0.025, x0 = shelfDx - sw / 2, x1 = shelfDx + sw / 2;
    const z0 = zb, z1 = zb + sd, nb = bays ? bays.length : Math.max(2, Math.round(sw / 0.8));
    const edge = (i) => x0 + (bays ? bays.slice(0, i).reduce((a, b) => a + b, 0) : (sw * i) / nb);   // left edge of bay i
    slab(g, x0, x1, y0, y0 + t, z0, z1, 'woodLight');                 // bottom
    slab(g, x0, x1, y0 + sH - t, y0 + sH, z0, z1, 'woodLight');       // top
    slab(g, x0, x0 + t, y0 + t, y0 + sH - t, z0, z1, 'woodLight');    // ends
    slab(g, x1 - t, x1, y0 + t, y0 + sH - t, z0, z1, 'woodLight');
    slab(g, x0 + t, x1 - t, y0 + t, y0 + sH - t, z0, z0 + 0.008, 'woodLight');   // back
    for (let i = 0; i < nb; i++) {
      const a = edge(i) + (i === 0 ? t : 0.01), b = edge(i + 1) - (i === nb - 1 ? t : 0.01);
      slab(g, a, b, y0 + sH / 2, y0 + sH / 2 + t, z0 + 0.008, z1 - 0.012, 'woodLight');      // middle shelf
      slab(g, a, b, y0 + sH - t - 0.1, y0 + sH - t - 0.03, z0 + 0.008, z0 + 0.026, 'woodLight');   // cleat
      if (i > 0) slab(g, edge(i) - 0.01, edge(i) + 0.01, y0 + t, y0 + sH - t, z0 + 0.008, z1, 'woodLight');
    }
    // black face frame and outer skins
    const fz = z1, fw = 0.035;
    slab(g, x0, x1, y0, y0 + fw, fz, fz + 0.01, 'blackMetal');
    slab(g, x0, x1, y0 + sH - fw, y0 + sH, fz, fz + 0.01, 'blackMetal');
    for (const s of [x0, x1 - fw]) slab(g, s, s + fw, y0 + fw, y0 + sH - fw, fz, fz + 0.01, 'blackMetal');
    for (let i = 1; i < nb; i++) { const s = edge(i); slab(g, s - fw / 2, s + fw / 2, y0 + fw, y0 + sH - fw, fz, fz + 0.01, 'blackMetal'); }
    slab(g, x0 - 0.004, x0, y0, y0 + sH, z0, fz + 0.01, 'blackMetal'); slab(g, x1, x1 + 0.004, y0, y0 + sH, z0, fz + 0.01, 'blackMetal');
    slab(g, x0, x1, y0 + sH, y0 + sH + 0.004, z0, fz + 0.01, 'blackMetal'); slab(g, x0, x1, y0 - 0.004, y0, z0, fz + 0.01, 'blackMetal');
  }
  return g;
}

// ---------------------------------------------------------------- the pass-through shutter
// Roll-up counter shutter over the hatch to the corridor (t0043_B, t0021_B, t0055_B): white aluminium slats with
// dark joints running in black steel guides, a bottom bar with a lock, a light-grey coil hood with a rounded nose,
// and the light-wood sill in front. y: bottom of the curtain; hood: its height; ledge: the sill's depth.
export function shutter({ w = 1.2, h = 0.9, y = 1.0, frameW = 0, hood = 0, ledge = 0 } = {}) {
  const g = group();
  const fw = frameW || w + 0.08, gw = Math.max(0.03, (fw - w) / 2), zc = 0.035;
  for (const s of [-1, 1]) {
    const x = s * (w / 2 + gw / 2);
    box(g, gw, h + 0.05, 0.07, 'blackMetal', x, y - 0.04, 0.035);
    box(g, 0.012, h + 0.04, 0.006, 'black', x - s * gw * 0.3, y - 0.035, 0.0705);   // the guide's lip
  }
  slab(g, -w / 2, w / 2, y, y + h, 0.012, 0.018, 'greyBox');   // behind the slat joints
  const yb = y + 0.05, pitch = 0.062, n = Math.max(1, Math.round((h - 0.05) / pitch)), ph = (h - 0.05) / n;
  for (let i = 0; i < n; i++) {
    const y0 = yb + i * ph;
    box(g, w, ph - 0.004, 0.012, 'slat', 0, y0 + 0.002, zc);
    box(g, w, 0.006, 0.004, 'hood', 0, y0 + ph * 0.5 - 0.003, zc + 0.007);   // the slat's rib
  }
  box(g, w, 0.05, 0.03, 'alu', 0, y, zc, 0.004);   // bottom bar, its lock and finger pull
  cyl(g, 0.011, 0.01, 'chrome', 0, y + 0.028, zc + 0.017, 14, 'z');
  for (const s of [-1, 1]) box(g, 0.1, 0.012, 0.02, 'alu', s * w * 0.3, y + 0.01, zc + 0.02, 0.003);
  if (hood > 0) {
    const hd = 0.195, y0 = y + h + 0.04, xh = (fw + 0.04) / 2;
    const prof = [[0, 0], [hd * 0.5, 0], [hd, hood * 0.38, [hd, 0]], [hd, hood], [0, hood]].map(([z, yy, c]) => [z, y0 + yy, c ? [c[0], y0 + c[1]] : null]);
    extrudeX(g, prof, -xh + 0.004, xh - 0.004, 'hood', { seg: 12 });
    for (const s of [-1, 1]) extrudeX(g, prof.map(([z, yy, c]) => [z * 1.03, yy, c ? [c[0] * 1.03, c[1]] : null]), s < 0 ? -xh : xh - 0.004, s < 0 ? -xh + 0.004 : xh, 'alu');
    for (const k of [0.62, 0.82]) slab(g, -xh + 0.004, xh - 0.004, y0 + hood * k, y0 + hood * k + 0.006, hd, hd + 0.003, 'alu');   // stiffening beads
  }
  if (ledge > 0) slab(g, -fw / 2, fw / 2, y - 0.07, y - 0.04, 0, ledge, 'woodLight');
  return g;
}

// ---------------------------------------------------------------- whiteboards
// Satin aluminium frame with grey corner caps, a glossy board (tex.js boardWhite: wipe smudges, ghosts of old
// marker), a full-length tray with end caps, two markers and an eraser.
function board(g, w, h, y0) {
  const fr = 0.022, fd = 0.024;
  box(g, w - 0.01, h - 0.01, 0.012, 'boardWhite', 0, y0 + 0.005, 0.004);
  box(g, w, fr, fd, 'alu', 0, y0 + h - fr, fd / 2 - 0.002, 0.005);
  box(g, w, fr, fd, 'alu', 0, y0, fd / 2 - 0.002, 0.005);
  for (const s of [-1, 1]) box(g, fr, h - 2 * fr, fd, 'alu', s * (w / 2 - fr / 2), y0 + fr, fd / 2 - 0.002, 0.005);
  for (const sx of [-1, 1]) for (const sy of [0, 1]) box(g, 0.034, 0.034, fd + 0.004, 'greyCap', sx * (w / 2 - 0.017), y0 + sy * (h - 0.034), fd / 2 - 0.002, 0.008);
}
function tray(g, tw, y, zf = 0.06) {
  // a shallow channel under the board: back plate, bottom, front lip; end caps; markers and an eraser in it
  slab(g, -tw / 2, tw / 2, y, y + 0.03, -0.001, 0.008, 'alu');
  slab(g, -tw / 2, tw / 2, y, y + 0.006, 0.008, zf - 0.006, 'alu');
  slab(g, -tw / 2, tw / 2, y, y + 0.022, zf - 0.006, zf, 'alu');
  for (const s of [-1, 1]) slab(g, s < 0 ? -tw / 2 - 0.012 : tw / 2, s < 0 ? -tw / 2 : tw / 2 + 0.012, y, y + 0.028, -0.001, zf, 'greyCap');
  cyl(g, 0.0085, 0.13, 'marker', -tw * 0.18, y + 0.015, zf * 0.55, 10, 'x');
  cyl(g, 0.0085, 0.13, 'black', -tw * 0.18 + 0.16, y + 0.015, zf * 0.5, 10, 'x');
  box(g, 0.15, 0.028, 0.05, 'eraser', tw * 0.22, y + 0.006, zf * 0.48, 0.006);
}
export function wallBoard({ w = 1.8, h = 1.2 } = {}) {   // bottom of the board at y = 0, the tray just below it
  const g = group();
  board(g, w, h, 0);
  tray(g, w * 0.7, -0.03);
  return g;
}
export function whiteboard({ w = 2.4, h = 1.2, y = 0.9 } = {}) {   // frame w + 0.04 x h + 0.04 round a w x h board from y
  const g = group();
  board(g, w + 0.04, h + 0.04, y - 0.02);
  tray(g, w * 0.9, y - 0.03);
  return g;
}

// ---------------------------------------------------------------- small wall fittings
// Georgia-Pacific enMotion roll-towel dispenser (t0247_B): white, a convex front rounding into the top, a dark
// smoked window down its left side, the dispensing slot underneath with a towel showing.
export function towelDispenser({ w = 0.3, h = 0.38, d = 0.22, color = '#f4f4f2' } = {}) {
  const g = group();
  const b = 0.012, z0 = -d / 2 + b, z1 = d / 2 - b, y0 = b, y1 = h - b, m = flat(color, 0.32);
  const prof = [[z0, y0 + 0.02], [z0, y1], [z1 - 0.07, y1], [z1, y1 - 0.08, [z1, y1]], [z1 - 0.012, y0 + h * 0.25, [z1 + 0.01, y0 + h * 0.5]], [z1 - 0.07, y0, [z1 - 0.03, y0 + 0.02]]];
  extrudeX(g, prof, -w / 2, w / 2, m, { bevel: b, seg: 12 });
  const win = [[z0 + 0.03, y0 + 0.06], [z0 + 0.03, y1 - 0.03], [z1 - 0.07, y1 - 0.03], [z1 - 0.02, y1 - 0.09, [z1 - 0.02, y1 - 0.03]], [z1 - 0.03, y0 + h * 0.28, [z1 - 0.01, y0 + h * 0.5]], [z1 - 0.09, y0 + 0.05, [z1 - 0.05, y0 + 0.06]]];
  extrudeX(g, win, -w / 2 - 0.002, -w / 2 + 0.003, SMOKE());
  slab(g, -w * 0.38, w * 0.38, 0.004, 0.016, z1 - 0.1, z1 - 0.055, 'black');   // slot
  slab(g, -w * 0.3, w * 0.3, 0.0, 0.03, z1 - 0.08, z1 - 0.078, 'paper');        // the towel's tongue
  cyl(g, 0.012, 0.002, 'greyCap', 0, h * 0.78, z1 + 0.004, 16, 'z');
  slab(g, -0.04, 0.04, h * 0.3, h * 0.3 + 0.008, z1 - 0.006, z1 + 0.002, 'greyCap');
  return g;
}

// Horn/strobe (t0007_B): red back box and body, a clear strobe lens, horn slots, FIRE down the face.
export function fireAlarm() {
  const g = group();
  box(g, 0.13, 0.13, 0.01, 'red', 0, 0, -0.02, 0.004);
  box(g, 0.1, 0.125, 0.04, 'red', 0, 0.0025, 0.0, 0.008);
  box(g, 0.06, 0.03, 0.018, LENS(), 0, 0.088, 0.016, 0.006);
  for (let i = 0; i < 3; i++) box(g, 0.05, 0.004, 0.002, 'black', 0, 0.02 + i * 0.011, 0.0205);
  for (let i = 0; i < 4; i++) box(g, 0.009, 0.007, 0.002, 'white', -0.032, 0.03 + i * 0.012, 0.0205);
  return g;
}

// Signs and small plates on the wall: a plate with eased corners; a coloured header band if `accent`, and grey
// "lines of text" (lighter ones on a dark plate). Anything switch-sized (w, h <= 0.15) and light is drawn as a
// wall switch: a plate with a toggle.
export function wallSign({ w = 0.2, h = 0.25, color = '#1f2226', accent = null } = {}) {
  const g = group();
  const c = new THREE.Color(color), light = c.r + c.g + c.b > 1.8;
  if (!accent && light && w <= 0.1 && h <= 0.15) {
    box(g, w, h, 0.008, flat(color, 0.35), 0, 0, -0.002, 0.004);
    box(g, w * 0.34, h * 0.5, 0.006, flat(color, 0.3), 0, h * 0.25, 0.004, 0.002);
    box(g, w * 0.14, h * 0.2, 0.012, flat(color, 0.3), 0, h * 0.42, 0.006, 0.002, [-0.35, 0, 0]);
    return g;
  }
  box(g, w, h, 0.006, flat(color, light ? 0.45 : 0.4), 0, 0, -0.003, Math.min(0.004, w / 8));
  const ink = light ? flat(0x5b6168, 0.6) : flat(0xb9bec3, 0.5, 0.3);
  let top = h - 0.012;
  if (accent) {
    const bh = h * 0.24;
    box(g, w - 0.012, bh, 0.002, flat(accent, 0.45), 0, h - 0.006 - bh, 0.001);
    box(g, w * 0.5, bh * 0.36, 0.002, flat(0xffffff, 0.5), 0, h - 0.006 - bh * 0.68, 0.002);
    top = h - 0.012 - bh;
  } else if (!light) {   // a plaque: a bright rim and a crest above the text
    for (const s of [-1, 1]) { box(g, w - 0.02, 0.004, 0.002, ink, 0, s < 0 ? 0.008 : h - 0.012, 0.001); box(g, 0.004, h - 0.02, 0.002, ink, s * (w / 2 - 0.012), 0.008, 0.001); }
    cyl(g, Math.min(w, h) * 0.14, 0.002, ink, 0, h * 0.68, 0.001, 20, 'z');
    top = h * 0.48;
  }
  const lines = Math.max(1, Math.floor((top - 0.02) / 0.022));
  for (let i = 0; i < lines; i++) box(g, (w - 0.05) * (i % 3 === 2 ? 0.6 : 0.85), 0.007, 0.002, ink, i % 3 === 2 ? -(w - 0.05) * 0.12 : 0, top - 0.02 - i * 0.022, 0.001);
  return g;
}

// Fused safety switch (t0229_B): ANSI-61 grey enclosure, hinged cover, the operating handle on the right side
// (thrown up = on, red grip), a warning label, conduit connectors on top.
export function disconnect({ w = 0.3, h = 0.4, d = 0.15, color = '#8a929b' } = {}) {
  const g = group();
  const body = flat(color, 0.45, 0.3), zf = d / 2;
  box(g, w, h, d - 0.012, body, 0, 0, -0.006, 0.006);
  box(g, w - 0.01, h - 0.01, 0.012, body, 0, 0.005, zf - 0.006, 0.004);
  for (const yy of [0.25, 0.75]) cyl(g, 0.008, 0.04, body, -w / 2 - 0.002, h * yy - 0.02, zf - 0.01, 10);   // hinges
  slab(g, w * 0.05, w * 0.42, h * 0.62, h * 0.8, zf, zf + 0.001, flat(0xf2f0ea, 0.6));
  slab(g, w * 0.05, w * 0.42, h * 0.76, h * 0.8, zf + 0.0005, zf + 0.0015, 'orange');
  for (let i = 0; i < 3; i++) slab(g, w * 0.08, w * 0.36, h * (0.66 + i * 0.03), h * (0.66 + i * 0.03) + 0.004, zf + 0.0005, zf + 0.0015, 'black');
  const hx = w / 2;
  cyl(g, 0.022, 0.014, 'greyBox', hx + 0.007, h * 0.6, 0.0, 16, 'x');
  box(g, 0.012, 0.11, 0.024, 'blackMetal', hx + 0.018, h * 0.6, 0.0, 0.003, [0.35, 0, 0]);
  box(g, 0.016, 0.045, 0.03, 'red', hx + 0.018, h * 0.6 + 0.085, -0.03, 0.006, [0.35, 0, 0]);
  for (const s of [-1, 1]) cyl(g, 0.016, 0.01, 'alu', s * w * 0.22, h, -0.01, 12);
  return g;
}

// Coat rail (t0007_B, t0499_B): a dark rail with satin double-prong hooks.
export function hook({ n = 3, w = 0.6 } = {}) {
  const g = group();
  box(g, w, 0.07, 0.016, 'bronze', 0, 0.005, 0, 0.004);
  for (let i = 0; i < n; i++) {
    const x = -w / 2 + ((i + 0.5) * w) / n, z0 = 0.008;
    box(g, 0.022, 0.045, 0.008, 'satin', x, 0.018, z0 + 0.004, 0.003);
    tube(g, [[x, 0.03, z0 + 0.006], [x, 0.022, 0.04], [x, 0.022, 0.066], [x, 0.036, 0.078], [x, 0.05, 0.076]], 0.0045, 'satin', 16, 6);
    ball(g, 0.0065, 'satin', x, 0.051, 0.076);
    rod(g, [x, 0.05, z0 + 0.006], [x, 0.074, 0.048], 0.004, 'satin', 6);
    ball(g, 0.006, 'satin', x, 0.074, 0.048);
  }
  return g;
}

// Chilled-water and service drops behind the atomizer (t0349_B): two copper lines in white-jacketed insulation
// down to brass ball valves with yellow levers and braided hose tails at y0, a bare copper line with its own valve
// and blue tubing, all held off a galvanized strut. xs: the three lines' x; the first two are insulated.
export function wallPipes({ h = 3.0, y0 = 1.6, xs = [-0.12, 0.0, 0.18], strutW = 0.75 } = {}) {
  const g = group();
  const ys = y0 + 0.55, zs = 0.041;
  box(g, strutW, 0.041, zs, 'galvTrim', 0.03, ys - 0.02, zs / 2);
  slab(g, 0.03 - strutW / 2, 0.03 + strutW / 2, ys - 0.006, ys + 0.006, zs, zs + 0.001, 'greyBox');
  xs.forEach((x, i) => {
    const ins = i < 2, r = ins ? 0.036 : 0.008, zc = ins ? zs + 0.036 + 0.004 : zs + 0.012;
    const yv = ins ? y0 + 0.03 : y0 + 0.22;   // valve centre
    if (ins) {
      cyl(g, r, h - (yv + 0.07), 'pvc', x, yv + 0.07, zc, 20);
      cyl(g, 0.0145, 0.05, 'copper', x, yv + 0.025, zc, 12);
    } else cyl(g, r, h - (yv + 0.025), 'copper', x, yv + 0.025, zc, 10);
    cyl(g, ins ? 0.022 : 0.015, 0.05, 'brass', x, yv - 0.025, zc, 12);
    box(g, 0.012, 0.012, ins ? 0.02 : 0.016, 'brass', x + 0.012, yv - 0.006, zc, 0.002);
    box(g, 0.11, 0.012, 0.022, 'yellow', x + 0.065, yv + 0.004, zc + 0.006, 0.004);
    if (ins) {
      cyl(g, 0.019, 0.03, 'brass', x, yv - 0.055, zc, 6);
      cyl(g, 0.013, 0.06, 'hose', x, y0 - 0.085, zc, 10);
    } else cyl(g, 0.005, yv - 0.025 - (y0 - 0.05), 'tube', x, y0 - 0.05, zc, 8);
    // a strap round the line at the strut
    box(g, 0.012 + 2 * r, 0.03, 0.006, 'galvTrim', x, ys - 0.015, zc + r + 0.003);
    for (const s of [-1, 1]) box(g, 0.005, 0.03, zc - zs + r, 'galvTrim', x + s * (r + 0.0045), ys - 0.015, (zs + zc + r) / 2);
  });
  return g;
}

// The free-standing pillar: painted block (tex.js `wall`, in world space: its courses and cove base line up with
// the walls'), the corners slightly bullnosed.
export function column({ s = 0.35, h = 2.9 } = {}) {
  const g = group();
  const geo = new RoundedBoxGeometry(s, h, s, 2, 0.019);
  geo.translate(0, h / 2, 0);
  add(g, geo, 'wall');
  return g;
}

export const BUILDERS = { counter, wallDesk, shutter, wallBoard, whiteboard, towelDispenser, fireAlarm, wallSign, disconnect, hook, wallPipes, column };

// for asset_preview.html?samples=1: one of each, with the inventory's options
export const SAMPLES = [
  { kind: 'counter', opts: { w: 2.99, d: 0.76, h: 0.91, sink: true, upper: true, upperW: 1.0, upperDx: 0.95 }, label: 'sink and eye-rinse counter' },
  { kind: 'counter', opts: { w: 1.8 }, label: 'counter (defaults)' },
  { kind: 'wallDesk', opts: { w: 2.782824, d: 0.8, h: 0.9, shelves: true, shelfY: 1.45, shelfH: 0.62, shelfW: 2.417064, shelfDx: -0.18288 }, label: 'L-desk run A + shelves' },
  { kind: 'wallDesk', opts: { w: 2.39268, d: 0.8001, h: 0.9 }, label: 'L-desk run B' },
  { kind: 'shutter', opts: { w: 1.17, h: 1.04, y: 1.05, frameW: 1.3, hood: 0.4, ledge: 0.2 }, label: 'pass-through shutter' },
  { kind: 'wallBoard', opts: { w: 2.2, h: 1.15 }, label: 'whiteboard (wallBoard)' },
  { kind: 'whiteboard', opts: { w: 2.2, h: 1.15, y: 0.95 }, label: 'whiteboard (models.js)' },
  { kind: 'towelDispenser', opts: {}, label: 'towel dispenser' },
  { kind: 'fireAlarm', opts: {}, label: 'fire alarm' },
  { kind: 'wallSign', opts: { w: 0.25, h: 0.18, color: '#f4f4f2', accent: '#1f4fa8' }, label: 'NOTICE sign' },
  { kind: 'wallSign', opts: { w: 0.26, h: 0.32, color: '#1f2226' }, label: 'BYU plaque' },
  { kind: 'wallSign', opts: { w: 0.14, h: 0.2, color: '#1f2226', accent: '#5cc93f' }, label: 'green sign holder' },
  { kind: 'wallSign', opts: { w: 0.08, h: 0.12, color: '#f4f4f2' }, label: 'light switch' },
  { kind: 'disconnect', opts: {}, label: 'disconnect 1' },
  { kind: 'hook', opts: { n: 3, w: 0.45 }, label: 'coat rail' },
  { kind: 'wallPipes', opts: { h: 3.4, y0: 1.62 }, label: 'chilled-water drops' },
  { kind: 'column', opts: { s: 0.48, h: 3.4 }, label: 'pillar' },
];
