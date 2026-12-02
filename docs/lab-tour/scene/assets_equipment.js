// The lab's equipment, modelled from the walk-through frames of 30 November (take 2): the rePowder atomizer and its
// heat exchanger, the gas cylinders, the OT-2 under its blackout box, the H2D, the PiPER cell and the small instruments.
// Same conventions as models.js / assets.js: metres, Y up, origin at the centre of the footprint on whatever the thing
// stands on (bottom at y = 0), front facing +Z. Every builder takes exactly the opts of the builder it replaces (new
// optional opts are listed beside each), so this module can be merged over models.js BUILDERS and assets.js
// ASSET_BUILDERS. Materials and canvas textures are cached; nothing here is random. Decals (lettering, logos, screens)
// are UV-mapped canvas textures whose corner texel is the plain base colour (or fully transparent, for alphaTest
// lettering), so they degrade to plain colour if a merge drops the uv attribute.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mat as mdMat } from './models.js';

// ---------------------------------------------------------------- materials and textures (cached)
const MATS = new Map();
function mt(color, { rough = 0.6, metal = 0, map = null, emissive = null, ei = 0.6, emap = null, opacity = 1, side = null, alphaTest = 0, flat = false, bump = null, bs = 0.002 } = {}) {
  const key = [color, rough, metal, map && map.uuid, emissive, ei, emap && emap.uuid, opacity, side, alphaTest, flat, bump && bump.uuid, bs].join('|');
  if (!MATS.has(key)) {
    const p = { color: new THREE.Color(color), roughness: rough, metalness: metal };
    if (map) p.map = map;
    if (emissive) { p.emissive = new THREE.Color(emissive); p.emissiveIntensity = ei; if (emap) p.emissiveMap = emap; }
    if (opacity < 1) { p.transparent = true; p.opacity = opacity; p.depthWrite = false; }
    if (side) p.side = side;
    if (alphaTest) p.alphaTest = alphaTest;
    if (flat) p.flatShading = true;
    if (bump) { p.bumpMap = bump; p.bumpScale = bs; }
    MATS.set(key, new THREE.MeshStandardMaterial(p));
  }
  return MATS.get(key);
}
// the shared palette, read off the frames
const PAL = {
  steel: ['#d5d9dd', { rough: 0.3, metal: 0.45 }],          // brushed stainless (rePowder, vacuum drum)
  steelSatin: ['#c4c9ce', { rough: 0.38, metal: 0.45 }],
  steelDark: ['#80878e', { rough: 0.45, metal: 0.45 }],
  alu: ['#d8dce0', { rough: 0.32, metal: 0.45 }],
  chrome: ['#e6e9ec', { rough: 0.15, metal: 0.7 }],
  amzBlue: ['#2443c4', { rough: 0.42, metal: 0.25 }],        // AMAZEMET cabinet blue
  capSilver: ['#dfe2e5', { rough: 0.3, metal: 0.45, flat: true }],
  felt: ['#4f545b', { rough: 0.97, flat: true }],            // the grey felt ring on the rePowder
  black: ['#1c1e21', { rough: 0.55 }],
  blackGloss: ['#15181b', { rough: 0.22, metal: 0.1 }],
  rubber: ['#202225', { rough: 0.9 }],
  greyDark: ['#3f444b', { rough: 0.6 }],
  grey: ['#9aa1a9', { rough: 0.6 }],
  greyLight: ['#c8cdd2', { rough: 0.5, metal: 0.1 }],
  white: ['#f2f2ef', { rough: 0.5 }],
  offwhite: ['#e6e2da', { rough: 0.6 }],
  red: ['#c4232b', { rough: 0.45 }],
  yellow: ['#f2c230', { rough: 0.45 }],
  orange: ['#e8772e', { rough: 0.5 }],
  brass: ['#c9a54a', { rough: 0.32, metal: 0.75 }],
  blueHose: ['#3d8fe0', { rough: 0.5 }],
  redHose: ['#b8322b', { rough: 0.6 }],
  pvc: ['#f3f3ee', { rough: 0.45 }],
  canvas: ['#e2d8c2', { rough: 0.97, side: THREE.DoubleSide }],
  glass: ['#cfe3ee', { rough: 0.05, opacity: 0.22 }],
  glassTint: ['#0f151b', { rough: 0.08, metal: 0.2, opacity: 0.62 }],
  smoke: ['#2c3540', { rough: 0.1, opacity: 0.5 }],
  lens: ['#0b0d10', { rough: 0.08, metal: 0.3 }],
  pcb: ['#1e7a3c', { rough: 0.6 }],
  ledGreen: ['#30ff70', { emissive: '#30ff70', ei: 1.2 }],
  ledBlue: ['#3a7bff', { emissive: '#3a7bff', ei: 1.6 }],
  ledAmber: ['#ffb020', { emissive: '#ffb020', ei: 1.0 }],
  ledWhite: ['#ffffff', { emissive: '#ffffff', ei: 0.9 }],
};
const P = (n) => mt(...PAL[n]);
// models.js material names some opts still use (m: 'red', 'yellow', 'greyDark', 'cylinder', ...)
const MD_COLOR = { red: '#c0262d', yellow: '#f2c230', greyDark: '#3f444b', grey: '#9aa1a9', black: '#1f2226', white: '#f4f4f2',
  cylinder: '#1f2b5c', blue: '#2338b5', bluePlate: '#2456d6', pink: '#e94c9b', orange: '#e8772e', green: '#2f7d4a', steelDark: '#6f767e',
  steel: '#c5cad0', offwhite: '#e6e2da', beige: '#cdbf9f', cabinetGrey: '#8d949c', plywood: '#c8a06a', cardboard: '#b68a58' };
const colorOf = (m, dflt) => (typeof m === 'string' ? (m.startsWith('#') ? m : MD_COLOR[m] || dflt) : dflt);

const TEX = new Map();
function canvasTex(key, w, h, draw, { repeat = null, srgb = true } = {}) {
  if (TEX.has(key)) return TEX.get(key);
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const x = c.getContext('2d');
  draw(x, w, h);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  TEX.set(key, t);
  return t;
}
// lettering on a transparent canvas (use with alphaTest): lines = [[text, sizeFraction, weight, letterSpacingPx]]
function textTex(key, lines, { w = 512, h = 128, color = '#2a2e33', align = 'center', font = 'Lato, "Liberation Sans", Arial, sans-serif' } = {}) {
  return canvasTex(key, w, h, (x) => {
    x.clearRect(0, 0, w, h);
    x.fillStyle = color; x.textBaseline = 'middle'; x.textAlign = align;
    const n = lines.length;
    lines.forEach(([t, s, wt = 700, ls = 0], i) => {
      x.font = `${wt} ${Math.round(h * s)}px ${font}`;
      if ('letterSpacing' in x) x.letterSpacing = `${ls}px`;
      x.fillText(t, align === 'center' ? w / 2 : align === 'left' ? 4 : w - 4, h * (i + 0.5) / n);
    });
  });
}
// an opaque label: dark lettering on a light card (the corner texel is the card colour)
function labelTex(key, lines, { w = 256, h = 128, bg = '#f4f4f0', color = '#1f2226', border = null } = {}) {
  return canvasTex(key, w, h, (x) => {
    x.fillStyle = bg; x.fillRect(0, 0, w, h);
    if (border) { x.strokeStyle = border; x.lineWidth = 6; x.strokeRect(5, 5, w - 10, h - 10); }
    x.fillStyle = color; x.textBaseline = 'middle'; x.textAlign = 'center';
    lines.forEach(([t, sz, wt = 700], i) => { x.font = `${wt} ${Math.round(h * sz)}px Lato, "Liberation Sans", Arial, sans-serif`; x.fillText(t, w / 2, h * (i + 0.5) / lines.length); });
  });
}
// a seeded generator for the few hand-placed irregularities (deterministic)
function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// touchscreen / LCD faces. Corner texel = the screen's dark background.
function uiTex(kind) {
  return canvasTex('ui:' + kind, 256, 192, (x, w, h) => {
    x.fillStyle = '#05080c'; x.fillRect(0, 0, w, h);
    if (kind === 'hmi') {       // AMAZEMET HMI: header bar, process diagram, value tiles (mostly dark: the screen idles)
      x.fillStyle = '#0d2a5c'; x.fillRect(6, 6, w - 12, 20);
      x.fillStyle = '#8fb3e8'; x.fillRect(12, 12, 60, 8); x.fillRect(w - 52, 12, 40, 8);
      x.strokeStyle = '#2f5fa8'; x.lineWidth = 3; x.strokeRect(20, 40, 110, 120);
      x.beginPath(); x.moveTo(75, 40); x.lineTo(75, 18 + 40); x.stroke();
      x.fillStyle = '#1d4e9c';
      for (let i = 0; i < 4; i++) x.fillRect(148, 40 + i * 30, 92, 22);
      x.fillStyle = '#7fd0ff'; for (let i = 0; i < 4; i++) x.fillRect(156, 47 + i * 30, 40, 8);
      x.fillStyle = '#2fbf71'; x.fillRect(20, 168, 50, 14); x.fillStyle = '#c94040'; x.fillRect(80, 168, 50, 14);
    } else if (kind === 'small') {   // the furnace head's little touchscreen
      x.fillStyle = '#0f3a73'; x.fillRect(8, 8, w - 16, 34);
      x.fillStyle = '#9cc3f5'; x.fillRect(18, 18, 90, 12);
      x.fillStyle = '#16305a'; x.fillRect(8, 52, w - 16, h - 64);
      x.fillStyle = '#e9eef5'; x.font = 'bold 54px Arial'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('25 °C', w / 2, 112);
    } else if (kind === 'lcd') {     // balance read-out: grey-green LCD with digits
      x.fillStyle = '#9fb7a0'; x.fillRect(10, 30, w - 20, h - 60);
      x.fillStyle = '#1d2a1f'; x.font = 'bold 84px "Liberation Mono", monospace'; x.textAlign = 'right'; x.textBaseline = 'middle';
      x.fillText('0.000', w - 40, h / 2 + 4); x.font = 'bold 40px Arial'; x.fillText('g', w - 16, h / 2 + 16);
    } else if (kind === 'led') {     // red 7-segment style (bench scale)
      x.fillStyle = '#ff3b2f'; x.font = 'bold 96px "Liberation Mono", monospace'; x.textAlign = 'right'; x.textBaseline = 'middle';
      x.fillText('0.00', w - 22, h / 2 + 6);
    } else if (kind === 'oled') {    // AirGradient ONE: white text on black
      x.fillStyle = '#e8f6ff'; x.font = 'bold 58px Arial'; x.textAlign = 'left'; x.textBaseline = 'middle';
      x.fillText('412', 22, 60); x.font = 'bold 28px Arial'; x.fillText('ppm CO2', 22, 108); x.fillText('21.4°C  38%', 22, 150);
    } else if (kind === 'printer') { // H2D screen
      x.fillStyle = '#1b1f24'; x.fillRect(6, 6, w - 12, h - 12);
      x.fillStyle = '#3ad27a'; x.fillRect(16, 16, 70, 10); x.fillStyle = '#d6dbe0'; x.fillRect(16, 40, 140, 10); x.fillRect(16, 60, 100, 10);
    }
  });
}
// black corrugated board: soft vertical flutes (about 7 mm apart at the panel sizes used)
function fluteTex() {
  return canvasTex('flutes', 256, 8, (x, w) => {
    for (let i = 0; i < w; i++) { const v = 0.5 + 0.5 * Math.cos((i / 25.6) * Math.PI * 2); const c = Math.round(38 + 4 * v); x.fillStyle = `rgb(${c},${c + 2},${c + 5})`; x.fillRect(i, 0, 1, 8); }
  }, { repeat: [8, 1] });
}
// pine: wavy grain along v (for upright boards) or along u (horizontal boards)
function pineTex(horizontal) {
  return canvasTex('pine' + (horizontal ? 'H' : 'V'), 256, 256, (x, w, h) => {
    x.fillStyle = '#ddb98a'; x.fillRect(0, 0, w, h);
    const r = rng(horizontal ? 7 : 3);
    for (let k = 0; k < 26; k++) {
      const p0 = r() * w, amp = 2 + r() * 5, col = r() < 0.35 ? 'rgba(160,110,60,0.45)' : 'rgba(185,135,80,0.35)';
      x.strokeStyle = col; x.lineWidth = 1 + r() * 2.5; x.beginPath();
      for (let s = 0; s <= 32; s++) { const q = (s / 32) * h, o = p0 + amp * Math.sin(s * 0.45 + k); if (horizontal) (s ? x.lineTo(q, o) : x.moveTo(q, o)); else (s ? x.lineTo(o, q) : x.moveTo(o, q)); }
      x.stroke();
    }
    x.fillStyle = '#ddb98a'; x.fillRect(0, h - 4, 4, 4);   // plain corner texel
  });
}

