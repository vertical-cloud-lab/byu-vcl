// Parametric models for the small, freestanding things in CB154 that ../populate/inventory.py lists:
// bottles, jugs, boxes, bags, tools, chairs, bins, cables and so on. Each builder takes the measured size and
// colour of ONE object, so every object in the inventory is its own asset even when two share a builder.
// Same conventions as models.js: metres, origin at the centre of the footprint on whatever it stands on,
// front facing +Z.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const CACHE = new Map();
export function col(c, { rough = 0.6, metal = 0, opacity = 1, emissive = null } = {}) {
  const key = `${c}|${rough}|${metal}|${opacity}|${emissive}`;
  if (!CACHE.has(key)) {
    const m = new THREE.MeshStandardMaterial({ color: new THREE.Color(c), roughness: rough, metalness: metal });
    if (opacity < 1) { m.transparent = true; m.opacity = opacity; m.depthWrite = false; }
    if (emissive) { m.emissive = new THREE.Color(emissive); m.emissiveIntensity = 0.5; }
    CACHE.set(key, m);
  }
  return CACHE.get(key);
}
const M = (m) => (typeof m === 'string' ? col(m) : m);
function sh(mesh) { mesh.castShadow = true; mesh.receiveShadow = true; return mesh; }
export function bx(g, w, h, d, m, x = 0, y = 0, z = 0, r = 0) {
  const geo = r > 0 ? new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2, h / 2, d / 2)) : new THREE.BoxGeometry(w, h, d);
  const mesh = sh(new THREE.Mesh(geo, M(m)));
  mesh.position.set(x, y + h / 2, z);
  g.add(mesh);
  return mesh;
}
export function cy(g, r, h, m, x = 0, y = 0, z = 0, seg = 20, rTop = null) {
  const mesh = sh(new THREE.Mesh(new THREE.CylinderGeometry(rTop ?? r, r, h, seg), M(m)));
  mesh.position.set(x, y + h / 2, z);
  g.add(mesh);
  return mesh;
}
export function rod(g, a, b, r, m, seg = 8) {
  const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b);
  const mesh = sh(new THREE.Mesh(new THREE.CylinderGeometry(r, r, va.distanceTo(vb), seg), M(m)));
  mesh.position.copy(va).add(vb).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), vb.clone().sub(va).normalize());
  g.add(mesh);
  return mesh;
}
function lathe(g, profile, m, seg = 24) {   // profile: [[r, y], ...] bottom to top
  const mesh = sh(new THREE.Mesh(new THREE.LatheGeometry(profile.map(([r, y]) => new THREE.Vector2(r, y)), seg), M(m)));
  g.add(mesh);
  return mesh;
}
const G = () => new THREE.Group();

// ---------------------------------------------------------------- containers
// bottle: kind 'round' (HDPE/media bottle), 'square' (chemical bottle), 'wash' (wash bottle with a bent spout),
// 'amber' (glass), 'jar' (wide mouth)
export function bottle({ d = 0.07, h = 0.18, body = '#f2f2ee', cap = '#ffffff', capH = 0, label = null, kind = 'round', opacity = 1 } = {}) {
  const g = G(), r = d / 2;
  const neckR = kind === 'jar' ? r * 0.85 : r * 0.38, ch = capH || (kind === 'jar' ? h * 0.12 : h * 0.1);
  const bodyH = h - ch - (kind === 'jar' ? 0.004 : h * 0.12);
  const bm = col(body, { rough: kind === 'amber' ? 0.15 : 0.45, opacity });
  if (kind === 'square') {
    bx(g, d, bodyH, d * 0.9, bm, 0, 0, 0, 0.006);
    cy(g, neckR, h - ch - bodyH, bm, 0, bodyH, 0, 16);
  } else {
    lathe(g, [[0, 0], [r * 0.96, 0], [r, 0.006], [r, bodyH - r * 0.35], [neckR * 1.1, bodyH + (kind === 'jar' ? 0 : r * 0.2)], [neckR, h - ch], [0, h - ch]], bm);
  }
  cy(g, neckR * (kind === 'jar' ? 1.05 : 1.15), ch, cap, 0, h - ch, 0, 16);
  if (kind === 'wash') { rod(g, [0, h, 0], [0, h + 0.04, 0.0], 0.004, cap); rod(g, [0, h + 0.04, 0], [0, h + 0.05, 0.03], 0.003, cap); }
  if (label) bx(g, d * 0.75, bodyH * 0.45, 0.002, label, 0, bodyH * 0.25, (kind === 'square' ? d * 0.45 : r) + 0.001);
  return g;
}
export function jug({ w = 0.15, d = 0.15, h = 0.27, body = '#eef1f3', cap = '#ffffff', label = null } = {}) {
  const g = G();
  const bm = col(body, { rough: 0.35, opacity: 0.92 });
  bx(g, w, h * 0.78, d, bm, 0, 0, 0, 0.02);
  cy(g, w * 0.17, h * 0.12, bm, -w * 0.2, h * 0.78, 0, 16);
  cy(g, w * 0.19, h * 0.1, cap, -w * 0.2, h * 0.9, 0, 16);
  rod(g, [w * 0.05, h * 0.86, 0], [w * 0.42, h * 0.62, 0], 0.012, bm);   // handle
  if (label) bx(g, w * 0.7, h * 0.3, 0.002, label, 0, h * 0.25, d / 2 + 0.001);
  return g;
}
export function can({ d = 0.065, h = 0.2, body = '#d8d8d8', cap = '#3b3b3b' } = {}) {
  const g = G();
  cy(g, d / 2, h * 0.86, col(body, { rough: 0.3, metal: 0.5 }), 0, 0, 0, 20);
  cy(g, d * 0.44, h * 0.14, cap, 0, h * 0.86, 0, 16);
  return g;
}
export function tub({ d = 0.12, h = 0.1, body = '#ffffff', lid = '#2563eb' } = {}) {
  const g = G();
  cy(g, d / 2, h * 0.85, body, 0, 0, 0, 24, d * 0.52);
  cy(g, d * 0.53, h * 0.15, lid, 0, h * 0.85, 0, 24);
  return g;
}
export function bucket({ d = 0.3, h = 0.36, body = '#1f2226', lid = null } = {}) {
  const g = G();
  cy(g, d / 2 * 0.88, h, body, 0, 0, 0, 24, d / 2);
  if (lid) cy(g, d / 2 * 1.02, 0.03, lid, 0, h, 0, 24);
  return g;
}