// ---------------------------------------------------------------- geometry helpers (bottom-centred like models.js)
const G = () => new THREE.Group();
function sh(m) { m.castShadow = true; m.receiveShadow = true; return m; }
const M_ = (m) => (typeof m === 'string' ? (PAL[m] ? P(m) : mt(m)) : m);
function box(g, w, h, d, m, x = 0, y = 0, z = 0, r = 0) {
  const geo = r > 0 ? new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2, h / 2, d / 2)) : new THREE.BoxGeometry(w, h, d);
  const mesh = sh(new THREE.Mesh(geo, M_(m)));
  mesh.position.set(x, y + h / 2, z);
  g.add(mesh);
  return mesh;
}
function cyl(g, r, h, m, x = 0, y = 0, z = 0, seg = 24, rTop = null, open = false) {
  const mesh = sh(new THREE.Mesh(new THREE.CylinderGeometry(rTop ?? r, r, h, seg, 1, open), M_(m)));
  mesh.position.set(x, y + h / 2, z);
  g.add(mesh);
  return mesh;
}
// cylinder lying along x / z (centre given)
function cylX(g, r, l, m, x, y, z, seg = 20) { const c = cyl(g, r, l, m, 0, -l / 2, 0, seg); c.rotation.z = Math.PI / 2; c.position.set(x, y, z); return c; }
function cylZ(g, r, l, m, x, y, z, seg = 20) { const c = cyl(g, r, l, m, 0, -l / 2, 0, seg); c.rotation.x = Math.PI / 2; c.position.set(x, y, z); return c; }
function rod(g, a, b, r, m, seg = 10, rB = null) {
  const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b);
  const mesh = sh(new THREE.Mesh(new THREE.CylinderGeometry(rB ?? r, r, va.distanceTo(vb), seg), M_(m)));
  mesh.position.copy(va).add(vb).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), vb.clone().sub(va).normalize());
  g.add(mesh);
  return mesh;
}
function lathe(g, profile, m, seg = 28, x = 0, y = 0, z = 0) {
  const mesh = sh(new THREE.Mesh(new THREE.LatheGeometry(profile.map(([r, yy]) => new THREE.Vector2(r, yy)), seg), M_(m)));
  mesh.position.set(x, y, z);
  g.add(mesh);
  return mesh;
}
function hose(g, pts, r, m, seg = 24, rad = 6) {
  const curve = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)));
  const mesh = sh(new THREE.Mesh(new THREE.TubeGeometry(curve, seg, r, rad, false), M_(m)));
  g.add(mesh);
  return mesh;
}
function torus(g, R, t, m, x, y, z, rad = 8, tub = 24, axis = [0, 1, 0]) {
  const mesh = sh(new THREE.Mesh(new THREE.TorusGeometry(R, t, rad, tub), M_(m)));
  mesh.position.set(x, y, z);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(...axis).normalize());
  g.add(mesh);
  return mesh;
}
// a flat decal (plane) facing +z by default; rotate with ry (about y) for side faces
function decal(g, w, h, m, x, y, z, ry = 0, rx = 0) {
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), M_(m));
  mesh.position.set(x, y, z); mesh.rotation.set(rx, ry, 0, 'YXZ');
  mesh.receiveShadow = true;
  g.add(mesh);
  return mesh;
}
// a thin sheet (plane, double-sided material) centred at (x, y, z) in the x-y plane, displaced toward +z by f(u, v)
// (u, v in 0..1 from the bottom-left): cardboard and cloth that sag or belly out
function bowPanel(g, w, h, m, x, y, z, f, sx = 10, sy = 6) {
  const geo = new THREE.PlaneGeometry(w, h, sx, sy), pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) pos.setZ(i, f(pos.getX(i) / w + 0.5, pos.getY(i) / h + 0.5));
  geo.computeVertexNormals();
  const mesh = sh(new THREE.Mesh(geo, M_(m)));
  mesh.position.set(x, y, z);
  g.add(mesh);
  return mesh;
}
// a vertical prism from a plan outline [[x, z], ...] (counter-clockwise seen from above), from y0 up h
function prism(g, pts, h, m, y0 = 0, bevel = 0, curveSeg = 12, shapeFn = null) {
  const s = new THREE.Shape();
  if (shapeFn) shapeFn(s); else { s.moveTo(pts[0][0], -pts[0][1]); for (const [x, z] of pts.slice(1)) s.lineTo(x, -z); s.closePath(); }
  const geo = new THREE.ExtrudeGeometry(s, { depth: h - 2 * bevel, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelOffset: -bevel, bevelSegments: 2, curveSegments: curveSeg });
  const mesh = sh(new THREE.Mesh(geo, M_(m)));
  mesh.rotation.x = -Math.PI / 2;
  mesh.position.y = y0 + bevel;
  g.add(mesh);
  return mesh;
}
// scale a model built at its nominal size so that its bounding box is exactly w x h x d, centred, bottom at y = 0
function fitTo(inner, w, h, d) {
  const outer = G();
  outer.add(inner);
  inner.updateMatrixWorld(true);
  const bb = new THREE.Box3().setFromObject(inner), s = bb.getSize(new THREE.Vector3()), c = bb.getCenter(new THREE.Vector3());
  const k = new THREE.Vector3(w / s.x, h / s.y, d / s.z);
  inner.scale.copy(k);
  inner.position.set(-c.x * k.x, -bb.min.y * k.y, -c.z * k.z);
  return outer;
}

// ================================================================ the powder line
// The rePowder's stainless parts, shared by `repowder` and `steelHousing`: the lower housing (flat front with the
// door and its vent slots, flat top, the right end rounded), the furnace head (stainless drum lettered rePOWDER, the
// faceted silver cap with its small touchscreen, knob and toggle latch) and the grey felt ring with its sleeve.
// t0317_B (and t0317_A, t0313_B) show all of it from the front right.
function rpHousing(g, x0, x1, z0, z1, y0, y1) {
  const r = (z1 - z0) / 2, cx = x1 - r, cz = (z0 + z1) / 2;
  prism(g, null, y1 - y0, 'steel', y0, 0.008, 16, (s) => {
    s.moveTo(x0, -z0); s.lineTo(x0, -z1); s.lineTo(cx, -z1);
    s.absarc(cx, -cz, r, -Math.PI / 2, Math.PI / 2, false);
    s.lineTo(x0, -z0);
  });
  // the door on the flat front: a raised satin panel in a dark gap, vent slots whose tops climb to the right
  const dx0 = x0 + 0.025, dx1 = cx - 0.01, dy0 = y0 + 0.05, dy1 = y1 - 0.04, dw = dx1 - dx0, dh = dy1 - dy0, dcx = (dx0 + dx1) / 2;
  box(g, dw + 0.008, dh + 0.008, 0.002, 'greyDark', dcx, dy0 - 0.004, z1 + 0.001);
  box(g, dw, dh, 0.006, 'steelSatin', dcx, dy0, z1 + 0.003);
  const n = 10;
  for (let i = 0; i < n; i++) {
    const x = dx0 + 0.035 + i * ((dw - 0.11) / (n - 1)), top = dy0 + dh * (0.52 + 0.1 * i / (n - 1)), bot = dy0 + 0.06;
    box(g, 0.007, top - bot, 0.002, 'black', x, bot, z1 + 0.0065);
  }
  box(g, 0.012, dh * 0.9, 0.01, 'steelDark', dx0 + 0.006, dy0 + dh * 0.05, z1 + 0.005);           // hinge
  box(g, 0.02, 0.07, 0.016, 'steelDark', dx1 - 0.02, dy0 + dh * 0.45, z1 + 0.008, 0.004);          // handle
  const logo = textTex('rp-door', [['AMAZEMET', 0.34, 800, 3], ['rePOWDER', 0.3, 700, 2]], { w: 256, h: 128, color: '#3a3f46' });
  decal(g, 0.11, 0.055, mt('#ffffff', { rough: 0.5, map: logo, alphaTest: 0.5 }), dx1 - 0.075, dy1 - 0.12, z1 + 0.0066);
  box(g, 0.05, 0.022, 0.035, 'steelSatin', cx + r * 0.3, y1, z0 + 0.06);                            // a stub on the top
}
function rpFurnace(g, fx, fz, y0, R, H) {
  box(g, R * 1.3, 0.05, R * 1.3, 'steelSatin', fx, y0, fz, 0.008);                                 // neck block
  const yb = y0 + 0.05;
  cyl(g, R * 1.04, 0.016, 'steelSatin', fx, yb, fz, 40);
  cyl(g, R, H, 'steel', fx, yb, fz, 40);
  cyl(g, R * 1.03, 0.014, 'steelSatin', fx, yb + H - 0.014, fz, 40);
  // rePOWDER lettering wrapped round the drum, centred a little right of the front (it faces the walk's camera)
  const L = 1.7, lt = textTex('rp-drum', [['rePOWDER', 0.78, 700, 6]], { w: 512, h: 96, color: '#3b4047' });
  const lab = new THREE.Mesh(new THREE.CylinderGeometry(R + 0.0012, R + 0.0012, H * 0.2, 32, 1, true, 0.25 - L / 2, L), mt('#ffffff', { rough: 0.45, map: lt, alphaTest: 0.5 }));
  lab.position.set(fx, yb + H * 0.42, fz); g.add(lab);
  // the faceted cap: an octagonal frustum, flat facet to the front
  const capH = R * 0.85, yc = yb + H;
  const cap = sh(new THREE.Mesh(new THREE.CylinderGeometry(R * 0.6, R * 1.02, capH, 8), P('capSilver')));
  cap.rotation.y = Math.PI / 8; cap.position.set(fx, yc + capH / 2, fz); g.add(cap);
  const ap = Math.cos(Math.PI / 8), slope = Math.atan2(capH, (R * 1.02 - R * 0.6) * ap);
  const scr = G(); scr.position.set(fx, yc + capH * 0.48, fz + R * 0.81 * ap + 0.002); scr.rotation.x = -(Math.PI / 2 - slope);
  box(scr, R * 0.66, R * 0.5, 0.004, 'black', 0, -R * 0.25, -0.002);
  decal(scr, R * 0.58, R * 0.42, mt('#ffffff', { rough: 0.25, map: uiTex('small'), emissive: '#ffffff', ei: 0.55, emap: uiTex('small') }), 0, 0, 0.0012);
  g.add(scr);
  const kn = sh(new THREE.Mesh(new THREE.SphereGeometry(R * 0.11, 12, 8), P('black')));
  kn.position.set(fx + R * 0.72, yc + capH * 0.55, fz + R * 0.3); g.add(kn);
  // toggle latch on the right of the drum
  box(g, 0.024, H * 0.5, 0.014, 'steelSatin', fx + R + 0.008, yb + H * 0.45, fz + R * 0.3);
  rod(g, [fx + R + 0.02, yb + H * 0.95, fz + R * 0.3], [fx + R + 0.045, yb + H * 0.62, fz + R * 0.34], 0.008, 'steelSatin', 8);
  box(g, 0.05, 0.05, 0.05, 'steelSatin', fx + R * 0.75, yb - 0.05, fz + R * 0.45, 0.006);       // latch foot block on the housing
}
function rpFelt(g, x, y, z, s = 1) {
  // the lumpy grey felt ring lying tilted toward the front left, and its sleeve over the housing's front-left edge
  torus(g, 0.075 * s, 0.047 * s, 'felt', x, y, z, 7, 14, [-0.55, 0.62, 0.56]);
  rod(g, [x + 0.04 * s, y - 0.035 * s, z + 0.02 * s], [x + 0.115 * s, y - 0.085 * s, z + 0.075 * s], 0.036 * s, 'felt', 9, 0.042 * s);
}

// AMAZEMET rePowder ultrasonic atomizer, whole (replaces repowder.glb + steelHousing). Nominal envelope = the lab-models
// spec GLB, 1.058 x 1.59 x 0.835 m; the model is scaled to exactly w x h x d. Blue cabinet at the back (big HMI on an arm at
// its front-right corner, red-on-yellow rotary E-stop beside the stainless housing), the stainless lower housing in front,
// the furnace head on top of it at the back left, the felt ring and the ultrasonic transducer at its left end, all on a
// blue steel base frame with levelling feet.
export function repowder({ w = 1.058, h = 1.59, d = 0.835 } = {}) {
  const g = G();
  // base frame: two blue rails front-to-back, cross rails, four levelling feet
  for (const x of [-0.3, 0.41]) {
    box(g, 0.06, 0.055, 0.8, 'amzBlue', x, 0.055, 0);
    for (const z of [-0.37, 0.37]) { cyl(g, 0.007, 0.035, 'steelSatin', x, 0.015, z, 8); cyl(g, 0.032, 0.016, 'rubber', x, 0, z, 16); }
  }
  for (const z of [-0.37, 0.37]) box(g, 0.77, 0.045, 0.05, 'amzBlue', 0.055, 0.06, z);
  // the blue cabinet
  const cz0 = -0.3925, cz1 = 0.0875, cx0 = -0.377, cx1 = 0.483;
  box(g, cx1 - cx0, 1.48, cz1 - cz0, 'amzBlue', (cx0 + cx1) / 2, 0.11, (cz0 + cz1) / 2, 0.014);
  box(g, 0.004, 1.32, 0.003, 'greyDark', 0.3, 0.19, cz1 + 0.0005);                                   // door seams
  box(g, 0.004, 1.3, 0.003, 'greyDark', cx0 - 0.0005, 0.2, -0.15).rotation.y = Math.PI / 2;
  box(g, 0.003, 1.3, 0.004, 'greyDark', cx0 - 0.0005, 0.2, -0.15);
  box(g, 0.003, 0.004, 0.42, 'greyDark', cx0 - 0.0005, 1.5, -0.15);
  box(g, 0.012, 0.12, 0.035, 'black', cx0 - 0.006, 0.95, 0.02, 0.004);                              // side latch
  box(g, 0.002, 0.07, 0.06, 'orange', cx0 - 0.001, 1.2, -0.28);                                     // warning label
  for (let i = 0; i < 6; i++) box(g, 0.003, 0.012, 0.2, 'greyDark', cx0 - 0.001, 0.3 + i * 0.03, -0.18);   // louvres
  box(g, 0.003, 0.012, 0.2, 'greyDark', cx1 + 0.001, 0.3, -0.18);
  for (let i = 0; i < 6; i++) box(g, 0.003, 0.012, 0.2, 'greyDark', cx1 + 0.001, 0.3 + i * 0.03, -0.18);
  // gas inlet block on the left side, near the back (t0301_B)
  box(g, 0.04, 0.09, 0.07, 'steelSatin', cx0 - 0.02, 0.42, -0.3, 0.005);
  cylX(g, 0.011, 0.05, 'brass', cx0 - 0.055, 0.465, -0.3, 10);
  box(g, 0.012, 0.03, 0.04, 'pcb', cx0 - 0.046, 0.43, -0.3);
  // rotary E-stop (red handle on a yellow plate) and its label, on the cabinet front right of the housing
  box(g, 0.09, 0.09, 0.012, 'yellow', 0.4, 0.74, cz1 + 0.006, 0.006);
  cylZ(g, 0.026, 0.02, 'red', 0.4, 0.785, cz1 + 0.022, 20);
  const hd = box(g, 0.075, 0.02, 0.022, 'red', 0, -0.01, 0, 0.006); hd.position.set(0.4, 0.785, cz1 + 0.04); hd.rotation.z = Math.PI / 4;
  box(g, 0.075, 0.1, 0.002, 'white', 0.4, 0.58, cz1 + 0.001);
  cylZ(g, 0.018, 0.002, 'blueHose', 0.4, 0.64, cz1 + 0.003, 16);
  box(g, 0.06, 0.03, 0.002, 'white', 0.4, 0.5, cz1 + 0.001);
  // the HMI: a big dark touchscreen in a silver bezel, on an arm off the cabinet's front-right corner, turned to the front right
  box(g, 0.05, 0.05, 0.09, 'greyDark', 0.43, 1.2, cz1 + 0.045, 0.006);
  const hmi = G();
  hmi.position.set(0.355, 1.27, 0.215); hmi.rotation.set(-0.08, 0.6, 0, 'YXZ');
  box(hmi, 0.42, 0.32, 0.036, 'alu', 0, -0.16, 0, 0.012);
  decal(hmi, 0.39, 0.285, mt('#ffffff', { rough: 0.12, metal: 0.1, map: uiTex('hmi'), emissive: '#ffffff', ei: 0.35, emap: uiTex('hmi') }), 0, 0.006, 0.0185);
  box(hmi, 0.12, 0.1, 0.05, 'greyDark', 0, -0.05, -0.04);
  g.add(hmi);
  // stainless lower housing, the furnace head on it (back left), the blue furnace mount behind
  const hx0 = -0.25, hx1 = 0.3, hz0 = cz1, hz1 = 0.415, hy0 = 0.11, hy1 = 0.985;
  box(g, hx1 - hx0, 0.012, hz1 - hz0, 'amzBlue', (hx0 + hx1) / 2 - 0.02, 0.1, (hz0 + hz1) / 2);
  rpHousing(g, hx0, hx1, hz0, hz1, hy0, hy1);
  const fx = -0.13, fz = 0.245;
  box(g, 0.26, 0.4, 0.07, 'amzBlue', fx, hy1, cz1 + 0.035, 0.01);
  rpFurnace(g, fx, fz, hy1, 0.15, 0.27);
  rpFelt(g, -0.31, 1.03, 0.33);
  // ultrasonic transducer out of the housing's left end: stainless body, two clamp rings, foil-wrapped joint, hoses
  const t0 = [hx0, 0.69, 0.25], t1 = [-0.44, 0.64, 0.31];
  rod(g, t0, t1, 0.045, 'steel', 24);
  rod(g, t1, [-0.475, 0.632, 0.32], 0.03, 'steelSatin', 16);
  for (const f of [0.25, 0.7]) torus(g, 0.049, 0.006, 'steelSatin', t0[0] + (t1[0] - t0[0]) * f, t0[1] + (t1[1] - t0[1]) * f, t0[2] + (t1[2] - t0[2]) * f, 6, 24, [t1[0] - t0[0], t1[1] - t0[1], t1[2] - t0[2]]);
  const foil = sh(new THREE.Mesh(new THREE.IcosahedronGeometry(0.05, 1), mt('#d7dadd', { rough: 0.35, metal: 0.85, flat: true })));
  foil.position.set(hx0 - 0.03, 0.75, 0.3); foil.scale.set(0.8, 1.1, 0.7); g.add(foil);
  hose(g, [[-0.47, 0.63, 0.32], [-0.5, 0.5, 0.34], [-0.46, 0.25, 0.36], [-0.38, 0.08, 0.37], [-0.3, 0.012, 0.33]], 0.006, 'blueHose', 20, 6);
  hose(g, [[hx0 - 0.005, 0.5, 0.36], [-0.32, 0.4, 0.39], [-0.36, 0.2, 0.39], [-0.34, 0.02, 0.33]], 0.0055, 'blueHose', 16, 6);
  hose(g, [[-0.215, 0.935, 0.4], [-0.245, 0.7, 0.41], [-0.28, 0.4, 0.405], [-0.3, 0.12, 0.39], [-0.26, 0.01, 0.34]], 0.0045, 'black', 22, 5);
  return fitTo(g, w, h, d);
}

// The stainless housing and furnace head alone (the old split of the atomizer: the GLB's blue cabinet stands behind it).
// Same opts as before; the felt ring sits on the housing's front-left corner as in t0317_B.
export function steelHousing({ w = 0.62, d = 0.42, h = 0.95, hopperD = 0.3, hopperH = 0.42 } = {}) {
  const g = G();
  for (const x of [-w / 2 + 0.04, w / 2 - 0.04]) { box(g, 0.05, 0.07, d, 'amzBlue', x, 0.05, 0); for (const z of [-d / 2 + 0.04, d / 2 - 0.04]) cyl(g, 0.028, 0.05, 'rubber', x, 0, z, 14); }
  box(g, w, 0.012, d, 'amzBlue', 0, 0.108, 0);
  rpHousing(g, -w / 2, w / 2, -d / 2, d / 2, 0.12, 0.12 + h);
  const R = hopperD / 2;
  rpFurnace(g, -w * 0.15, -d * 0.05, 0.12 + h, R, Math.max(0.1, hopperH - 0.05 - R * 0.85));
  rpFelt(g, -w / 2 + 0.02, 0.12 + h + 0.045, d / 2 - 0.08, 0.95);
  return g;
}