// ---------------------------------------------------------------- boxes, bags, sheets
// box: open flaps if open = true; tape stripe if taped; label colour for a sticker
export function box({ w = 0.4, d = 0.3, h = 0.3, color = '#b68a58', open = false, label = null, print = null } = {}) {
  const g = G();
  const m = col(color, { rough: 0.9 });
  if (!open) {
    bx(g, w, h, d, m);
    bx(g, w * 0.98, 0.002, 0.05, col('#c9a678', { rough: 0.5 }), 0, h, 0);
  } else {
    const t = 0.006;
    bx(g, w, 0.006, d, m);
    bx(g, w, h, t, m, 0, 0, d / 2 - t / 2); bx(g, w, h, t, m, 0, 0, -d / 2 + t / 2);
    bx(g, t, h, d, m, w / 2 - t / 2, 0, 0); bx(g, t, h, d, m, -w / 2 + t / 2, 0, 0);
    const flap = (fw, fd, x, z, rx, rz) => {
      const f = sh(new THREE.Mesh(new THREE.BoxGeometry(fw, 0.004, fd), m));
      f.position.set(x, h, z); f.rotation.set(rx, 0, rz); g.add(f);
    };
    flap(w, d * 0.48, 0, d / 2 + d * 0.2, -1.0, 0); flap(w, d * 0.48, 0, -d / 2 - d * 0.2, 1.0, 0);
    flap(w * 0.48, d, w / 2 + w * 0.2, 0, 0, 1.1); flap(w * 0.48, d, -w / 2 - w * 0.2, 0, 0, -1.1);
  }
  if (label) bx(g, Math.min(0.12, w * 0.5), Math.min(0.08, h * 0.5), 0.002, label, w * 0.1, h * 0.35, d / 2 + 0.002);
  if (print) bx(g, w * 0.8, h * 0.7, 0.002, print, 0, h * 0.15, d / 2 + 0.002);
  return g;
}
// bag: a soft pillow (bubble mailer, zip bag, powder bag)
export function bag({ w = 0.25, d = 0.18, h = 0.06, color = '#dfe6ee', opacity = 0.85 } = {}) {
  const g = G();
  const geo = new THREE.SphereGeometry(0.5, 16, 10);
  geo.scale(w, h * 2, d);
  const mesh = sh(new THREE.Mesh(geo, col(color, { rough: 0.3, opacity })));
  mesh.position.y = h * 0.5;
  mesh.scale.y = 0.5;
  g.add(mesh);
  return g;
}
export function sheet({ w = 0.216, d = 0.279, color = '#fafafa', n = 1 } = {}) {
  const g = G();
  for (let i = 0; i < n; i++) bx(g, w, 0.0015, d, color, (i % 2) * 0.01, i * 0.0015, (i % 3) * 0.008);
  return g;
}
export function tote({ w = 0.6, d = 0.4, h = 0.33, color = '#2f6fbf', lid = true } = {}) {
  const g = G();
  bx(g, w * 0.94, h * 0.92, d * 0.94, col(color, { rough: 0.5 }), 0, 0, 0, 0.02);
  if (lid) bx(g, w, h * 0.08, d, col(color, { rough: 0.5 }), 0, h * 0.92, 0, 0.01);
  return g;
}
export function caseBox({ w = 0.4, d = 0.3, h = 0.12, color = '#1f2226', handle = true } = {}) {
  const g = G();
  bx(g, w, h, d, col(color, { rough: 0.5 }), 0, 0, 0, 0.012);
  bx(g, w, 0.006, d * 1.01, col('#0f1114'), 0, h * 0.62, 0);
  if (handle) bx(g, w * 0.3, 0.02, 0.025, col('#0f1114'), 0, h * 0.4, d / 2 + 0.012);
  return g;
}