// AMAZEMET heat exchanger: charcoal cabinet on four casters, logo and a pressure gauge on the front, the water manifold
// (red insulated lines, blue valve bodies, brass unions) out of its right side, hoses turning down to the floor
// (t0339_B, t0341_B, t0345_B). The frames read nearer '#3a3f46' than the inventory's '#2a2d31'.
export function heatSink({ w = 0.6, d = 0.6, h = 0.72, color = '#202327' } = {}) {
  const g = G();
  const body = mt(color, { rough: 0.55, metal: 0.15 }), dark = mt(new THREE.Color(color).multiplyScalar(0.72).getStyle(), { rough: 0.6 });
  const yc = 0.055;
  box(g, w, h - yc - 0.02, d, body, 0, yc, 0, 0.01);
  box(g, w + 0.006, 0.022, d + 0.006, dark, 0, h - 0.022, 0, 0.004);                                // lid
  box(g, w - 0.02, 0.004, 0.003, dark, 0, h - 0.06, d / 2 + 0.0005);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {                                              // swivel casters
    const x = sx * (w / 2 - 0.05), z = sz * (d / 2 - 0.05);
    box(g, 0.045, 0.012, 0.045, 'steelSatin', x, yc - 0.012, z);
    box(g, 0.03, 0.02, 0.012, 'steelSatin', x, yc - 0.032, z);
    cylX(g, 0.022, 0.018, 'rubber', x, 0.022, z + 0.01, 14);
  }
  const logo = canvasTex('amz-logo', 512, 160, (x, W, H) => {
    x.clearRect(0, 0, W, H);
    x.fillStyle = '#121418';
    for (let i = 0; i < 9; i++) { const t = Math.abs(i - 4); const hh = 70 - t * 13; x.fillRect(W / 2 - 54 + i * 12, 44 - hh / 2, 6, hh); }
    x.font = '600 46px Lato, "Liberation Sans", Arial, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle';
    if ('letterSpacing' in x) x.letterSpacing = '8px';
    x.fillText('AMAZEMET', W / 2, 122);
  });
  decal(g, w * 0.48, w * 0.15, mt('#ffffff', { rough: 0.4, map: logo, alphaTest: 0.5 }), 0, h * 0.42, d / 2 + 0.0012);
  // pressure gauge, upper right of the front
  cylZ(g, 0.034, 0.02, 'steelSatin', w / 2 - 0.07, h * 0.62, d / 2 + 0.01, 24);
  cylZ(g, 0.029, 0.004, 'white', w / 2 - 0.07, h * 0.62, d / 2 + 0.021, 24);
  box(g, 0.003, 0.024, 0.002, 'black', 0, -0.012, 0).position.set(w / 2 - 0.07, h * 0.62 + 0.006, d / 2 + 0.024);
  // water manifold out of the right side, near the front: red supply/return lines with blue valve bodies
  const xs = w / 2;
  [[0.3, 'redHose'], [0.22, 'redHose'], [0.38, 'blueHose']].forEach(([y, m], i) => {
    const z = d / 2 - 0.1 - i * 0.05;
    cylX(g, 0.016, 0.03, 'brass', xs + 0.015, y, z, 12);
    cylX(g, i === 2 ? 0.022 : 0.021, 0.07, m, xs + 0.065, y, z, 14);
    box(g, 0.035, 0.035, 0.03, i === 2 ? 'blueHose' : 'steelSatin', xs + 0.11, y - 0.017, z, 0.004);
    hose(g, [[xs + 0.125, y, z], [xs + 0.15, y - 0.03, z - 0.02], [xs + 0.16, 0.1, z - 0.12], [xs + 0.15, 0.02, z - 0.25]], 0.011, i === 2 ? 'steelSatin' : 'black', 14, 6);
  });
  return g;
}

// AirGradient ONE: white case standing on its edge, OLED window at the lower right, LED bar along the bottom (t0339_B)
export function airgradient() {
  const g = G();
  box(g, 0.13, 0.12, 0.045, 'white', 0, 0.01, 0, 0.01);
  for (const sx of [-1, 1]) box(g, 0.02, 0.012, 0.05, 'white', sx * 0.045, 0, 0, 0.003);
  box(g, 0.058, 0.03, 0.002, 'blackGloss', 0.028, 0.03, 0.0228);
  decal(g, 0.052, 0.026, mt('#ffffff', { rough: 0.2, map: uiTex('oled'), emissive: '#ffffff', ei: 0.6, emap: uiTex('oled') }), 0.028, 0.045, 0.0241);
  for (let i = 0; i < 9; i++) box(g, 0.006, 0.003, 0.002, i < 6 ? 'ledGreen' : 'ledAmber', -0.05 + i * 0.008, 0.02, 0.0228);
  box(g, 0.022, 0.006, 0.002, 'black', -0.04, 0.1, 0.0228);
  hose(g, [[0.03, 0.06, -0.022], [0.04, 0.04, -0.05], [0.05, 0.004, -0.08]], 0.0025, 'white', 8, 5);
  return g;
}

// ---------------------------------------------------------------- gas
// A gas cylinder as in t0309_B: steel body, a painted shoulder with a white label, valve on top, then (top = 'regulator')
// a brass regulator with two gauges, or (top = 'cap') a tulip valve cap. top = 'auto' picks the cap for blue/teal cap
// colours and a regulator otherwise, which reads the inventory's three rows correctly. New optional opts: shoulder
// (colour of the shoulder; default = body), top. The frames show all three bodies blue with brown/maroon shoulders.
function cylinderInto(g, x, z, { d = 0.23, h = 1.45, body = '#1f2b5c', cap = '#7a5a2a', chain = true, shoulder = null, top = 'auto' } = {}) {
  const r = d / 2, bm = mt(body, { rough: 0.42, metal: 0.25 }), sm = mt(shoulder || body, { rough: 0.42, metal: 0.25 });
  const yS = h - r * 1.7;   // where the shoulder colour starts
  lathe(g, [[0, 0], [r * 0.86, 0], [r * 0.98, 0.012], [r, 0.04], [r, yS]], bm, 32, x, 0, z);
  lathe(g, [[r, yS], [r, h - r * 0.95], [r * 0.86, h - r * 0.45], [r * 0.55, h - r * 0.12], [0.026, h], [0, h]], sm, 32, x, 0, z);
  const lb = new THREE.Mesh(new THREE.CylinderGeometry(r + 0.0015, r + 0.0015, 0.075, 16, 1, true, -0.55, 1.1), mt('#ffffff', { rough: 0.5, map: labelTex('gas-label', [['ARGON 5.0', 0.3, 800], ['UN 1006  ◆ 2.2', 0.2, 600]], { w: 256, h: 96, border: '#2f7d4a' }) }));
  lb.position.set(x, yS + 0.06, z); lb.receiveShadow = true; g.add(lb);
  cyl(g, 0.019, 0.07, 'brass', x, h, z, 12);                                     // valve body
  cylX(g, 0.012, 0.05, 'brass', x + 0.03, h + 0.035, z, 8);                      // outlet
  const c = new THREE.Color(cap), hsl = {}; c.getHSL(hsl);
  const kind = top === 'auto' ? (hsl.h > 0.4 && hsl.h < 0.72 && hsl.s > 0.25 ? 'cap' : 'regulator') : top;
  if (kind === 'cap') {
    lathe(g, [[0, 0], [0.05, 0], [0.056, 0.02], [0.05, 0.09], [0.034, 0.12], [0, 0.125]], mt(cap, { rough: 0.45, metal: 0.2 }), 20, x, h - 0.01, z);
  } else {
    cyl(g, 0.026, 0.03, cap, x, h + 0.07, z, 14);                                  // handwheel / top
    const rg = G(); rg.position.set(x + 0.075, h + 0.035, z);
    cyl(rg, 0.028, 0.07, 'brass', 0, -0.035, 0, 14).rotation.z = Math.PI / 2;
    cylZ(rg, 0.012, 0.05, 'brass', 0, 0, 0.03, 10);
    for (const [gx, gy] of [[-0.012, 0.045], [0.03, 0.04]]) {
      cyl(rg, 0.006, 0.03, 'brass', gx, 0.01, 0, 8);
      cylZ(rg, 0.026, 0.016, 'chrome', gx, gy, 0.008, 20);
      cylZ(rg, 0.022, 0.002, 'white', gx, gy, 0.017, 20);
    }
    cylX(rg, 0.016, 0.03, cap, 0.05, 0, 0, 12);                                   // adjusting knob in the cap colour
    g.add(rg);
  }
  if (chain) for (const y of [0.62 * h, 0.74 * h]) torus(g, r + 0.008, 0.0045, 'steelSatin', x, y, z, 4, 30, [0, 1, 0]);
}
export function cylinder(opts = {}) { const g = G(); cylinderInto(g, 0, 0, opts); return g; }

// Regulator on a cylinder valve: brass body, two gauges facing front, the adjusting knob and the outlet.
export function regulator({ color = '#c9a54a' } = {}) {
  const g = G();
  const b = mt(color, { rough: 0.32, metal: 0.75 });
  cyl(g, 0.028, 0.06, b, 0, 0, 0, 16);
  for (const sx of [-1, 1]) {
    cylX(g, 0.008, 0.03, b, sx * 0.03, 0.045, 0, 8);
    cylZ(g, 0.027, 0.016, 'chrome', sx * 0.055, 0.045, 0.01, 20);
    cylZ(g, 0.023, 0.002, 'white', sx * 0.055, 0.045, 0.019, 20);
  }
  cylZ(g, 0.018, 0.035, 'black', 0, 0.03, 0.045, 14);
  cylX(g, 0.008, 0.04, b, 0, 0.012, 0, 8).position.set(0, 0.012, -0.03);
  return g;
}

// Cylinder(s) chained to a wall rack (same layout opts as models.js); bodies use the cylinder builder above.
export function gasCylinder({ r = 0.115, h = 1.45, m = 'cylinder', rack = true, rackW = 0.42, rackDx = 0, n = 1, spacing = 0.3 } = {}) {
  const g = G();
  for (let i = 0; i < n; i++) cylinderInto(g, i * spacing, 0, { d: 2 * r, h: h - 0.12, body: colorOf(m, '#1f2b5c'), cap: '#c9a54a', chain: rack, top: i === 0 ? 'regulator' : 'cap' });
  if (rack) {
    for (const y of [1.05, 0.55]) box(g, rackW, 0.05, 0.04, 'black', rackDx, y, -r - 0.03);
    for (const sx of [-1, 1]) box(g, 0.05, 0.75, 0.035, 'black', rackDx + sx * (rackW / 2 - 0.03), 0.4, -r - 0.05);
  }
  return g;
}

// Nilfisk CFM 118EXP ATEX vacuum: stainless drum with clamp latches on a wheeled steel trolley, motor head on top,
// push handle at the back and the black suction hose looping out of the front inlet (t0301_B, t0309_B).
export function vacuum() {
  const g = G();
  // trolley: tube frame, two big rear wheels and two front casters
  for (const sx of [-1, 1]) {
    rod(g, [sx * 0.2, 0.09, -0.3], [sx * 0.2, 0.09, 0.3], 0.014, 'steelDark', 8);
    cylX(g, 0.08, 0.04, 'rubber', sx * 0.25, 0.08, -0.26, 20);
    cylX(g, 0.04, 0.045, 'steelSatin', sx * 0.25, 0.08, -0.26, 12);
    cylX(g, 0.035, 0.025, 'rubber', sx * 0.17, 0.035, 0.27, 14);
    box(g, 0.03, 0.04, 0.03, 'steelDark', sx * 0.17, 0.06, 0.27);
  }
  rod(g, [-0.25, 0.08, -0.26], [0.25, 0.08, -0.26], 0.012, 'steelDark', 8);
  box(g, 0.44, 0.02, 0.52, 'steelDark', 0, 0.1, 0.02);
  // drum (rolled rim, clamp latches) and motor head
  lathe(g, [[0, 0], [0.2, 0], [0.215, 0.02], [0.215, 0.56], [0.225, 0.575], [0.225, 0.6], [0, 0.6]], 'steel', 36, 0, 0.12, 0.03);
  for (const a of [0.9, 2.5, 4.2]) box(g, 0.035, 0.07, 0.02, 'steelSatin', Math.sin(a) * 0.228, 0.64, 0.03 + Math.cos(a) * 0.228, 0.004).rotation.y = a;
  lathe(g, [[0, 0], [0.228, 0], [0.228, 0.06], [0.2, 0.13], [0.12, 0.2], [0.06, 0.22], [0, 0.22]], 'greyDark', 32, 0, 0.72, 0.03);
  cyl(g, 0.07, 0.02, 'steelSatin', 0, 0.93, 0.03, 20);
  box(g, 0.08, 0.03, 0.05, 'yellow', 0.1, 0.84, 0.17, 0.006).rotation.x = -0.6;                      // ATEX switch box
  // push handle
  for (const sx of [-1, 1]) rod(g, [sx * 0.18, 0.12, -0.28], [sx * 0.18, 1.02, -0.32], 0.013, 'steelDark', 8);
  rod(g, [-0.18, 1.02, -0.32], [0.18, 1.02, -0.32], 0.016, 'black', 10);
  // inlet and hose
  cylZ(g, 0.04, 0.08, 'steelSatin', 0, 0.5, 0.27, 16);
  hose(g, [[0, 0.5, 0.3], [0.02, 0.62, 0.4], [0.12, 0.9, 0.36], [0.26, 1.02, 0.18], [0.3, 0.9, -0.05], [0.26, 0.55, -0.2], [0.22, 0.2, -0.12], [0.1, 0.03, 0.1]], 0.025, 'black', 44, 8);
  return g;
}

// Class D extinguisher: yellow shell, black valve and lever, long applicator wand clipped to its side, white label
export function extinguisher({ r = 0.085, h = 0.62, m = 'yellow' } = {}) {
  const g = G();
  const body = mt(colorOf(m, '#f2c230'), { rough: 0.4, metal: 0.15 });
  lathe(g, [[0, 0], [r * 0.9, 0], [r, 0.015], [r, h - 0.13], [r * 0.85, h - 0.07], [r * 0.4, h - 0.05], [r * 0.25, h - 0.045], [0, h - 0.045]], body, 28);
  const lt = labelTex('ext-label', [['CLASS', 0.2, 800], ['D', 0.36, 900], ['METAL FIRES', 0.14, 700]], { w: 256, h: 256 });
  const lab = new THREE.Mesh(new THREE.CylinderGeometry(r + 0.0012, r + 0.0012, h * 0.32, 16, 1, true, -0.7, 1.4), mt('#ffffff', { rough: 0.5, map: lt }));
  lab.position.set(0, h * 0.42, 0); lab.receiveShadow = true; g.add(lab);
  cyl(g, 0.022, 0.035, 'black', 0, h - 0.05, 0, 12);
  box(g, 0.035, 0.03, 0.09, 'black', 0, h - 0.025, 0.01, 0.006);
  const lv = box(g, 0.02, 0.008, 0.11, 'black', 0, 0, 0, 0.003); lv.position.set(0, h + 0.012, 0.03); lv.rotation.x = 0.25;
  cylX(g, 0.006, 0.02, 'chrome', 0, h - 0.012, 0.0, 8).position.set(0.022, h - 0.012, 0);
  // hose down the side to the applicator wand, clipped to the shell
  hose(g, [[0.02, h - 0.03, -0.02], [r + 0.02, h - 0.08, -0.03], [r + 0.03, h * 0.6, -0.02], [r + 0.02, h * 0.2, 0.0]], 0.009, 'black', 14, 6);
  rod(g, [r + 0.015, h * 0.2, 0.0], [r + 0.012, h * 0.78, 0.035], 0.008, 'chrome', 8);
  cyl(g, 0.02, 0.05, 'black', r + 0.012, h * 0.75, 0.035, 12, 0.012);
  for (const y of [0.35, 0.65]) box(g, 0.02, 0.015, 0.02, 'black', r + 0.006, h * y, 0.02);
  return g;
}

// Quest Dual 155 ducted dehumidifier: rounded grey-white cabinet with round duct collars on both ends, a control panel,
// optional supply duct on top and threaded-rod hangers on strut (same opts as models.js)
export function dehumidifier({ w = 0.55, d = 0.45, h = 0.75, duct = 0.0, ductH = 0.0, rods = 0 } = {}) {
  const g = G();
  if (rods > 0) {
    for (const sx of [-1, 1]) {
      box(g, 0.042, 0.042, d + 0.12, 'steelSatin', sx * (w / 2 + 0.03), -0.042, 0);
      for (const sz of [-1, 1]) { cyl(g, 0.005, rods + 0.042, 'steelSatin', sx * (w / 2 + 0.03), -0.042, sz * (d / 2 + 0.04), 6); cyl(g, 0.01, 0.012, 'steelSatin', sx * (w / 2 + 0.03), -0.05, sz * (d / 2 + 0.04), 6); }
    }
  }
  box(g, w, h - 0.02, d, mt('#e4e6e8', { rough: 0.5 }), 0, 0.02, 0, 0.025);
  box(g, w * 0.98, 0.02, d * 0.98, 'greyDark', 0, 0, 0, 0.01);
  const dr = Math.min(h, d) * 0.32;
  for (const sx of [-1, 1]) { cylX(g, dr, 0.06, 'steelSatin', sx * (w / 2 + 0.028), h * 0.5, 0, 24); cylX(g, dr * 0.86, 0.062, 'black', sx * (w / 2 + 0.03), h * 0.5, 0, 24); }
  for (let i = 0; i < 7; i++) box(g, w * 0.6, 0.006, 0.003, 'grey', -w * 0.08, 0.08 + i * (h * 0.5) / 7, d / 2 + 0.001);
  box(g, w * 0.22, h * 0.18, 0.004, 'greyDark', w * 0.3, h * 0.6, d / 2 + 0.001, 0.004);
  box(g, w * 0.12, h * 0.05, 0.002, 'ledGreen', w * 0.3, h * 0.7, d / 2 + 0.004);
  const lb = textTex('quest', [['QUEST', 0.7, 800, 4]], { w: 256, h: 64, color: '#2a4f8a' });
  decal(g, w * 0.28, w * 0.07, mt('#ffffff', { rough: 0.5, map: lb, alphaTest: 0.5 }), -w * 0.25, h * 0.82, d / 2 + 0.0012);
  if (duct > 0) cyl(g, duct / 2, ductH, 'steelSatin', 0, h, 0, 20);
  return g;
}

// ---------------------------------------------------------------- liquid handling: the OT-2 under its blackout box
// Opentrons OT-2 as it stands on the L-desk (t0001_A-t0021_B, t0535_B, t0537_A): its silver frame posts and top rim show
// at the corners, everything else is black corrugated board: the front panel hangs from the top and kinks outward below
// a horizontal crease, with a gap at the bottom where the OT-2's light base shows; full side panels; the top; and on
// the back, a flap hinged at the back-right post and swung out past the right side. A Wi-Fi router stands on the top at
// the back with its antennas up (they show above the box in every frame of it). The blue LED is the OT-2's own button.
// New kind. opts: w, h, d = the OT-2's envelope (ot2.glb: 0.624 x 0.662 x 0.567); flap = how far the back flap is swung
// open, in degrees (0 = closed over the back, 158 = as filmed: out past the right side, reaching ~0.25 m beyond +x/2 and
// 0.1 m forward of the back), flapW = its width; router = router and antennas on top (reach 0.15 m above h).
export function ot2Blackout({ w = 0.624, h = 0.662, d = 0.567, flap = 158, flapW = 0.27, router = true } = {}) {
  const g = G();
  const fl = fluteTex();
  const board = mt('#ffffff', { rough: 0.82, map: fl }), board2 = mt('#ffffff', { rough: 0.8, map: fl, side: THREE.DoubleSide }), boardIn = mt('#26292d', { rough: 0.85 });
  const t = 0.005, p = 0.026, x1 = w / 2, z1 = d / 2;
  // the OT-2 itself where it shows: light base, silver corner posts and top rim, its own blue-lit button
  box(g, w - 0.03, 0.1, d - 0.03, 'greyLight', 0, 0, 0);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(g, p, h - 0.006, p, 'alu', sx * (x1 - p / 2 - 0.003), 0, sz * (z1 - p / 2 - 0.003));
  for (const sz of [-1, 1]) box(g, w - 0.006, 0.02, p, 'alu', 0, h - 0.026, sz * (z1 - p / 2 - 0.003));
  for (const sx of [-1, 1]) box(g, p, 0.02, d - 0.006, 'alu', sx * (x1 - p / 2 - 0.003), h - 0.026, 0);
  cylZ(g, 0.007, 0.004, 'ledBlue', -x1 + 0.016, h - 0.085, z1 - 0.001, 12);
  // top panel
  box(g, w - 0.002, t, d - 0.002, board, 0, h - t, 0);
  box(g, w - 0.002, 0.012, 0.003, board, 0, h - 0.017, z1 - 0.0005);                               // the top board's folded lip
  // front: the upper sheet hangs from the top and bellies out toward the crease; below the crease the sheet kinks
  // outward and bows, its bottom edge wavy and short of the desk
  const yc = h * 0.6, fw = w - 0.034, uh = h - 0.03 - yc;
  bowPanel(g, fw, uh, board2, 0, yc + uh / 2, z1 + 0.003, (u, v) => 0.006 * Math.sin(Math.PI * u) * (1 - v) + 0.004 * (1 - v));
  const low = G(); low.position.set(0, yc, z1 + 0.007); low.rotation.x = -0.06;
  const lh = yc - 0.032;
  bowPanel(low, fw, lh, board2, 0, -lh / 2, 0, (u, v) => 0.018 * Math.sin(Math.PI * u) * Math.sin(Math.PI * (0.25 + 0.75 * v)) + (v < 0.12 ? 0.01 * (0.12 - v) / 0.12 * (1 + Math.sin(u * 17)) : 0), 16, 8);
  g.add(low);
  cylX(g, 0.004, fw, boardIn, 0, yc, z1 + 0.007, 8);
  box(g, 0.1, 0.012, 0.004, 'white', 0.06, 0.012, z1 - 0.01);                                     // the light patch under the front
  // side panels between the posts, bowed out a little
  for (const sx of [-1, 1]) {
    const sp = box(g, t, h - 0.05, d - 0.05, board, sx * (x1 - t / 2), 0.025, 0);
    sp.scale.x = 1;
    box(g, 0.002, h - 0.12, 0.05, boardIn, sx * (x1 + 0.0005), 0.07, -z1 * 0.2);                    // tape strip
  }
  // back: fixed left part, OT-2 back panel where the flap has come off, the flap itself
  const bw = w - 0.05 - flapW;
  box(g, bw, h - 0.05, t, board, -x1 + 0.025 + bw / 2, 0.025, -z1 + t / 2);
  box(g, flapW, h - 0.12, 0.004, 'greyLight', x1 - 0.025 - flapW / 2, 0.1, -z1 + 0.012);
  // flap = how far it is swung open, in degrees (0 = closed over the back; 158 = folded out past the right side, as filmed)
  const fg = G(); fg.position.set(x1 - 0.004, 0.035, -z1 + 0.006); fg.rotation.y = ((flap - 180) * Math.PI) / 180;
  const fh = h * 0.84;
  const s = new THREE.Shape(); s.moveTo(0, 0); s.lineTo(flapW, 0); s.lineTo(flapW, fh - 0.07); s.lineTo(0, fh); s.closePath();
  const fm = sh(new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false }), board));
  fm.position.z = -t / 2; fg.add(fm);
  g.add(fg);
  if (router) {   // Wi-Fi router on the top, at the back, antennas up
    box(g, 0.19, 0.032, 0.12, 'black', w * 0.17, h - 0.009, -z1 + 0.09, 0.008);
    [-0.07, -0.045, 0.045, 0.07].forEach((ax, i) => {
      const a = box(g, 0.013, 0.13, 0.008, 'black', 0, 0, 0, 0.004);
      a.position.set(w * 0.17 + ax, h + 0.023 + 0.065, -z1 + 0.035); a.rotation.z = (i - 1.5) * 0.04; a.rotation.x = -0.05;
    });
    cyl(g, 0.0025, 0.002, 'ledGreen', w * 0.17 - 0.06, h + 0.023, -z1 + 0.15, 6);
  }
  return g;
}