// ---------------------------------------------------------------- furniture
export function officeChair({ seat = '#24272c', back = '#24272c', mesh = false, arms = true, h = 0.47, rot = 0 } = {}) {
  const g = G();
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2;
    rod(g, [0, 0.07, 0], [Math.cos(a) * 0.32, 0.05, Math.sin(a) * 0.32], 0.014, '#3a3d42');
    cy(g, 0.025, 0.05, '#111111', Math.cos(a) * 0.32, 0, Math.sin(a) * 0.32, 10);
  }
  cy(g, 0.028, h - 0.12, col('#9aa1a9', { metal: 0.6, rough: 0.3 }), 0, 0.07, 0, 12);
  bx(g, 0.48, 0.07, 0.47, seat, 0, h - 0.06, 0, 0.03);
  bx(g, 0.44, 0.5, 0.05, mesh ? col(back, { opacity: 0.85, rough: 0.8 }) : back, 0, h + 0.08, -0.24, 0.03);
  if (arms) for (const s of [-1, 1]) { bx(g, 0.04, 0.2, 0.04, '#2b2e33', s * 0.25, h, -0.02); bx(g, 0.06, 0.025, 0.26, '#2b2e33', s * 0.25, h + 0.2, -0.02); }
  g.rotation.y = rot;
  return g;
}
export function labStool({ seat = '#24272c', h = 0.68, ring = true, back = false } = {}) {
  const g = G();
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2;
    rod(g, [0, 0.08, 0], [Math.cos(a) * 0.3, 0.05, Math.sin(a) * 0.3], 0.014, '#2a2d31');
    cy(g, 0.025, 0.05, '#111111', Math.cos(a) * 0.3, 0, Math.sin(a) * 0.3, 10);
  }
  cy(g, 0.026, h - 0.1, col('#a7adb4', { metal: 0.6, rough: 0.3 }), 0, 0.08, 0, 12);
  if (ring) {
    const t = sh(new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.009, 8, 32), col('#c9ced4', { metal: 0.8, rough: 0.25 })));
    t.rotation.x = Math.PI / 2; t.position.y = 0.3; g.add(t);
  }
  cy(g, 0.19, 0.07, seat, 0, h - 0.07, 0, 24);
  if (back) bx(g, 0.34, 0.24, 0.05, seat, 0, h + 0.08, -0.17, 0.03);
  return g;
}
export function sideTable({ w = 0.55, d = 0.55, h = 0.45, top = '#f4f4f2', legs = null } = {}) {
  const g = G();
  bx(g, w, 0.05, d, top, 0, h - 0.05, 0);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) bx(g, 0.05, h - 0.05, 0.05, legs || top, sx * (w / 2 - 0.025), 0, sz * (d / 2 - 0.025));
  return g;
}
export function deskTable({ w = 1.2, d = 0.6, h = 0.74, top = '#efe9dc', legs = '#f4f4f2', frame = true } = {}) {
  const g = G();
  bx(g, w, 0.03, d, top, 0, h - 0.03, 0);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) bx(g, 0.045, h - 0.03, 0.045, legs, sx * (w / 2 - 0.04), 0, sz * (d / 2 - 0.04));
  if (frame) { bx(g, w - 0.08, 0.06, 0.02, legs, 0, h - 0.09, d / 2 - 0.04); bx(g, w - 0.08, 0.06, 0.02, legs, 0, h - 0.09, -d / 2 + 0.04); }
  return g;
}
// black epoxy-top bench on a wood open-shelf base (two shelves, three bays)
export function shelfBench({ w = 1.5, d = 0.76, h = 0.91, top = '#2b2f35', wood = '#a8692e', bays = 3 } = {}) {
  const g = G();
  bx(g, w, 0.03, d, col(top, { rough: 0.35 }), 0, h - 0.03, 0);
  const wm = col(wood, { rough: 0.6 });
  bx(g, w - 0.02, 0.02, d - 0.04, wm, 0, 0.08, 0); bx(g, w - 0.02, 0.02, d - 0.04, wm, 0, h * 0.48, 0);
  bx(g, w - 0.02, 0.02, d - 0.04, wm, 0, h - 0.05, 0);
  for (let i = 0; i <= bays; i++) bx(g, 0.02, h - 0.08, d - 0.04, wm, -w / 2 + 0.01 + (i * (w - 0.02)) / bays, 0.02, 0);
  bx(g, w - 0.02, h - 0.1, 0.015, wm, 0, 0.05, -d / 2 + 0.03);
  bx(g, w - 0.02, 0.05, 0.02, wm, 0, 0.0, d / 2 - 0.04);
  return g;
}
// wooden open shelving unit (under-bench storage or freestanding)
export function woodShelf({ w = 1.2, d = 0.4, h = 0.9, n = 3, wood = '#a8692e' } = {}) {
  const g = G();
  const wm = col(wood, { rough: 0.6 });
  for (let i = 0; i < n; i++) bx(g, w, 0.02, d, wm, 0, 0.05 + (i * (h - 0.07)) / (n - 1), 0);
  for (const s of [-1, 1]) bx(g, 0.02, h, d, wm, s * (w / 2 - 0.01), 0, 0);
  bx(g, w, h, 0.01, wm, 0, 0, -d / 2 + 0.005);
  return g;
}
export function drawerCabinet({ w = 0.45, d = 0.55, h = 0.65, n = 3, wood = '#a8692e' } = {}) {
  const g = G();
  bx(g, w, h, d, col(wood, { rough: 0.55 }));
  for (let i = 0; i < n; i++) {
    bx(g, w - 0.04, h / n - 0.02, 0.006, col('#b87a3c', { rough: 0.5 }), 0, 0.01 + (i * h) / n, d / 2 + 0.003);
    bx(g, 0.1, 0.012, 0.015, col('#c0c4c9', { metal: 0.7 }), 0, (i + 0.6) * h / n, d / 2 + 0.01);
  }
  return g;
}
export function fileCabinet({ w = 0.38, d = 0.45, h = 0.72, color = '#2a64b8', n = 2 } = {}) {
  const g = G();
  bx(g, w, h, d, col(color, { rough: 0.45, metal: 0.2 }), 0, 0, 0, 0.01);
  for (let i = 0; i < n; i++) {
    bx(g, w - 0.03, h / n - 0.03, 0.006, col(color, { rough: 0.4 }), 0, 0.015 + (i * h) / n, d / 2 + 0.003);
    bx(g, 0.12, 0.02, 0.02, col('#9aa1a9', { metal: 0.6 }), 0, (i + 0.7) * h / n, d / 2 + 0.012);
  }
  return g;
}
export function ladder({ h = 1.8, w = 0.5, open = false, color = '#c3c8cd' } = {}) {
  const g = G();
  const m = col(color, { metal: 0.6, rough: 0.35 });
  const lean = open ? 0.35 : 0.08;
  for (const s of [-1, 1]) {
    rod(g, [s * w / 2, 0, lean], [s * w / 2 * 0.85, h, 0.02], 0.016, m);
    rod(g, [s * w / 2, 0, -lean], [s * w / 2 * 0.85, h, -0.02], 0.016, m);
  }
  for (let i = 1; i < 6; i++) { const y = (i * h) / 6; const z = lean * (1 - y / h); bx(g, w * (1 - 0.15 * y / h), 0.025, 0.08, m, 0, y, z); }
  bx(g, w * 0.85, 0.04, 0.2, col('#f2c230'), 0, h, 0);
  return g;
}
export function coat({ color = '#f4f4f2', h = 1.0, w = 0.45 } = {}) {   // hangs from its hook at the top
  const g = G();
  const geo = new THREE.CylinderGeometry(w * 0.22, w * 0.5, h, 12, 1, true);
  const mesh = sh(new THREE.Mesh(geo, col(color, { rough: 0.95 })));
  mesh.material.side = THREE.DoubleSide;
  mesh.scale.z = 0.45; mesh.position.y = -h / 2; g.add(mesh);
  cy(g, w * 0.12, 0.05, color, 0, -0.04, 0, 10);
  return g;
}
export function backpack({ color = '#1f2226', w = 0.32, d = 0.2, h = 0.45 } = {}) {
  const g = G();
  bx(g, w, h, d, col(color, { rough: 0.9 }), 0, 0, 0, 0.06);
  bx(g, w * 0.8, h * 0.45, d * 0.35, col('#5b6168', { rough: 0.9 }), 0, h * 0.08, d / 2 + d * 0.12, 0.04);
  return g;
}
export function trashCan({ d = 0.5, h = 0.8, color = '#6b7076', bag = '#1b1d20', square = false } = {}) {
  const g = G();
  if (square) bx(g, d, h, d * 0.75, col(color, { rough: 0.6 }), 0, 0, 0, 0.02);
  else cy(g, d / 2 * 0.9, h, col(color, { rough: 0.6 }), 0, 0, 0, 24, d / 2);
  if (bag) {
    const t = sh(new THREE.Mesh(new THREE.TorusGeometry(d / 2 * 0.98, 0.02, 6, 24), col(bag, { rough: 0.4 })));
    t.rotation.x = Math.PI / 2; t.position.y = h; t.scale.y = square ? 0.75 : 1; g.add(t);
  }
  return g;
}
export function wallSign({ w = 0.2, h = 0.25, color = '#1f2226', accent = null } = {}) {
  const g = G();
  bx(g, w, h, 0.012, color);
  if (accent) bx(g, w * 0.9, h * 0.2, 0.014, accent, 0, h * 0.75, 0);
  return g;
}