// ---------------------------------------------------------------- printers
// Bambu Lab H2D as in t0415_B, t0419_B, t0423_B: light-grey front frame with a big rounded window in its upper part
// (tinted glass door; the dark chamber, the bed and the dual toolhead behind it), black glossy side panels and top, a
// black band across the top front with the screen and labels, "Bambu Lab" over the window. New kind; envelope as
// h2d.glb (0.492 x 0.626 x 0.515). The AMS 2 Pro on top stays its own item (amsTop).
export function h2dPrinter({ w = 0.492, h = 0.626, d = 0.515 } = {}) {
  const g = G();
  const fz = d / 2, ft = 0.018;
  box(g, w - 0.004, h - 0.012, d - ft, 'blackGloss', 0, 0.012, -ft / 2, 0.012);                   // shell: sides, top, back
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(g, 0.018, 0.012, 'rubber', sx * (w / 2 - 0.05), 0, sz * (d / 2 - 0.05), 12);
  // the front frame with its window (rounded rectangle) cut out
  const wx = w / 2 - 0.052, wy0 = h * 0.235, wy1 = h - 0.11, rr = 0.045, topBand = 0.06;
  const fr = new THREE.Shape();
  fr.moveTo(-w / 2, 0.012); fr.lineTo(w / 2, 0.012); fr.lineTo(w / 2, h - topBand); fr.lineTo(-w / 2, h - topBand); fr.closePath();
  const hole = new THREE.Path();
  hole.moveTo(-wx + rr, wy0); hole.lineTo(wx - rr, wy0); hole.quadraticCurveTo(wx, wy0, wx, wy0 + rr); hole.lineTo(wx, wy1 - rr); hole.quadraticCurveTo(wx, wy1, wx - rr, wy1);
  hole.lineTo(-wx + rr, wy1); hole.quadraticCurveTo(-wx, wy1, -wx, wy1 - rr); hole.lineTo(-wx, wy0 + rr); hole.quadraticCurveTo(-wx, wy0, -wx + rr, wy0);
  fr.holes.push(hole);
  const front = sh(new THREE.Mesh(new THREE.ExtrudeGeometry(fr, { depth: ft, bevelEnabled: true, bevelThickness: 0.003, bevelSize: 0.003, bevelOffset: -0.003, bevelSegments: 2, curveSegments: 6 }), mt('#c3c8cd', { rough: 0.38, metal: 0.35 })));
  front.position.z = fz - ft; g.add(front);
  box(g, w, topBand, ft, 'blackGloss', 0, h - topBand, fz - ft / 2, 0.006);                        // black top band
  for (const sx of [-1, 1]) box(g, 0.004, h - topBand - 0.012, 0.022, mt('#c3c8cd', { rough: 0.38, metal: 0.35 }), sx * (w / 2 - 0.001), 0.012, fz - ft - 0.011);
  decal(g, 0.07, 0.04, mt('#ffffff', { rough: 0.2, map: uiTex('printer'), emissive: '#ffffff', ei: 0.5, emap: uiTex('printer') }), -w / 2 + 0.06, h - topBand / 2, fz + 0.0005);
  box(g, 0.06, 0.012, 0.002, 'white', -w / 2 + 0.15, h - 0.024, fz);
  box(g, 0.045, 0.012, 0.002, 'white', -w / 2 + 0.15, h - 0.042, fz);
  decal(g, 0.06, 0.016, mt('#ffffff', { rough: 0.4, map: textTex('h2d-logo', [['H2D', 0.8, 800, 2]], { w: 128, h: 32, color: '#e8ebee' }), alphaTest: 0.5 }), w / 2 - 0.06, h - topBand / 2, fz + 0.0006);
  decal(g, 0.07, 0.014, mt('#ffffff', { rough: 0.4, map: textTex('bambu-logo', [['Bambu Lab', 0.8, 700, 1]], { w: 256, h: 48, color: '#f2f4f6' }), alphaTest: 0.5 }), wx - 0.06, wy1 - 0.018, fz - ft + 0.0045);
  // behind the glass: dark chamber, the bed with its plate, the gantry and dual toolhead
  const inZ = fz - ft - 0.004;
  box(g, 2 * wx + 0.02, wy1 - wy0 + 0.02, 0.004, 'black', 0, wy0 - 0.01, -d / 2 + 0.03);
  box(g, 0.33, 0.012, 0.3, 'steelDark', -0.02, h * 0.36, -0.02);
  box(g, 0.32, 0.003, 0.29, mt('#2b2d30', { rough: 0.6 }), -0.02, h * 0.36 + 0.012, -0.02);
  box(g, 2 * wx, 0.025, 0.03, 'steelDark', 0, h - 0.17, -0.02);
  box(g, 0.085, 0.07, 0.06, 'greyLight', 0.03, h - 0.215, 0.0, 0.008);
  box(g, 0.04, 0.03, 0.012, 'black', 0.03, h - 0.2, 0.031);
  // tinted glass door, a little proud of the frame's inner edge
  const gl = new THREE.Shape();
  gl.moveTo(-wx + rr, wy0); gl.lineTo(wx - rr, wy0); gl.quadraticCurveTo(wx, wy0, wx, wy0 + rr); gl.lineTo(wx, wy1 - rr); gl.quadraticCurveTo(wx, wy1, wx - rr, wy1);
  gl.lineTo(-wx + rr, wy1); gl.quadraticCurveTo(-wx, wy1, -wx, wy1 - rr); gl.lineTo(-wx, wy0 + rr); gl.quadraticCurveTo(-wx, wy0, -wx + rr, wy0);
  const door = new THREE.Mesh(new THREE.ShapeGeometry(gl, 6), P('glassTint'));
  door.position.z = inZ + 0.012; door.renderOrder = 3; g.add(door);
  box(g, 0.012, 0.09, 0.012, 'black', wx - 0.02, (wy0 + wy1) / 2 - 0.045, fz + 0.002, 0.004);    // door handle
  return g;
}

// Bambu AMS lite: grey base disc and central column, four spools (flanges, filament, grey hubs) on their holders, two
// high at the back and two low in front, PTFE tubes from each to the hub on top.
export function amsLite({ colors = ['white', 'bluePlate', 'white', 'pink'] } = {}) {
  const g = G();
  cyl(g, 0.11, 0.014, 'greyDark', 0, 0, 0, 28);
  cyl(g, 0.018, 0.33, 'grey', 0, 0.014, -0.0, 14);
  box(g, 0.3, 0.025, 0.035, 'greyDark', 0, 0.3, 0.0, 0.008);
  box(g, 0.24, 0.02, 0.03, 'greyDark', 0, 0.15, 0.05, 0.006);
  cyl(g, 0.03, 0.03, 'black', 0, 0.344, 0, 16);
  const pos = [[-0.1, 0.36, 0.0], [0.1, 0.36, 0.0], [-0.1, 0.2, 0.06], [0.1, 0.2, 0.06]];
  pos.forEach(([x, y, z], i) => {
    const sp = G(); sp.position.set(x, y, z + 0.035);
    const fm = mt(colorOf(colors[i] || 'white', '#f4f4f2'), { rough: 0.55 });
    cylZ(sp, 0.1, 0.006, mt('#d9dde1', { rough: 0.35, opacity: 1 }), 0, 0, 0.031, 32);
    cylZ(sp, 0.1, 0.006, mt('#d9dde1', { rough: 0.35 }), 0, 0, -0.031, 32);
    cylZ(sp, 0.088, 0.058, fm, 0, 0, 0, 28);
    cylZ(sp, 0.028, 0.072, 'grey', 0, 0, 0, 14);
    cylZ(sp, 0.012, 0.074, 'black', 0, 0, 0, 10);
    g.add(sp);
    box(g, 0.02, 0.02, 0.06, 'grey', x, y - 0.01, z);
    hose(g, [[x, y + 0.1, z + 0.035], [x * 0.6, y + 0.13, z + 0.02], [x * 0.2, 0.37, 0.0], [0, 0.375, 0]], 0.003, 'white', 10, 5);
  });
  return g;
}

// AMS 2 Pro on the H2D: black base with rounded corners, a smoked translucent lid curving over four spools that stand side
// by side (axes across the width), status LEDs and the "AMS 2 Pro" mark on the front (t0423_B, t0427_B).
export function amsTop({ w = 0.38, d = 0.27, h = 0.2, color = '#1f2226' } = {}) {
  const g = G();
  const base = mt(color, { rough: 0.45, metal: 0.1 });
  const hb = h * 0.42;
  box(g, w, hb, d, base, 0, 0, 0, 0.018);
  const sr = Math.min(h * 0.44, d * 0.4), sw = Math.min(0.068, (w - 0.06) / 4.4);
  const fill = ['#c9e04a', '#f2f2ef', '#2f6fe0', '#1f2226'];
  for (let i = 0; i < 4; i++) {
    const x = -1.5 * (sw + 0.012) + i * (sw + 0.012);
    cylX(g, sr, 0.004, mt('#cfd4d8', { rough: 0.4 }), x - sw / 2, hb * 0.55 + sr * 0.6, 0, 28);
    cylX(g, sr, 0.004, mt('#cfd4d8', { rough: 0.4 }), x + sw / 2, hb * 0.55 + sr * 0.6, 0, 28);
    cylX(g, sr * 0.88, sw - 0.006, mt(fill[i], { rough: 0.55 }), x, hb * 0.55 + sr * 0.6, 0, 24);
  }
  const lid = sh(new THREE.Mesh(new RoundedBoxGeometry(w - 0.006, h - hb + 0.02, d - 0.006, 3, Math.min(0.06, (h - hb) * 0.6)), P('smoke')));
  lid.position.set(0, hb + (h - hb) / 2 - 0.01, 0); lid.renderOrder = 3; g.add(lid);
  for (let i = 0; i < 4; i++) box(g, 0.022, 0.006, 0.002, 'ledWhite', -0.075 + i * 0.05, hb * 0.55, d / 2 + 0.0005);
  decal(g, 0.09, 0.016, mt('#ffffff', { rough: 0.4, map: textTex('ams2', [['AMS 2 Pro', 0.8, 700, 1]], { w: 256, h: 48, color: '#e9ecef' }), alphaTest: 0.5 }), -w / 2 + 0.07, hb * 0.25, d / 2 + 0.0008);
  return g;
}

// ---------------------------------------------------------------- the PiPER cell
// The cell as built (robot-arms#38): a cube of 3/4 in white PVC with three-way corner fittings and canvas drop cloth
// on the back, sides and top (draped, with soft folds, opaque as in t0415_B and t0423_B), the front flap rolled up and
// tied under the top rail, black spring clamps holding the cloth. Same opts as models.js.
function clothPanel(g, w, h, x, y, z, ry, rx, sag, folds, seed) {
  const geo = new THREE.PlaneGeometry(w, h, Math.max(4, folds * 4), 6);
  const pos = geo.attributes.position, r = rng(seed);
  const ph = r() * 6;
  for (let i = 0; i < pos.count; i++) {
    const u = pos.getX(i) / w + 0.5, v = pos.getY(i) / h + 0.5;
    const edge = Math.sin(Math.PI * u) * (0.35 + 0.65 * Math.sin(Math.PI * Math.min(1, v * 1.2)));
    pos.setZ(i, -sag * edge + 0.012 * Math.sin(u * folds * Math.PI * 2 + ph) * (1 - v * 0.6));
  }
  geo.computeVertexNormals();
  const m = sh(new THREE.Mesh(geo, P('canvas')));
  m.position.set(x, y, z); m.rotation.set(rx, ry, 0, 'YXZ');
  g.add(m);
  return m;
}
export function pvcCell({ s = 1.278, h = 1.278, open = 'front', left = true } = {}) {
  const g = G();
  const r = 0.0135, a = s / 2 - r;
  const corners = [[-a, -a], [a, -a], [a, a], [-a, a]];
  for (const [x, z] of corners) {
    rod(g, [x, 0.02, z], [x, h - 0.02, z], r, 'pvc', 12);
    for (const y of [r, h - r]) box(g, 0.042, 0.042, 0.042, 'pvc', x, y - 0.021, z, 0.01);           // 3-way corner fittings
  }
  for (const y of [r, h - r]) {
    rod(g, [-a + 0.02, y, -a], [a - 0.02, y, -a], r, 'pvc', 12); rod(g, [-a + 0.02, y, a], [a - 0.02, y, a], r, 'pvc', 12);
    rod(g, [-a, y, -a + 0.02], [-a, y, a - 0.02], r, 'pvc', 12); rod(g, [a, y, -a + 0.02], [a, y, a - 0.02], r, 'pvc', 12);
  }
  const ch = h - 0.03;
  clothPanel(g, 2 * a + 0.02, ch, 0, ch / 2 + 0.02, -a - 0.016, 0, 0, -0.02, 3, 1);
  if (left) clothPanel(g, 2 * a + 0.02, ch, -a - 0.016, ch / 2 + 0.02, 0, Math.PI / 2, 0, -0.02, 3, 2);   // left = false: the block wall
  clothPanel(g, 2 * a + 0.02, ch, a + 0.016, ch / 2 + 0.02, 0, -Math.PI / 2, 0, -0.02, 3, 3);
  clothPanel(g, 2 * a + 0.04, 2 * a + 0.04, 0, h + 0.016, 0, 0, -Math.PI / 2, 0.04, 2, 4);      // sags between the rails
  // cloth wrapping over the top rails (a soft lip on every closed side)
  for (const [x, z, ry] of [[0, -a, 0], [a, 0, Math.PI / 2], ...(left ? [[-a, 0, Math.PI / 2]] : [])]) {
    const lip = cylX(g, 0.022, 2 * a + 0.03, 'canvas', 0, h - 0.004, 0, 10); lip.position.set(x, h - 0.004, z); lip.rotation.set(0, ry, Math.PI / 2);
  }
  // the front flap rolled up and tied under the top rail
  const roll = cylX(g, 0.045, 2 * a, 'canvas', 0, h - 0.07, a + 0.025, 14);
  roll.scale.set(1, 1, 0.8);
  for (const x of [-a * 0.6, a * 0.6]) torus(g, 0.05, 0.004, 'black', x, h - 0.06, a + 0.02, 4, 16, [1, 0, 0]);
  for (const [x, y, z] of [[-a * 0.5, h - 0.01, -a - 0.02], [a + 0.02, h - 0.01, a * 0.4], [a + 0.02, h * 0.5, -a + 0.01]]) box(g, 0.03, 0.05, 0.02, 'black', x, y - 0.03, z, 0.006);
  return g;
}

// Pine table with X-braced legs (robot-arms PR 9 photo; t0429_A, t0457_A, t0415_B): 2x4 legs and aprons, and a 1x3
// X-brace on every face (the frames show one on each face they see). Same opts as models.js; the plywood top is its own
// item.
export function pineTable({ w = 1.22, d = 1.22, h = 0.76 } = {}) {
  const g = G();
  const pv = mt('#ffffff', { rough: 0.75, map: pineTex(false) }), ph = mt('#ffffff', { rough: 0.75, map: pineTex(true) });
  const lx = w / 2 - 0.0445 - 0.04, lz = d / 2 - 0.019 - 0.04;    // legs inset so the braces stay inside w x d
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(g, 0.089, h, 0.038, pv, sx * lx, 0, sz * lz);
  for (const sz of [-1, 1]) box(g, w - 0.08, 0.089, 0.038, ph, 0, h - 0.089, sz * (lz - 0.038));      // aprons
  for (const sx of [-1, 1]) box(g, 0.038, 0.089, d - 0.12, ph, sx * (lx - 0.06), h - 0.089, 0);
  const span = h - 0.21, yc = 0.11 + span / 2;
  const brace = (len, ang, x, z, ry, k) => {
    const b = sh(new THREE.Mesh(new THREE.BoxGeometry(len, 0.064, 0.019), ph));
    const q = G(); q.position.set(x, yc, z); q.rotation.y = ry;
    b.rotation.z = k * ang; q.add(b); g.add(q);
  };
  // front and back faces (along x), outside the legs; the two boards of an X sit one board-thickness apart
  for (const sz of [-1, 1]) {
    const run = 2 * lx - 0.09, len = Math.hypot(run, span), ang = Math.atan2(span, run);
    brace(len, ang, 0, sz * (lz + 0.029), 0, 1); brace(len, ang, 0, sz * (lz + 0.048), 0, -1);
  }
  // the two sides (along z), inside the front/back braces
  for (const sx of [-1, 1]) {
    const run = 2 * lz - 0.06, len = Math.hypot(run, span), ang = Math.atan2(span, run);
    brace(len, ang, sx * (lx + 0.054), 0, Math.PI / 2, 1); brace(len, ang, sx * (lx + 0.073), 0, Math.PI / 2, -1);
  }
  return g;
}

// The black slotted mock-up of the CubXL deck: a rounded plate with rows of slots, on four standoffs.
export function mockDeck({ w = 0.42, d = 0.33, h = 0.06, m = 'black' } = {}) {
  const g = G();
  const pm = mt(colorOf(m, '#1f2226'), { rough: 0.5 });
  box(g, w, 0.012, d, pm, 0, h - 0.012, 0, 0.004);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(g, 0.012, h - 0.012, 'steelSatin', sx * (w / 2 - 0.035), 0, sz * (d / 2 - 0.035), 10);
  for (let i = 0; i < 6; i++) for (let j = 0; j < 4; j++) box(g, 0.04, 0.0015, 0.01, 'greyDark', -w / 2 + 0.06 + i * ((w - 0.12) / 5), h, -d / 2 + 0.06 + j * ((d - 0.12) / 3));
  return g;
}

// ---------------------------------------------------------------- the desk corner and small instruments
// A generic industrial unit (the atomizer's transformer): painted cabinet on a black plinth, louvred grilles low on the
// front and sides, a nameplate, lifting eyes on top, optional screen. Same opts as models.js.
export function genericUnit({ w = 0.5, d = 0.6, h = 0.6, m = 'greyDark', vents = true, screen = false } = {}) {
  const g = G();
  const bm = mt(colorOf(m, '#3f444b'), { rough: 0.5, metal: 0.25 });
  box(g, w - 0.03, 0.04, d - 0.03, 'black', 0, 0, 0);
  box(g, w, h - 0.04, d, bm, 0, 0.04, 0, 0.01);
  box(g, w - 0.04, 0.004, 0.003, 'black', 0, h - 0.06, d / 2 + 0.0005);
  if (vents) {
    const nv = Math.max(4, Math.round(h * 9));
    for (let i = 0; i < nv; i++) {
      box(g, w * 0.55, 0.01, 0.006, 'black', 0, 0.09 + i * 0.024, d / 2 + 0.001);
      for (const sx of [-1, 1]) box(g, 0.006, 0.01, d * 0.5, 'black', sx * (w / 2 + 0.001), 0.09 + i * 0.024, 0);
    }
  }
  box(g, 0.1, 0.06, 0.002, 'steelSatin', -w * 0.25, h * 0.72, d / 2 + 0.001);
  box(g, 0.07, 0.07, 0.002, 'yellow', w * 0.28, h * 0.72, d / 2 + 0.001);
  for (const sx of [-1, 1]) torus(g, 0.025, 0.006, 'steelSatin', sx * w * 0.3, h + 0.025, 0, 6, 16, [1, 0, 0]);
  if (screen) decal(g, w * 0.3, h * 0.15, mt('#ffffff', { map: uiTex('hmi'), emissive: '#ffffff', ei: 0.5, emap: uiTex('hmi') }), w * 0.15, 0.03 + h * 0.8, d / 2 + 0.003);
  return g;
}