// ---------------------------------------------------------------- equipment and tools
export function benchScale({ w = 0.3, d = 0.35, h = 0.1, pan = true, color = '#f2f2ef' } = {}) {
  const g = G();
  bx(g, w, h * 0.6, d, color, 0, 0, 0, 0.01);
  bx(g, w * 0.5, h * 0.45, 0.06, color, 0, 0, d / 2 - 0.03, 0.01);
  bx(g, w * 0.42, h * 0.25, 0.004, '#0e1a2b', 0, h * 0.12, d / 2 + 0.002);
  if (pan) bx(g, w * 0.85, 0.01, d * 0.6, col('#c5cad0', { metal: 0.7, rough: 0.25 }), 0, h * 0.6, -d * 0.1);
  return g;
}
export function analyticalBalance({ w = 0.22, d = 0.36, h = 0.33 } = {}) {
  const g = G();
  bx(g, w, 0.09, d, '#f4f4f2', 0, 0, 0, 0.01);
  bx(g, w * 0.95, 0.03, 0.08, '#e6e2da', 0, 0.06, d / 2 - 0.04);
  bx(g, w * 0.5, 0.02, 0.004, '#0e1a2b', 0, 0.065, d / 2 + 0.002);
  bx(g, w * 0.95, h - 0.09, d * 0.7, col('#cfe6f2', { opacity: 0.3, rough: 0.05 }), 0, 0.09, -d * 0.12);
  bx(g, w * 0.97, 0.012, d * 0.72, '#f4f4f2', 0, h - 0.012, -d * 0.12);
  return g;
}
export function regulatorBox({ w = 0.42, d = 0.2, h = 0.17 } = {}) {   // SPARC nitrogen regulator carton
  const g = G();
  bx(g, w, h, d, '#17191c');
  bx(g, w * 0.4, h * 0.55, 0.002, '#e9b44c', -w * 0.15, h * 0.2, d / 2 + 0.001);
  cy(g, h * 0.12, 0.003, '#f4f4f2', w * 0.22, h * 0.55, d / 2 + 0.002, 16).rotation.x = Math.PI / 2;
  cy(g, h * 0.12, 0.003, '#f4f4f2', w * 0.36, h * 0.55, d / 2 + 0.002, 16).rotation.x = Math.PI / 2;
  return g;
}
export function cableCoil({ d = 0.35, color = '#2563eb', t = 0.05 } = {}) {
  const g = G();
  for (let i = 0; i < 4; i++) {
    const tor = sh(new THREE.Mesh(new THREE.TorusGeometry(d / 2 - i * 0.012, t / 4, 6, 28), col(color, { rough: 0.5 })));
    tor.rotation.x = Math.PI / 2; tor.position.y = t / 4 + i * (t / 6); g.add(tor);
  }
  return g;
}
export function cableRamp({ l = 0.9, w = 0.25 } = {}) {
  const g = G();
  bx(g, l, 0.04, w, '#24262a', 0, 0, 0, 0.01);
  bx(g, l * 0.98, 0.005, w * 0.3, '#f2c230', 0, 0.04, 0);
  return g;
}
export function floorMatTile({ w = 0.9, d = 1.2, color = '#6b7076' } = {}) {
  const g = G();
  bx(g, w, 0.012, d, col(color, { rough: 0.95 }));
  return g;
}
export function funnel({ d = 0.25, h = 0.28, color = '#f2f2ef' } = {}) {
  const g = G();
  lathe(g, [[0.012, 0], [0.012, h * 0.4], [d / 2, h], [d / 2 - 0.004, h], [0.008, h * 0.4], [0.008, 0]], col(color, { rough: 0.4, opacity: 0.92 }));
  return g;
}
// small hand tools lying flat: kind screwdriver | pliers | scissors | tape | flashlight | wrench | knife | marker
export function tool({ kind = 'screwdriver', color = '#e8772e', l = 0.2 } = {}) {
  const g = G();
  const steel = col('#c5cad0', { metal: 0.7, rough: 0.3 });
  if (kind === 'tape') {
    const t = sh(new THREE.Mesh(new THREE.TorusGeometry(0.04, 0.018, 8, 20), col(color, { rough: 0.6 })));
    t.rotation.x = Math.PI / 2; t.position.y = 0.018; g.add(t);
    return g;
  }
  if (kind === 'flashlight') { const m = rod(g, [-l / 2, 0.02, 0], [l / 2, 0.02, 0], 0.02, col(color, { metal: 0.5, rough: 0.35 })); return g; }
  if (kind === 'marker') { rod(g, [-l / 2, 0.008, 0], [l / 2, 0.008, 0], 0.008, color); return g; }
  if (kind === 'pliers' || kind === 'scissors') {
    for (const s of [-1, 1]) {
      bx(g, l * 0.5, 0.012, 0.016, color, -l * 0.25, 0, s * 0.018);
      bx(g, l * 0.5, 0.008, 0.01, steel, l * 0.25, 0, s * 0.004);
    }
    return g;
  }
  bx(g, l * 0.45, 0.024, 0.026, color, -l * 0.27, 0, 0, 0.008);     // handle
  bx(g, l * 0.55, 0.008, 0.008, steel, l * 0.22, 0.008, 0);          // shaft / blade
  return g;
}
export function clamp({ l = 0.3, color = '#e8772e' } = {}) {   // F-clamp lying flat
  const g = G();
  bx(g, l, 0.012, 0.018, col('#9aa1a9', { metal: 0.6 }), 0, 0, 0);
  bx(g, 0.02, 0.025, 0.12, col('#1f2226'), -l / 2 + 0.01, 0, 0.06);
  bx(g, 0.03, 0.03, 0.12, color, l / 4, 0, 0.06);
  return g;
}
export function pipeBundle({ l = 1.2, n = 6, d = 0.027, color = '#f3f3ee' } = {}) {
  const g = G();
  for (let i = 0; i < n; i++) rod(g, [-l / 2, d / 2 + Math.floor(i / 3) * d, (i % 3) * d * 1.1], [l / 2, d / 2 + Math.floor(i / 3) * d, (i % 3) * d * 1.1], d / 2, color, 10);
  return g;
}
export function printedPart({ w = 0.08, d = 0.06, h = 0.05, color = '#2f6fe0', kind = 'block' } = {}) {
  const g = G();
  const m = col(color, { rough: 0.55 });
  if (kind === 'disc') { cy(g, w / 2, h, m, 0, 0, 0, 24); return g; }
  if (kind === 'stand') {   // little white table-like stand
    bx(g, w, h * 0.12, d, m, 0, h * 0.88, 0);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) bx(g, w * 0.1, h * 0.88, w * 0.1, m, sx * w * 0.4, 0, sz * d * 0.4);
    return g;
  }
  if (kind === 'gripper') {
    bx(g, w, h * 0.4, d, m, 0, 0, 0, 0.004);
    bx(g, w * 0.2, h * 0.6, d * 0.6, m, -w * 0.3, h * 0.4, 0); bx(g, w * 0.2, h * 0.6, d * 0.6, m, w * 0.3, h * 0.4, 0);
    return g;
  }
  if (kind === 'rack') {     // open black printed rack
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) bx(g, 0.01, h, 0.01, m, sx * (w / 2 - 0.005), 0, sz * (d / 2 - 0.005));
    for (const y of [0, h * 0.5, h - 0.01]) { bx(g, w, 0.01, 0.01, m, 0, y, d / 2 - 0.005); bx(g, w, 0.01, 0.01, m, 0, y, -d / 2 + 0.005); }
    return g;
  }
  bx(g, w, h, d, m, 0, 0, 0, Math.min(w, h, d) * 0.15);
  return g;
}
export function breadboard({ w = 0.3, d = 0.3, h = 0.012, color = '#1f2226' } = {}) {   // perforated plate
  const g = G();
  bx(g, w, h, d, col(color, { rough: 0.5, metal: 0.3 }));
  const dots = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.003, 0.003, 0.002, 6), col('#555b63'), 64);
  let k = 0;
  const m4 = new THREE.Matrix4();
  for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { m4.makeTranslation(-w / 2 + (i + 0.5) * w / 8, h + 0.001, -d / 2 + (j + 0.5) * d / 8); dots.setMatrixAt(k++, m4); }
  g.add(dots);
  return g;
}
export function keyboard({ w = 0.44, d = 0.14, color = '#1f2226' } = {}) {
  const g = G();
  bx(g, w, 0.022, d, color, 0, 0, 0, 0.005);
  bx(g, w * 0.95, 0.004, d * 0.8, col('#2e3238'), 0, 0.022, 0);
  return g;
}
export function mouse({ color = '#1f2226' } = {}) {
  const g = G();
  bx(g, 0.06, 0.03, 0.1, color, 0, 0, 0, 0.015);
  return g;
}
export function laptop({ w = 0.34, d = 0.24, open = true, color = '#3a3f46' } = {}) {
  const g = G();
  bx(g, w, 0.018, d, color, 0, 0, 0, 0.004);
  if (open) { const s = bx(g, w, d, 0.008, color, 0, 0, -d / 2, 0.004); s.rotation.x = -0.25; s.position.y = d / 2; bx(g, w * 0.92, d * 0.85, 0.002, '#0e1a2b', 0, d * 0.07, -d / 2 + 0.03); }
  return g;
}
export function spool({ d = 0.2, w = 0.07, color = '#e6e2da', hub = '#1f2226' } = {}) {   // filament spool standing on edge
  const g = G();
  const s = cy(g, d / 2, w, col(color, { rough: 0.5 }), 0, 0, 0, 24);
  s.rotation.z = Math.PI / 2; s.position.set(0, d / 2, 0);
  const h2 = cy(g, d * 0.28, w * 1.05, hub, 0, 0, 0, 16);
  h2.rotation.z = Math.PI / 2; h2.position.set(0, d / 2, 0);
  return g;
}
export function amsTop({ w = 0.38, d = 0.27, h = 0.2, color = '#1f2226' } = {}) {   // AMS 2 Pro on top of the H2D
  const g = G();
  bx(g, w, h * 0.75, d, color, 0, 0, 0, 0.02);
  bx(g, w * 0.98, h * 0.25, d * 0.98, col('#3a4652', { opacity: 0.55, rough: 0.1 }), 0, h * 0.75, 0, 0.02);
  return g;
}
export function towelDispenser({ w = 0.3, h = 0.38, d = 0.22, color = '#f4f4f2' } = {}) {
  const g = G();
  bx(g, w, h, d, color, 0, 0, 0, 0.04);
  bx(g, w * 0.4, h * 0.35, 0.004, col('#1f3a5c', { opacity: 0.8 }), 0, h * 0.45, d / 2 + 0.002, 0.02);
  return g;
}
export function disconnect({ w = 0.3, h = 0.4, d = 0.15, color = '#8a929b' } = {}) {   // fused disconnect switch
  const g = G();
  bx(g, w, h, d, col(color, { metal: 0.3, rough: 0.5 }));
  bx(g, 0.04, 0.12, 0.05, '#c0262d', w / 2 + 0.02, h * 0.45, 0);
  return g;
}
export function fireAlarm() {
  const g = G();
  bx(g, 0.13, 0.13, 0.05, '#c0262d', 0, 0, 0, 0.01);
  bx(g, 0.06, 0.04, 0.005, '#f4f4f2', 0, 0.06, 0.026);
  return g;
}
export function hook({ n = 3, w = 0.6 } = {}) {   // coat-hook rail
  const g = G();
  bx(g, w, 0.08, 0.02, '#8a6a48');
  for (let i = 0; i < n; i++) rod(g, [-w / 2 + (i + 0.5) * w / n, 0.04, 0.01], [-w / 2 + (i + 0.5) * w / n, 0.08, 0.08], 0.006, '#c5cad0');
  return g;
}
export function wallBoard({ w = 1.8, h = 1.2 } = {}) {   // whiteboard
  const g = G();
  bx(g, w, h, 0.02, '#c5cad0');
  bx(g, w - 0.04, h - 0.04, 0.004, col('#fbfbf8', { rough: 0.25 }), 0, 0.02, 0.011);
  bx(g, w * 0.6, 0.03, 0.06, '#c5cad0', 0, -0.03, 0.03);
  return g;
}
export function regulator({ color = '#c9a54a' } = {}) {   // gas regulator sitting on a cylinder valve
  const g = G();
  cy(g, 0.03, 0.06, col(color, { metal: 0.7, rough: 0.3 }), 0, 0, 0, 14);
  for (const s of [-1, 1]) { const gg = cy(g, 0.03, 0.02, '#f4f4f2', s * 0.05, 0.03, 0, 14); gg.rotation.z = Math.PI / 2; }
  return g;
}
export function cylinder({ d = 0.23, h = 1.45, body = '#1f2b5c', cap = '#7a5a2a', chain = true } = {}) {
  const g = G();
  lathe(g, [[0, 0], [d / 2, 0], [d / 2, h - d * 0.45], [d * 0.2, h - 0.06], [0.03, h], [0, h]], col(body, { rough: 0.45, metal: 0.2 }));
  cy(g, 0.045, 0.1, col(cap, { rough: 0.5, metal: 0.4 }), 0, h, 0, 14);
  return g;
}
export function heatSink({ w = 0.6, d = 0.6, h = 0.72, color = '#202327' } = {}) {   // heat-exchanger cabinet
  const g = G();
  bx(g, w, h, d, col(color, { rough: 0.6 }), 0, 0, 0, 0.01);
  for (let i = 0; i < 4; i++) { const m = rod(g, [w / 2 + 0.02, 0.15 + i * 0.03, -0.1 + i * 0.06], [w / 2 + 0.25, 0.04, -0.2 + i * 0.1], 0.012, i % 2 ? '#c0262d' : '#2563eb'); }
  return g;
}
export function pcbBoard({ w = 0.1, d = 0.07, color = '#1e7a3c' } = {}) {
  const g = G();
  bx(g, w, 0.002, d, color);
  bx(g, w * 0.3, 0.012, d * 0.3, '#1f2226', -w * 0.2, 0.002, 0);
  return g;
}
export function rackVials({ n = 6, pitch = 0.04, cap = '#c0262d' } = {}) {
  const g = G();
  bx(g, n * pitch + 0.02, 0.035, 0.06, '#f4f4f2');
  for (let i = 0; i < n; i++) {
    cy(g, 0.0135, 0.055, col('#e6eef3', { opacity: 0.7, rough: 0.1 }), -((n - 1) * pitch) / 2 + i * pitch, 0.035, 0, 12);
    cy(g, 0.0125, 0.014, cap, -((n - 1) * pitch) / 2 + i * pitch, 0.09, 0, 12);
  }
  return g;
}


// the island (spot E): a raised dark-wood shelf along its middle on black box pedestals, with a black-top bench on each
// side (t0169_B and t0189_B from its south-east, t0485_B from its west); open wood shelves under the raised part
export function islandBench({ w = 2.6, dB = 0.6, dW = 0.32, hB = 0.9, hW = 1.03 } = {}) {
  const g = G();
  for (const s of [-1, 1]) {
    const z = s * (dW / 2 + dB / 2);
    bx(g, w, 0.035, dB, col('#2b2f35', { rough: 0.35 }), 0, hB - 0.035, z);
    for (const sx of [-1, 1]) bx(g, 0.05, hB - 0.035, dB - 0.08, '#1f2226', sx * (w / 2 - 0.05), 0, z);
    bx(g, w - 0.1, 0.02, dB - 0.08, '#1f2226', 0, 0.12, z);
  }
  bx(g, w + 0.04, 0.045, dW + 0.06, col('#5a3618', { rough: 0.45 }), 0, hW - 0.045, 0);
  for (const sx of [-1, 0, 1]) bx(g, 0.18, hW - 0.045, dW, '#17191c', sx * (w / 2 - 0.12), 0, 0, 0.01);
  for (const y of [0.06, 0.5]) bx(g, w - 0.45, 0.02, dW - 0.04, col('#a8692e', { rough: 0.6 }), 0, y, 0);
  return g;
}
export function steelHousing({ w = 0.62, d = 0.42, h = 0.95, hopperD = 0.3, hopperH = 0.42 } = {}) {
  const g = G();
  const st = col('#c8cdd2', { metal: 0.75, rough: 0.28 });
  bx(g, w, h, d, st, 0, 0.12, 0, 0.08);
  for (let i = 0; i < 7; i++) bx(g, 0.012, h * 0.35, 0.004, col('#5b6168'), -w * 0.35 + i * w * 0.08, 0.2, d / 2 + 0.002);
  cy(g, hopperD / 2, hopperH, st, -w * 0.15, 0.12 + h, -d * 0.05, 28, hopperD * 0.42);
  bx(g, hopperD * 0.55, hopperD * 0.38, 0.01, '#0e1a2b', -w * 0.15, 0.12 + h + hopperH * 0.45, hopperD / 2 - 0.02);
  const ring = sh(new THREE.Mesh(new THREE.TorusGeometry(0.09, 0.04, 10, 20), col('#4b525a', { rough: 0.8 })));
  ring.position.set(w / 2 + 0.03, 0.12 + h * 0.85, d * 0.1); ring.rotation.y = Math.PI / 2; g.add(ring);
  return g;
}