// NuVant EZstat Pro: beige case with a darker front bezel, the cell-cable connector, two status LEDs and its name;
// feet, and the USB and power leads out of the back (#133 photos).
export function potentiostat() {
  const g = G();
  const beige = mt('#d3c7a8', { rough: 0.45, metal: 0.1 });
  box(g, 0.25, 0.09, 0.29, beige, 0, 0.008, -0.005, 0.01);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(g, 0.01, 0.008, 'rubber', sx * 0.1, 0, sz * 0.12, 10);
  box(g, 0.25, 0.09, 0.012, mt('#b9ad8e', { rough: 0.5 }), 0, 0.008, 0.14, 0.004);
  cylZ(g, 0.013, 0.012, 'black', 0.06, 0.05, 0.152, 16);
  cylZ(g, 0.008, 0.004, 'steelSatin', 0.06, 0.05, 0.159, 12);
  cylZ(g, 0.004, 0.003, 'ledGreen', -0.09, 0.07, 0.147, 8);
  cylZ(g, 0.004, 0.003, 'ledAmber', -0.075, 0.07, 0.147, 8);
  decal(g, 0.1, 0.022, mt('#ffffff', { rough: 0.5, map: textTex('ezstat', [['EZstat Pro', 0.75, 700]], { w: 256, h: 56, color: '#3a3226' }), alphaTest: 0.5 }), -0.04, 0.035, 0.1465);
  hose(g, [[0.06, 0.05, 0.16], [0.072, 0.03, 0.178], [0.09, 0.005, 0.186]], 0.004, 'black', 8, 5);
  hose(g, [[-0.05, 0.04, -0.15], [-0.058, 0.02, -0.162], [-0.07, 0.004, -0.172]], 0.003, 'black', 6, 5);
  return g;
}

// Pi camera in its little case on a ball mount, lens and ribbon cable; the view cone as before (models.js 'cone'
// material, so main.js still leaves it out of bounding boxes).
export function camera({ cone = 0.9, fov = 70, tilt = -35, m = 'black' } = {}) {
  const g = G();
  const cm = mt(colorOf(m, '#1f2226'), { rough: 0.5 });
  const sp = sh(new THREE.Mesh(new THREE.SphereGeometry(0.014, 12, 8), P('greyDark'))); g.add(sp);
  const head = G();
  box(head, 0.064, 0.05, 0.03, cm, 0, -0.025, 0.0, 0.006);
  cylZ(head, 0.012, 0.014, 'black', 0, 0, 0.022, 16);
  cylZ(head, 0.008, 0.002, 'lens', 0, 0, 0.0295, 16);
  box(head, 0.016, 0.03, 0.002, mt('#d9d3c2', { rough: 0.6 }), 0, -0.06, -0.016);
  if (cone > 0) {
    const r = Math.tan((fov * Math.PI) / 360) * cone;
    const c = new THREE.Mesh(new THREE.ConeGeometry(r, cone, 24, 1, true), mdMat('cone'));
    c.position.set(0, 0, 0.05 + cone / 2); c.rotation.x = -Math.PI / 2; c.renderOrder = 5;
    head.add(c);
  }
  head.position.z = 0.012;
  head.rotation.x = (-tilt * Math.PI) / 180;
  g.add(head);
  return g;
}

// Raspberry Pi 5 in the official case: red base, white lid with the fan grille and logo, ports at the ends, power LED.
export function pi({ m = 'red' } = {}) {
  const g = G();
  box(g, 0.095, 0.022, 0.065, mt(colorOf(m, '#c0262d'), { rough: 0.4 }), 0, 0, 0, 0.007);
  box(g, 0.094, 0.009, 0.064, 'white', 0, 0.022, 0, 0.004);
  torus(g, 0.013, 0.0015, 'grey', -0.012, 0.0315, 0.0, 4, 20);
  cyl(g, 0.0045, 0.0012, mt(colorOf(m, '#c0262d'), { rough: 0.4 }), 0.03, 0.031, -0.018, 10);
  for (const z of [-0.018, 0.0, 0.019]) box(g, 0.004, 0.014, z === 0.019 ? 0.016 : 0.014, z === 0.019 ? 'steelSatin' : 'steelSatin', 0.0495, 0.004, z);
  for (const x of [-0.03, -0.012, 0.01]) box(g, 0.009, 0.004, 0.003, 'steelSatin', x, 0.008, 0.033);
  box(g, 0.003, 0.002, 0.002, 'ledGreen', -0.04, 0.012, 0.0335);
  return g;
}

// Analytical balance: white body with the LCD and keys on its sloped front, glass draft shield in a white frame with
// sliding side doors and a top door, the pan inside, levelling feet. Same opts as assets.js.
export function analyticalBalance({ w = 0.22, d = 0.36, h = 0.33 } = {}) {
  const g = G();
  const wh = 'white';
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(g, 0.009, 0.01, 'black', sx * (w / 2 - 0.025), 0, sz * (d / 2 - 0.03), 10);
  box(g, w, 0.08, d, wh, 0, 0.01, 0, 0.01);
  // the key-and-display panel along the front, leaning back
  const fp = G(); fp.position.set(0, 0.016, d / 2 + 0.012); fp.rotation.x = -0.5;
  box(fp, w * 0.96, 0.06, 0.03, 'offwhite', 0, 0, -0.015, 0.006);
  decal(fp, w * 0.4, 0.026, mt('#ffffff', { rough: 0.3, map: uiTex('lcd') }), -w * 0.12, 0.032, 0.0006);
  for (let i = 0; i < 4; i++) box(fp, 0.014, 0.012, 0.004, i === 0 ? 'greyDark' : 'grey', w * 0.14 + i * 0.019, 0.026, 0.0, 0.002);
  g.add(fp);
  // draft shield
  const sd = d * 0.7, sz0 = -d / 2 + sd / 2 + 0.005, sy = 0.09, shH = h - sy - 0.012;
  for (const sx of [-1, 1]) for (const k of [-1, 1]) box(g, 0.012, shH, 0.012, wh, sx * (w / 2 - 0.008), sy, sz0 + k * (sd / 2 - 0.006));
  box(g, w * 0.98, 0.012, sd, wh, 0, h - 0.012, sz0, 0.004);
  const gm = P('glass');
  for (const sx of [-1, 1]) { const p = box(g, 0.003, shH - 0.004, sd - 0.016, gm, sx * (w / 2 - 0.006), sy, sz0); p.renderOrder = 3; }
  box(g, w - 0.02, shH - 0.004, 0.003, gm, 0, sy, sz0 + sd / 2 - 0.004).renderOrder = 3;
  box(g, w - 0.02, 0.003, sd - 0.02, gm, 0, h - 0.016, sz0).renderOrder = 3;
  box(g, 0.016, 0.03, 0.012, 'greyLight', w / 2 - 0.006, h - 0.07, sz0 + sd * 0.3, 0.003);           // door grips
  box(g, 0.016, 0.03, 0.012, 'greyLight', -w / 2 + 0.006, h - 0.07, sz0 + sd * 0.3, 0.003);
  cyl(g, 0.006, 0.02, 'steelSatin', 0, sy, sz0, 8);
  cyl(g, 0.045, 0.004, 'chrome', 0, sy + 0.02, sz0, 28);
  return g;
}

// Digital bench scale: low body with a stainless pan, the display console on the front with its red read-out and keys.
export function benchScale({ w = 0.3, d = 0.35, h = 0.1, pan = true, color = '#f2f2ef' } = {}) {
  const g = G();
  const bm = mt(color, { rough: 0.45 });
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(g, 0.012, 0.008, 'rubber', sx * (w / 2 - 0.03), 0, sz * (d / 2 - 0.03), 10);
  const hb = Math.max(0.03, h - 0.034);
  box(g, w, hb, d, bm, 0, 0.008, 0, 0.012);
  // display console standing proud of the front, leaning back
  const con = G(); con.position.set(0, 0.013, d / 2 + 0.018); con.rotation.x = -0.35;
  box(con, w * 0.72, hb * 0.9, 0.036, bm, 0, 0, -0.018, 0.008);
  box(con, w * 0.36, h * 0.24, 0.002, 'blackGloss', -w * 0.12, h * 0.17, 0.0005);
  decal(con, w * 0.33, h * 0.2, mt('#ffffff', { rough: 0.25, map: uiTex('led'), emissive: '#ffffff', ei: 0.8, emap: uiTex('led') }), -w * 0.12, h * 0.29, 0.0017);
  for (let i = 0; i < 3; i++) cylZ(con, 0.007, 0.004, i === 0 ? 'red' : 'greyDark', w * 0.1 + i * 0.022, h * 0.29, 0.002, 12);
  g.add(con);
  if (pan) { box(g, w * 0.88, 0.008, d * 0.62, 'steel', 0, h - 0.008, -d * 0.12, 0.003); box(g, w * 0.3, 0.018, d * 0.3, 'black', 0, hb + 0.008, -d * 0.12); }
  return g;
}

export const BUILDERS = {
  repowder, steelHousing, heatSink, airgradient, cylinder, regulator, gasCylinder, vacuum, extinguisher, dehumidifier,
  ot2Blackout, h2dPrinter, amsLite, amsTop, pvcCell, pineTable, mockDeck, genericUnit, potentiostat, camera, pi,
  analyticalBalance, benchScale,
};

// one of each, for asset_preview.html?m=assets_equipment.js&samples=1
export const SAMPLES = [
  { kind: 'repowder', label: 'rePowder (new kind)' },
  { kind: 'ot2Blackout', label: 'OT-2 blackout box (new kind)' },
  { kind: 'h2dPrinter', label: 'Bambu H2D (new kind)' },
  { kind: 'steelHousing', label: 'steelHousing' },
  { kind: 'heatSink', opts: { w: 0.6, d: 0.62, h: 0.74, color: '#3a3f46' }, label: 'heat exchanger' },
  { kind: 'cylinder', opts: { d: 0.23, h: 1.45, body: '#22306a', shoulder: '#7a3b2a', cap: '#c9a54a' }, label: 'argon + regulator' },
  { kind: 'cylinder', opts: { d: 0.23, h: 1.42, body: '#22306a', shoulder: '#5a2a2a', cap: '#2a8a8a' }, label: 'cylinder, teal cap' },
  { kind: 'vacuum', label: 'Nilfisk vacuum' },
  { kind: 'extinguisher', label: 'Class D extinguisher' },
  { kind: 'amsTop', opts: { w: 0.38, d: 0.27, h: 0.2 }, label: 'AMS 2 Pro' },
  { kind: 'amsLite', label: 'AMS lite' },
  { kind: 'potentiostat', label: 'EZstat Pro' },
  { kind: 'analyticalBalance', label: 'analytical balance' },
  { kind: 'benchScale', opts: { w: 0.22, d: 0.32, h: 0.11 }, label: 'bench scale' },
  { kind: 'airgradient', label: 'AirGradient ONE' },
  { kind: 'pi', label: 'Pi 5 in case' },
  { kind: 'camera', opts: { cone: 0 }, label: 'Pi camera' },
  { kind: 'genericUnit', opts: { w: 0.85, d: 0.55, h: 0.8 }, label: 'transformer' },
  { kind: 'dehumidifier', opts: { w: 0.81, d: 0.43, h: 0.47, rods: 0.3 }, label: 'Quest Dual 155' },
  { kind: 'regulator', label: 'regulator' },
  { kind: 'gasCylinder', label: 'gasCylinder + rack' },
  { kind: 'mockDeck', label: 'mock deck' },
  { kind: 'pineTable', label: 'pine X-leg table' },
  { kind: 'pvcCell', opts: { s: 1.278, left: false }, label: 'PVC cell' },
];