// things that lean on a wall: a cardboard tube, and flat boards (lean = how far the top leans toward -z, in metres)
export function tube({ d = 0.08, l = 1.6, color = '#b68a58', lean = 0.12 } = {}) {
  const g = G();
  rod(g, [0, d / 2, lean], [0, l, 0], d / 2, col(color, { rough: 0.85 }), 14);
  return g;
}
export function panel({ w = 0.5, h = 0.6, t = 0.01, color = '#1f2226', lean = 0.1, n = 1 } = {}) {
  const g = G();
  for (let i = 0; i < n; i++) {
    const m = sh(new THREE.Mesh(new THREE.BoxGeometry(w, h, t), col(color, { rough: 0.8 })));
    m.position.set(i * 0.01, h / 2, lean / 2 + i * 0.012);
    m.rotation.x = -Math.atan2(lean, h);
    g.add(m);
  }
  return g;
}
export const ASSET_BUILDERS = {
  bottle, jug, can, tub, bucket, box, bag, sheet, tote, caseBox, officeChair, labStool, sideTable, deskTable, shelfBench,
  woodShelf, drawerCabinet, fileCabinet, ladder, coat, backpack, trashCan, wallSign, benchScale, analyticalBalance,
  regulatorBox, cableCoil, cableRamp, floorMatTile, funnel, tool, clamp, pipeBundle, printedPart, breadboard, keyboard,
  mouse, laptop, spool, amsTop, towelDispenser, disconnect, fireAlarm, hook, wallBoard, regulator, cylinder, heatSink,
  pcbBoard, rackVials, islandBench, steelHousing, tube, panel,
};
