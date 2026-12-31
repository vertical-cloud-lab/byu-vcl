// Simple, recognisable models of the CB154 equipment, in metres.
// Every builder returns a THREE.Group whose origin is the centre of the footprint on the
// floor (or on the bench top it stands on), with the machine's front facing +Z.
// Envelopes come from vendor specs where one exists (see ../README.md); the shapes between
// are simplified on purpose. Nothing here is vendor CAD.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const MAT = {};
const SPEC = {
  floor:     { color: 0xd8d4cc, roughness: 0.95 },
  wall:      { color: 0xf1eee8, roughness: 0.9 },
  wallTop:   { color: 0x4b5563, roughness: 0.9 },
  door:      { color: 0x9c7a55, roughness: 0.7 },
  doorFrame: { color: 0x6b7280, roughness: 0.6 },
  steel:     { color: 0xc5cad0, roughness: 0.35, metalness: 0.6 },
  steelDark: { color: 0x6f767e, roughness: 0.45, metalness: 0.5 },
  panel:     { color: 0x8a929b, roughness: 0.5, metalness: 0.4, transparent: true, opacity: 0.28, depthWrite: false },
  panelEdge: { color: 0x4b525a, roughness: 0.5, metalness: 0.4 },
  // clear PVC strip curtain: 8 in strips at 50% overlap, so the fill is two layers thick everywhere and the strip
  // edges read as faint vertical lines (the walk's frames 1:13 and 1:34, the Aug 19 build photo)
  // scuffed clear PVC reads milky blue-grey in the walk (t0213_A, t0219_B): two overlapping strips hide most of what is behind
  strip:     { color: 0xb3c2cc, roughness: 0.22, metalness: 0.0, transparent: true, opacity: 0.45, depthWrite: false, side: THREE.DoubleSide },
  stripEdge: { color: 0x8d9fa9, roughness: 0.25, transparent: true, opacity: 0.5, depthWrite: false },
  blue:      { color: 0x2338b5, roughness: 0.45, metalness: 0.15 },
  white:     { color: 0xf4f4f2, roughness: 0.6 },
  offwhite:  { color: 0xe6e2da, roughness: 0.7 },
  grey:      { color: 0x9aa1a9, roughness: 0.6 },
  greyDark:  { color: 0x3f444b, roughness: 0.6 },
  black:     { color: 0x1f2226, roughness: 0.6 },
  screen:    { color: 0x0e1a2b, roughness: 0.25, emissive: 0x16304f, emissiveIntensity: 0.6 },
  glass:     { color: 0xbfd9ee, roughness: 0.1, transparent: true, opacity: 0.25, depthWrite: false },
  tinted:    { color: 0x3a4652, roughness: 0.1, transparent: true, opacity: 0.55, depthWrite: false },
  plywood:   { color: 0xc8a06a, roughness: 0.8 },
  cardboard: { color: 0xb68a58, roughness: 0.9 },
  wood:      { color: 0x8a6a48, roughness: 0.8 },
  rubber:    { color: 0x55595f, roughness: 0.95 },
  red:       { color: 0xc0262d, roughness: 0.5 },
  yellow:    { color: 0xf2c230, roughness: 0.5 },
  green:     { color: 0x2f7d4a, roughness: 0.5 },
  pcb:       { color: 0x1e7a3c, roughness: 0.6 },
  brass:     { color: 0xc9a54a, roughness: 0.35, metalness: 0.7 },
  cylinder:  { color: 0x1f2b5c, roughness: 0.5, metalness: 0.2 },
  bluePlate: { color: 0x2456d6, roughness: 0.45, metalness: 0.2 },
  acrylic:   { color: 0xdfeaf2, roughness: 0.1, transparent: true, opacity: 0.35, depthWrite: false },
  cone:      { color: 0xffc53d, roughness: 0.5, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide },
  cabinetGrey: { color: 0x8d949c, roughness: 0.55, metalness: 0.25 },
  counter:   { color: 0x5b6168, roughness: 0.5 },
  laminate:  { color: 0xe9e4d8, roughness: 0.6 },
  orange:    { color: 0xe8772e, roughness: 0.5 },
  counterBlack: { color: 0x3a3f46, roughness: 0.4 },
  woodCab:   { color: 0xa8743f, roughness: 0.6 },
  woodLight: { color: 0xc89a62, roughness: 0.7 },
  boardWhite: { color: 0xfbfbf8, roughness: 0.25 },
  pvc:       { color: 0xf3f3ee, roughness: 0.5 },
  roof:      { color: 0x9aa3ad, roughness: 0.6, metalness: 0.3, transparent: true, opacity: 0.1, depthWrite: false },
  canvas:    { color: 0xe9e1cf, roughness: 0.95, transparent: true, opacity: 0.5, depthWrite: false, side: THREE.DoubleSide },
  canvasSolid: { color: 0xe2d9c4, roughness: 0.95 },
  woodDesk:  { color: 0x8b5a2b, roughness: 0.45 },
  pink:      { color: 0xe94c9b, roughness: 0.5 },
  beige:     { color: 0xcdbf9f, roughness: 0.45, metalness: 0.3 },
  ledLight:  { color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 0.6, roughness: 0.3 },
  galv:      { color: 0xb9bec3, roughness: 0.45, metalness: 0.55 },
  // the enclosure's sheet: unpainted galvanized steel, dull silver with a soft sheen
  galvSheet: { color: 0xc9ced3, roughness: 0.42, metalness: 0.35 },
  galvSeam:  { color: 0xa3aab1, roughness: 0.45, metalness: 0.35 },
  galvTrim:  { color: 0xd9dde1, roughness: 0.35, metalness: 0.45 },
  galvCut:   { color: 0x6f767e, roughness: 0.6, metalness: 0.3 },
  galvGhost: { color: 0xc9ced3, roughness: 0.5, metalness: 0.2, transparent: true, opacity: 0.08, depthWrite: false },
};

// Textured materials (scene/tex.js) can replace the flat SPEC colours: useMaterials(MATERIALS) before building anything.
let OVERRIDE = null;
export function useMaterials(m) { OVERRIDE = m; for (const k of Object.keys(MAT)) delete MAT[k]; }
export function mat(name) {
  if (!MAT[name]) MAT[name] = (OVERRIDE && name in OVERRIDE && OVERRIDE[name]) || new THREE.MeshStandardMaterial(SPEC[name] || { color: 0xff00ff });
  return MAT[name];
}

function shadow(m, cast = true) { m.castShadow = cast; m.receiveShadow = true; return m; }

// box from its bottom-centre: w along x, h along y (up), d along z
export function box(g, w, h, d, m, x = 0, y = 0, z = 0, r = 0) {
  const geo = r > 0 ? new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2, h / 2, d / 2)) : new THREE.BoxGeometry(w, h, d);
  const mesh = shadow(new THREE.Mesh(geo, typeof m === 'string' ? mat(m) : m));
  mesh.position.set(x, y + h / 2, z);
  g.add(mesh);
  return mesh;
}

export function cyl(g, r, h, m, x = 0, y = 0, z = 0, seg = 24, rTop = null) {
  const mesh = shadow(new THREE.Mesh(new THREE.CylinderGeometry(rTop ?? r, r, h, seg), typeof m === 'string' ? mat(m) : m));
  mesh.position.set(x, y + h / 2, z);
  g.add(mesh);
  return mesh;
}

// a bar between two points (for frames, legs, arm links)
export function bar(g, a, b, r, m, seg = 10) {
  const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b);
  const len = va.distanceTo(vb);
  const mesh = shadow(new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, seg), typeof m === 'string' ? mat(m) : m));
  mesh.position.copy(va).add(vb).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), vb.clone().sub(va).normalize());
  g.add(mesh);
  return mesh;
}

function sqbar(g, a, b, s, m) {
  const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b);
  const len = va.distanceTo(vb);
  const mesh = shadow(new THREE.Mesh(new THREE.BoxGeometry(s, len, s), typeof m === 'string' ? mat(m) : m));
  mesh.position.copy(va).add(vb).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), vb.clone().sub(va).normalize());
  g.add(mesh);
  return mesh;
}

// ---------------------------------------------------------------- furniture
export function table({ w = 1.5, d = 0.75, h = 0.74, top = 'white', legs = 'grey', shelf = false } = {}) {
  const g = new THREE.Group();
  box(g, w, 0.035, d, top, 0, h - 0.035, 0);
  const lx = w / 2 - 0.05, lz = d / 2 - 0.05;
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) sqbar(g, [sx * lx, 0, sz * lz], [sx * lx, h - 0.035, sz * lz], 0.04, legs);
  if (shelf) box(g, w - 0.1, 0.025, d - 0.1, legs, 0, 0.18, 0);
  return g;
}

export function workbench({ w = 1.8, d = 0.76, h = 0.9, top = 'plywood' } = {}) {
  const g = table({ w, d, h, top, legs: 'steelDark', shelf: true });
  return g;
}

export function cabinet({ w = 0.9, d = 0.45, h = 1.83, m = 'cabinetGrey', doors = 2 } = {}) {
  const g = new THREE.Group();
  box(g, w, h, d, m);
  for (let i = 1; i < doors; i++) box(g, 0.006, h - 0.1, 0.004, 'greyDark', -w / 2 + (w * i) / doors, 0.05, d / 2 + 0.002);
  for (let i = 0; i < doors; i++) box(g, 0.015, 0.12, 0.02, 'black', -w / 2 + (w * (i + 0.5)) / doors + (i % 2 ? -0.05 : 0.05), h * 0.5, d / 2 + 0.01);
  return g;
}

export function shelving({ w = 1.2, d = 0.45, h = 1.8, levels = 5, fill = true } = {}) {
  const g = new THREE.Group();
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) sqbar(g, [sx * (w / 2 - 0.015), 0, sz * (d / 2 - 0.015)], [sx * (w / 2 - 0.015), h, sz * (d / 2 - 0.015)], 0.025, 'steel');
  for (let i = 0; i < levels; i++) {
    const y = 0.1 + (i * (h - 0.15)) / (levels - 1);
    box(g, w, 0.02, d, 'steel', 0, y, 0);
    if (fill && i < levels - 1) {
      const n = 2 + (i % 2);
      for (let k = 0; k < n; k++) box(g, w / (n + 0.6), 0.16 + 0.05 * ((i + k) % 3), d * 0.8, k % 2 ? 'cardboard' : 'white', -w / 2 + (w * (k + 0.5)) / n, y + 0.02, 0);
    }
  }
  return g;
}

export function sinkUnit({ w = 1.5, d = 0.6, h = 0.9, basins = 1 } = {}) {
  const g = new THREE.Group();
  box(g, w, h - 0.04, d, 'laminate');
  box(g, w + 0.02, 0.04, d + 0.02, 'counter', 0, h - 0.04, 0);
  for (let i = 0; i < basins; i++) {
    const x = -w / 2 + (w * (i + 0.5)) / basins;
    box(g, 0.45, 0.012, 0.36, 'steel', x, h, 0.02);
    cyl(g, 0.012, 0.28, 'steel', x, h, -0.22);
    bar(g, [x, h + 0.28, -0.22], [x, h + 0.28, -0.06], 0.012, 'steel');
  }
  for (let i = 0; i < Math.round(w / 0.5); i++) box(g, 0.004, h - 0.14, 0.004, 'grey', -w / 2 + (i + 1) * (w / Math.round(w / 0.5)), 0.08, d / 2 + 0.002);
  return g;
}

export function eyewash() {
  const g = new THREE.Group();
  cyl(g, 0.11, 0.05, 'yellow', 0, 0, 0);
  cyl(g, 0.02, 0.12, 'green', -0.05, 0.05, 0);
  cyl(g, 0.02, 0.12, 'green', 0.05, 0.05, 0);
  return g;
}

export function chair({ m = 'red' } = {}) {
  const g = new THREE.Group();
  cyl(g, 0.3, 0.04, 'black', 0, 0.02, 0, 5);
  cyl(g, 0.025, 0.4, 'steel', 0, 0.06, 0);
  box(g, 0.48, 0.08, 0.46, m, 0, 0.46, 0, 0.03);
  box(g, 0.46, 0.42, 0.07, m, 0, 0.56, -0.22, 0.03);
  return g;
}

export function trash({ r = 0.25, h = 0.8, m = 'black' } = {}) {
  const g = new THREE.Group();
  cyl(g, r, h, m, 0, 0, 0, 20, r * 1.06);
  return g;
}

export function floorMat({ w = 0.9, d = 1.5, m = 'rubber' } = {}) {
  const g = new THREE.Group();
  const mesh = box(g, w, 0.012, d, m);
  mesh.castShadow = false;
  return g;
}

export function monitor({ w = 0.55 } = {}) {
  const g = new THREE.Group();
  box(g, 0.2, 0.015, 0.16, 'black');
  box(g, 0.04, 0.3, 0.03, 'black', 0, 0.015, -0.03);
  box(g, w, w * 0.6, 0.03, 'black', 0, 0.15, 0);
  box(g, w - 0.03, w * 0.6 - 0.03, 0.002, 'screen', 0, 0.165, 0.016);
  return g;
}

export function pcTower() {
  const g = new THREE.Group();
  box(g, 0.19, 0.42, 0.42, 'black', 0, 0, 0, 0.01);
  return g;
}

// ---------------------------------------------------------------- powder line
// AMAZEMET rePowder: operational footprint 1000 x 800 x 1600 mm (O&MM p. 42); blue cabinet,
// furnace head and slanted stainless atomisation chamber at the front, HMI on its side arm.
export function atomizer() {
  const g = new THREE.Group();
  const cw = 0.86, cd = 0.48, y0 = -0.4 + 0.3; // cabinet front face, local z (front is +z here, so flip below)
  // feet + base frame
  for (const sx of [-1, 1]) box(g, 0.06, 0.06, 0.64, 'blue', sx * 0.357, 0.05, 0.0);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(g, 0.05, 0.05, 'steel', sx * 0.357, 0, sz * 0.3);
  // cabinet sits towards the back; process parts in front (+z)
  const cz = -0.4 + cd / 2 + 0.02;
  box(g, cw, 1.48, cd, 'blue', 0, 0.11, cz, 0.01);
  // control panel + display, top right of the front face
  box(g, 0.25, 0.3, 0.01, 'white', 0.27, 1.18, cz + cd / 2 + 0.005);
  box(g, 0.14, 0.07, 0.004, 'screen', 0.26, 1.38, cz + cd / 2 + 0.012);
  // HMI touchscreen on a short arm off the front face, right of the furnace head, turned toward the
  // operator (10/01 enclosure-camera frame)
  const hmi = new THREE.Group();
  box(hmi, 0.36, 0.44, 0.05, 'black', 0, 0, 0, 0.01);
  box(hmi, 0.32, 0.38, 0.004, 'screen', 0, 0.03, 0.026);
  hmi.position.set(0.12, 0.86, cz + cd / 2 + 0.09); hmi.rotation.y = -0.45;
  g.add(hmi);
  box(g, 0.05, 0.05, 0.08, 'black', 0.16, 1.06, cz + cd / 2 + 0.04);
  // furnace head (stainless drum), top left in front of the cabinet
  const fx = -0.23, fz = cz + cd / 2 + 0.17;
  cyl(g, 0.145, 0.27, 'steel', fx, 1.06, fz, 28);
  cyl(g, 0.145, 0.07, 'steel', fx, 1.33, fz, 28, 0.085);
  box(g, 0.3, 0.29, 0.06, 'steel', fx, 1.04, cz + cd / 2 + 0.03);
  cyl(g, 0.095, 0.07, 'black', fx, 0.96, fz);
  cyl(g, 0.075, 0.12, 'steel', fx, 0.9, fz);
  // slanted atomisation chamber (front profile extruded 0.33 m)
  const shape = new THREE.Shape();
  shape.moveTo(-0.30, 1.0); shape.lineTo(0.23, 1.0); shape.lineTo(0.23, 0.56); shape.lineTo(0.08, 0.56); shape.lineTo(-0.30, 0.80); shape.closePath();
  const ch = shadow(new THREE.Mesh(new THREE.ExtrudeGeometry(shape, { depth: 0.33, bevelEnabled: true, bevelSize: 0.01, bevelThickness: 0.01, bevelSegments: 2 }), mat('steel')));
  ch.position.set(0, 0, cz + cd / 2);
  g.add(ch);
  // ultrasonic unit through the chamber door, angled down-left
  const us = bar(g, [-0.3, 0.83, cz + cd / 2 + 0.165], [-0.46, 0.7, cz + cd / 2 + 0.165], 0.045, 'white');
  us.castShadow = true;
  // chute cone, airlock valve, powder container
  const cx = 0.15, czz = cz + cd / 2 + 0.165;
  cyl(g, 0.125, 0.03, 'steel', cx, 0.53, czz);
  cyl(g, 0.035, 0.15, 'steel', cx, 0.38, czz, 20, 0.11);
  cyl(g, 0.055, 0.05, 'steel', cx, 0.33, czz);
  cyl(g, 0.09, 0.15, 'steel', cx, 0.18, czz);
  // main switch (red) on the front face
  cyl(g, 0.035, 0.03, 'red', 0.32, 1.06, cz + cd / 2 + 0.015).rotation.x = Math.PI / 2;
  return g;
}

export function genericUnit({ w = 0.5, d = 0.6, h = 0.6, m = 'greyDark', vents = true, screen = false } = {}) {
  const g = new THREE.Group();
  box(g, w, h, d, m, 0, 0.03, 0, 0.012);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(g, 0.025, 0.03, 'black', sx * (w / 2 - 0.05), 0, sz * (d / 2 - 0.05));
  if (vents) for (let i = 0; i < 5; i++) box(g, w * 0.6, 0.008, 0.004, 'black', 0, 0.03 + h * 0.25 + i * 0.03, d / 2 + 0.002);
  if (screen) box(g, w * 0.3, h * 0.15, 0.004, 'screen', w * 0.15, 0.03 + h * 0.72, d / 2 + 0.003);
  return g;
}

// A cylinder chained to a wall rack. rackW is the rack's length; rackDx shifts the rack along the wall
// (the 10/01 frame shows a long three-place rack with the one cylinder at its atomizer end).
export function gasCylinder({ r = 0.115, h = 1.45, m = 'cylinder', rack = true, rackW = 0.42, rackDx = 0, n = 1, spacing = 0.3 } = {}) {
  const g = new THREE.Group();
  for (let i = 0; i < n; i++) {
    const x = i * spacing;
    cyl(g, r, h - 0.12, m, x, 0, 0, 24);
    cyl(g, r, 0.06, m, x, h - 0.12, 0, 24, r * 0.55);
    cyl(g, 0.03, 0.08, 'brass', x, h - 0.06, 0);
    if (i > 0) continue;
    box(g, 0.14, 0.05, 0.05, 'brass', 0, h - 0.02, 0.02);
    cyl(g, 0.035, 0.03, 'brass', -0.06, h - 0.01, 0.05).rotation.x = Math.PI / 2;   // the regulator's two gauges
    cyl(g, 0.035, 0.03, 'brass', 0.06, h - 0.01, 0.05).rotation.x = Math.PI / 2;
  }
  if (rack) {
    for (const y of [1.05, 0.55]) {
      box(g, rackW, 0.06, 0.05, 'black', rackDx, y, -r - 0.03);
      for (let i = 0; i < Math.max(1, Math.round(rackW / 0.33)); i++) {
        const x = rackDx - rackW / 2 + (i + 0.5) * (rackW / Math.max(1, Math.round(rackW / 0.33)));
        box(g, 0.05, 0.05, 0.1, 'black', x - 0.12, y, -r + 0.02); box(g, 0.05, 0.05, 0.1, 'black', x + 0.12, y, -r + 0.02);
      }
    }
    for (const sx of [-1, 1]) box(g, 0.05, 0.75, 0.04, 'black', rackDx + sx * (rackW / 2 - 0.03), 0.4, -r - 0.05);
    for (let i = 0; i < n; i++) for (const y of [1.08, 0.58]) {
      const chain = new THREE.Mesh(new THREE.TorusGeometry(r + 0.012, 0.008, 6, 24), mat('steel'));
      chain.rotation.x = Math.PI / 2; chain.position.set(i * spacing, y, 0); g.add(chain);
    }
  }
  return g;
}

// Sit-stand desk: a plywood top on two grey T-legs.
export function standDesk({ w = 1.5, d = 0.76, h = 0.74, top = 'woodLight' } = {}) {
  const g = new THREE.Group();
  box(g, w, 0.025, d, top, 0, h - 0.025, 0);
  for (const sx of [-1, 1]) {
    box(g, 0.08, h - 0.1, 0.06, 'grey', sx * (w / 2 - 0.12), 0.03, 0);
    box(g, 0.07, 0.03, d - 0.05, 'grey', sx * (w / 2 - 0.12), 0, 0);
    box(g, 0.06, 0.04, d - 0.12, 'grey', sx * (w / 2 - 0.12), h - 0.065, 0);
  }
  box(g, w - 0.3, 0.04, 0.05, 'grey', 0, h - 0.07, -d / 4);
  return g;
}

// Vertical service drops on a wall: copper chilled-water pipes and a conduit, with a strut channel.
export function wallPipes({ h = 3.0, y0 = 1.6, xs = [-0.12, 0.0, 0.18], strutW = 0.75 } = {}) {
  const g = new THREE.Group();
  xs.forEach((x, i) => cyl(g, i === 2 ? 0.012 : 0.016, h - y0, i === 2 ? 'steel' : 'brass', x, y0, 0.05 + i * 0.005, 12));
  box(g, strutW, 0.04, 0.04, 'steel', 0.03, y0 + 0.75, 0.02);
  return g;
}

// Floor-standing extinguisher: yellow body (Class D, for metal fires), black head and hose.
export function extinguisher({ r = 0.085, h = 0.62, m = 'yellow' } = {}) {
  const g = new THREE.Group();
  cyl(g, r, h - 0.1, m, 0, 0, 0, 20);
  cyl(g, r, 0.05, m, 0, h - 0.1, 0, 20, r * 0.5);
  box(g, 0.05, 0.08, 0.12, 'black', 0, h - 0.05, 0.02);
  bar(g, [0, h - 0.04, 0.08], [0.06, 0.25, r + 0.02], 0.012, 'black');
  return g;
}

// Drafting stool: five-star base, gas post, round seat and foot ring.
export function stool({ h = 0.66, m = 'black' } = {}) {
  const g = new THREE.Group();
  cyl(g, 0.28, 0.04, m, 0, 0.02, 0, 5);
  cyl(g, 0.025, h - 0.08, 'steel', 0, 0.06, 0);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.01, 6, 24), mat('steel')); ring.rotation.x = Math.PI / 2; ring.position.y = 0.4; g.add(ring);
  cyl(g, 0.19, 0.07, m, 0, h - 0.04, 0, 24);
  return g;
}

// A plain lidded box (cardboard by default), for stock and clutter.
export function crate({ w = 0.45, d = 0.35, h = 0.3, m = 'cardboard' } = {}) {
  const g = new THREE.Group();
  box(g, w, h, d, m, 0, 0, 0, 0.005);
  return g;
}

// Nilfisk CFM 118EXP ATEX vacuum: stainless drum on a wheeled trolley.
export function vacuum() {
  const g = new THREE.Group();
  box(g, 0.55, 0.08, 0.7, 'steelDark', 0, 0.08, 0);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(g, 0.05, 0.08, 'black', sx * 0.22, 0, sz * 0.28);
  cyl(g, 0.22, 0.62, 'steel', 0, 0.16, 0.05, 28);
  cyl(g, 0.2, 0.22, 'steel', 0, 0.78, 0.05, 28, 0.14);
  bar(g, [0.1, 0.95, 0.05], [0.25, 1.1, -0.15], 0.04, 'steel');
  const hose = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.025, 8, 24, Math.PI * 1.5), mat('black'));
  hose.position.set(-0.05, 0.55, 0.32); hose.rotation.y = 0.3; hose.castShadow = true; g.add(hose);
  return g;
}

// Ducted / floor dehumidifier: a cabinet with a supply duct stub on top.
export function dehumidifier({ w = 0.55, d = 0.45, h = 0.75, duct = 0.0, ductH = 0.0, rods = 0 } = {}) {
  const g = new THREE.Group();
  if (rods > 0) {   // hung from threaded rod on strut channel, just clear of the enclosure roof
    for (const sx of [-1, 1]) { box(g, 0.05, 0.04, d + 0.1, 'steel', sx * (w / 2 + 0.03), -0.04, 0); for (const sz of [-1, 1]) cyl(g, 0.006, rods + 0.04, 'steel', sx * (w / 2 + 0.03), -0.04, sz * (d / 2 + 0.03), 6); }
  }
  box(g, w, h, d, 'white', 0, 0.04, 0, 0.02);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(g, 0.03, 0.04, 'black', sx * (w / 2 - 0.06), 0, sz * (d / 2 - 0.06));
  for (let i = 0; i < 6; i++) box(g, w * 0.7, 0.01, 0.004, 'grey', 0, 0.12 + i * 0.05, d / 2 + 0.002);
  box(g, w * 0.3, 0.08, 0.004, 'screen', 0, h - 0.12, d / 2 + 0.003);
  if (duct > 0) cyl(g, duct / 2, ductH, 'steel', 0, h + 0.04, 0, 20);
  return g;
}

export function airgradient() {
  const g = new THREE.Group();
  box(g, 0.13, 0.13, 0.05, 'white', 0, 0, 0, 0.01);
  box(g, 0.07, 0.035, 0.002, 'screen', 0, 0.075, 0.026);
  return g;
}

// A camera with its view cone (drawn short, as a hint of where it looks).
export function camera({ cone = 0.9, fov = 70, tilt = -35, m = 'black' } = {}) {
  const g = new THREE.Group();
  const head = new THREE.Group();
  box(head, 0.07, 0.06, 0.08, m, 0, -0.03, 0, 0.008);
  cyl(head, 0.018, 0.02, 'glass', 0, -0.018, 0.045).rotation.x = Math.PI / 2;
  if (cone > 0) {
    const r = Math.tan((fov * Math.PI) / 360) * cone;
    const c = new THREE.Mesh(new THREE.ConeGeometry(r, cone, 24, 1, true), mat('cone'));
    c.rotation.x = Math.PI / 2;     // apex at the lens, opening along +z
    c.position.set(0, 0, 0.05 + cone / 2);
    c.rotation.x = -Math.PI / 2;
    c.renderOrder = 5;
    head.add(c);
  }
  head.rotation.x = (-tilt * Math.PI) / 180;
  g.add(head);
  return g;
}

export function pi({ m = 'red' } = {}) {
  const g = new THREE.Group();
  box(g, 0.095, 0.03, 0.065, m, 0, 0, 0, 0.006);
  box(g, 0.093, 0.004, 0.063, 'white', 0, 0.03, 0);
  return g;
}

// Clear PVC strip curtain across a doorway `width` wide whose head is at `height`, centred on x = 0, hanging in the
// plane z = 0 from a bolted steel bar on its +z side. 8 in (0.2 m) strips at 50% overlap, each with its two edges
// drawn as faint lines; the strips stop 15 mm off the floor. `top` cuts the curtain (and drops the bar) for cutaways.
export function stripCurtain(width, height, { strip = 0.2, pitch = 0.1, top = Infinity } = {}) {
  const g = new THREE.Group();
  const y1 = Math.min(height - 0.06, top), y0 = 0.015;
  if (y1 > y0) {
    const n = Math.max(2, Math.ceil((width - strip) / pitch) + 1);
    const step = (width - strip) / (n - 1);
    for (let i = 0; i < n; i++) {
      const x = -width / 2 + strip / 2 + i * step, z = -0.004 * (i % 2);
      const s = new THREE.Mesh(new THREE.BoxGeometry(strip, y1 - y0, 0.002), mat('strip'));
      s.position.set(x, (y0 + y1) / 2, z); s.renderOrder = 4;
      g.add(s);
      for (const e of [-1, 1]) {
        const l = new THREE.Mesh(new THREE.BoxGeometry(0.003, y1 - y0, 0.003), mat('stripEdge'));
        l.position.set(x + e * (strip / 2 - 0.0015), (y0 + y1) / 2, z); l.renderOrder = 4;
        g.add(l);
      }
    }
  }
  if (height <= top) {   // mounting bar: a galvanized angle with a row of bolts, on the inside face above the strips
    box(g, width + 0.04, 0.075, 0.045, 'galvTrim', 0, height - 0.075, 0.03);
    for (let x = -width / 2 + 0.06; x < width / 2 - 0.03; x += 0.1) cyl(g, 0.007, 0.012, 'steelDark', x, height - 0.045, 0.055, 6).rotation.x = Math.PI / 2;
  }
  return g;
}

// ---------------------------------------------------------------- the atomizer enclosure
// Galvanized sheet-steel panels, built against the room's two block walls so that only the two free faces and the
// ceiling are steel; a clear strip curtain in each free face (Jun-Aug build photos, digital-alloy-lab#142; #288;
// the 30 November walk). E is lab.js's ENCLOSURE: h, outline, sides [{a, b, n, openings: [{from, to, h}]}], panelW.
// Each face is built twice, full height and cut down to `cutH` with a faint ghost above the cut;
// enclosureCutaway() picks one per face for each view, and hides the ceiling from above.
export function enclosure(E, { cutH = 1.1 } = {}) {
  const root = new THREE.Group();
  const h = E.h, T = E.t ?? 0.05, pw = E.panelW ?? 0.61;
  const faces = [];
  for (const side of E.sides) {
    let a = new THREE.Vector2(...side.a), b = new THREE.Vector2(...side.b);
    const n = new THREE.Vector2(...side.n), len = a.distanceTo(b);
    let ops = (side.openings || []).map((o) => ({ ...o }));
    // local +x runs a -> b and local +z must be the outward normal; flip the face if it isn't
    let dir = b.clone().sub(a).normalize();
    if (-dir.y * n.x + dir.x * n.y < 0) {
      [a, b] = [b, a];
      dir = b.clone().sub(a).normalize();
      ops = ops.map((o) => ({ ...o, from: len - o.to, to: len - o.from }));
    }
    ops.sort((p, q) => p.from - q.from);
    const place = (g) => { g.position.set(a.x, 0, a.y); g.rotation.y = Math.atan2(-dir.y, dir.x); root.add(g); return g; };
    const full = place(enclosureFace(len, h, T, pw, ops, h));
    const cut = place(enclosureFace(len, h, T, pw, ops, cutH));
    cut.visible = false;
    faces.push({ full, cut, a: new THREE.Vector2(...side.a), n });
  }
  // ceiling: galvanized panels on top of the walls, seams every panel width
  const xs = E.outline.map((p) => p[0]), ys = E.outline.map((p) => p[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const roof = new THREE.Group();
  box(roof, x1 - x0, 0.03, y1 - y0, 'galvSheet', (x0 + x1) / 2, h, (y0 + y1) / 2);
  const k = Math.max(1, Math.round((x1 - x0) / pw));
  for (let i = 1; i < k; i++) box(roof, 0.03, 0.012, y1 - y0, 'galvSeam', x0 + (i * (x1 - x0)) / k, h + 0.03, (y0 + y1) / 2);
  root.add(roof);
  const poly = E.outline;
  const inside = (x, y) => {   // point in the footprint polygon (even-odd)
    let c = false;
    for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      const [xi, yi] = poly[i], [xj, yj] = poly[j];
      if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) c = !c;
    }
    return c;
  };
  root.userData = { faces, roof, h, inside };
  return root;
}

// One free face in local coordinates: x from 0 to len along it, y up, the inside surface at z = 0 and the outside
// at z = T. Panels of about `pw` between the doorways' jambs, transom panels over each doorway, galvanized trim
// round the doorways and along the ends, the strip curtain on the inside. Everything stops at yTop.
function enclosureFace(len, h, T, pw, ops, yTop) {
  const g = new THREE.Group();
  const cutDown = yTop < h - 1e-6;
  const at = (s0, s1, y0, y1, z0, z1, m) => {
    if (s1 - s0 < 0.002 || y1 - y0 < 0.002) return;
    const mesh = shadow(new THREE.Mesh(new THREE.BoxGeometry(s1 - s0, y1 - y0, z1 - z0), mat(m)));
    mesh.position.set((s0 + s1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
    g.add(mesh);
  };
  // sheet, and the seams between panels (a batten on each side)
  const seam = (s, y0, y1) => { at(s - 0.015, s + 0.015, y0, y1, T, T + 0.008, 'galvSeam'); at(s - 0.015, s + 0.015, y0, y1, -0.008, 0, 'galvSeam'); };
  let cur = 0;
  const solid = [];
  for (const o of ops) { solid.push([cur, o.from]); cur = o.to; }
  solid.push([cur, len]);
  for (const [s0, s1] of solid) {
    at(s0, s1, 0, yTop, 0, T, 'galvSheet');
    const k = Math.max(1, Math.round((s1 - s0) / pw));
    for (let i = 1; i < k; i++) seam(s0 + (i * (s1 - s0)) / k, 0, yTop);
  }
  for (const o of ops) {
    const dh = o.h;
    if (yTop > dh) {   // transom over the doorway, with its own panel seams
      at(o.from, o.to, dh, yTop, 0, T, 'galvSheet');
      const k = Math.max(1, Math.round((o.to - o.from) / pw));
      for (let i = 1; i < k; i++) seam(o.from + (i * (o.to - o.from)) / k, dh, yTop);
    }
    // trim: a U-channel up each jamb and across the head, proud of both faces
    for (const s of [o.from, o.to]) at(s - (s === o.from ? 0.045 : 0), s + (s === o.to ? 0.045 : 0), 0, Math.min(dh, yTop), -0.012, T + 0.012, 'galvTrim');
    if (yTop >= dh + 0.05) at(o.from - 0.045, o.to + 0.045, dh, dh + 0.05, -0.012, T + 0.012, 'galvTrim');
    // the curtain hangs just inside the wall
    const c = stripCurtain(o.to - o.from, dh, { top: yTop });
    c.position.set((o.from + o.to) / 2, 0, -0.035);
    g.add(c);
  }
  // corner angles at both ends, a base angle along the floor
  for (const s of [0, len]) at(s - 0.03, s + 0.03, 0, yTop, T - 0.002, T + 0.01, 'galvTrim');
  for (const [s0, s1] of solid) at(s0, s1, 0, 0.05, T, T + 0.006, 'galvTrim');
  if (cutDown) {
    at(0, len, yTop - 0.012, yTop + 0.004, -0.004, T + 0.004, 'galvCut');   // the cut edge reads as a section
    at(0, len, yTop, h, 0, T, 'galvGhost');
    at(0, len, h - 0.03, h, T - 0.002, T + 0.01, 'galvTrim');
    for (const s of [0, len]) at(s - 0.015, s + 0.015, yTop, h, T - 0.002, T + 0.01, 'galvTrim');
  } else {
    at(0, len, h - 0.04, h, T - 0.002, T + 0.012, 'galvTrim');   // top edge angle
  }
  return g;
}

// Cut away the faces between the camera and the enclosure's inside when the view is from above the roof or looks
// into the enclosure from outside; from above, the ceiling goes too. Otherwise everything stands full height.
export function enclosureCutaway(g, camPos, target = null) {
  const d = g && g.userData;
  if (!d || !d.faces) return;
  const above = camPos.y > d.h + 0.15;
  const lookIn = !!target && d.inside(target.x, target.z) && !d.inside(camPos.x, camPos.z);
  d.roof.visible = !above;
  for (const o of d.withRoof || []) o.visible = !above;
  for (const f of d.faces) {
    const out = (camPos.x - f.a.x) * f.n.x + (camPos.z - f.a.y) * f.n.y > 0.01;
    const cut = out && (above || lookIn);
    f.full.visible = !cut;
    f.cut.visible = cut;
  }
}

// ---------------------------------------------------------------- liquid handling
// Opentrons OT-2: 63 x 57 x 66 cm, aluminium frame with clear panels and the deck inside.
export function ot2({ blackout = true } = {}) {
  const g = new THREE.Group();
  const W = 0.63, D = 0.57, H = 0.66;
  box(g, W, 0.11, D, 'black', 0, 0, 0, 0.01);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) sqbar(g, [sx * (W / 2 - 0.02), 0.11, sz * (D / 2 - 0.02)], [sx * (W / 2 - 0.02), H, sz * (D / 2 - 0.02)], 0.035, 'grey');
  box(g, W, 0.05, D, 'grey', 0, H - 0.05, 0);
  // clear side and front windows
  for (const sx of [-1, 1]) box(g, 0.004, H - 0.17, D - 0.06, 'acrylic', sx * (W / 2 - 0.02), 0.11, 0);
  box(g, W - 0.06, H - 0.17, 0.004, 'acrylic', 0, 0.11, D / 2 - 0.02);
  // deck with labware slots
  box(g, W - 0.08, 0.02, D - 0.1, 'steel', 0, 0.11, 0.0);
  for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) box(g, 0.128, 0.03 + ((i + j) % 3) * 0.012, 0.086, (i + j) % 2 ? 'white' : 'black', -0.16 + i * 0.16, 0.13, -0.18 + j * 0.115);
  // gantry with the two pipettes
  box(g, W - 0.06, 0.06, 0.07, 'black', 0, H - 0.17, -0.02);
  box(g, 0.13, 0.22, 0.09, 'white', 0.05, H - 0.38, 0.05);
  cyl(g, 0.018, 0.12, 'white', 0.02, H - 0.48, 0.07);
  cyl(g, 0.018, 0.12, 'white', 0.08, H - 0.48, 0.07);
  if (blackout) {
    // cardboard-and-wood blackout on the back and sides (#166)
    box(g, W + 0.02, H, 0.01, 'cardboard', 0, 0, -D / 2 - 0.01);
    box(g, 0.01, H, D + 0.02, 'cardboard', -W / 2 - 0.01, 0, 0);
  }
  return g;
}

// CubXL: Genmitsu PROVerXL 4030 V2 frame, 740 x 605 x 488 mm, clear slotted deck, tool plate.
export function cubxl({ ctrl = -1 } = {}) {
  const g = new THREE.Group();
  const W = 0.74, D = 0.605, H = 0.488, ex = 0.04;
  for (const sx of [-1, 1]) {
    box(g, ex, 2 * ex, D - 0.03, 'grey', sx * (W / 2 - 0.07), 0.03, 0);
    for (const sz of [-1, 1]) box(g, 0.09, 0.13, 0.015, 'bluePlate', sx * (W / 2 - 0.07), 0, sz * (D / 2 - 0.0075));
  }
  for (const sz of [-1, 1]) box(g, W - 0.14, 0.04, 0.04, 'grey', 0, 0.01, sz * (D / 2 - 0.035));
  box(g, W - 0.2, 0.01, D - 0.11, 'acrylic', 0, 0.07, 0);
  const gz = -0.03;
  for (const sx of [-1, 1]) box(g, 0.024, H - 0.04, 0.12, 'bluePlate', sx * (W / 2 - 0.045), 0.03, gz);
  box(g, W - 0.06, 0.09, 0.08, 'grey', 0, H - 0.15, gz + 0.03);
  box(g, 0.12, 0.27, 0.03, 'steel', 0.0, H - 0.26, gz - 0.025);
  box(g, 0.22, 0.29, 0.015, 'black', 0.0, H - 0.33, gz - 0.048);
  cyl(g, 0.034, 0.17, 'black', -0.05, 0.17, gz - 0.08);
  cyl(g, 0.04, 0.15, 'grey', 0.055, 0.19, gz - 0.08);
  for (let i = 0; i < 6; i++) { cyl(g, 0.014, 0.055, 'glass', -0.06 + i * 0.032, 0.08, -0.17); cyl(g, 0.0125, 0.014, 'black', -0.06 + i * 0.032, 0.135, -0.17); }
  box(g, 0.128, 0.06, 0.085, 'black', 0.15, 0.08, 0.12);
  box(g, 0.26, 0.09, 0.2, 'black', ctrl * (W / 2 + 0.17), 0, -D / 2 + 0.13, 0.008);
  cyl(g, 0.02, 0.02, 'red', ctrl * (W / 2 + 0.11), 0.09, -D / 2 + 0.09);
  return g;
}

export function potentiostat() {
  const g = new THREE.Group();
  box(g, 0.25, 0.1, 0.3, 'beige', 0, 0, 0, 0.008);
  box(g, 0.1, 0.03, 0.002, 'screen', -0.05, 0.05, 0.151);
  for (let i = 0; i < 3; i++) cyl(g, 0.008, 0.012, 'red', 0.04 + i * 0.03, 0.05, 0.152).rotation.x = Math.PI / 2;
  return g;
}

// ---------------------------------------------------------------- robots
// AgileX PiPER (6-DOF, ~626 mm reach) on a plywood base, shown in a folded rest pose.
export function piper({ base = true, baseW = 1.2, baseD = 0.6 } = {}) {
  const g = new THREE.Group();
  if (base) box(g, baseW, 0.019, baseD, 'plywood');
  const y0 = base ? 0.019 : 0;
  const bx = 0, bz = 0;
  cyl(g, 0.065, 0.12, 'black', bx, y0, bz, 28);
  cyl(g, 0.055, 0.1, 'steel', bx, y0 + 0.12, bz, 28);
  const j2 = [bx, y0 + 0.24, bz];
  const j3 = [bx + 0.02, y0 + 0.24 + 0.285, bz + 0.02];
  const j5 = [bx + 0.24, y0 + 0.24 + 0.33, bz + 0.05];
  const tip = [bx + 0.32, y0 + 0.24 + 0.24, bz + 0.07];
  bar(g, j2, j3, 0.04, 'steel', 16);
  bar(g, j3, j5, 0.033, 'steel', 16);
  bar(g, j5, tip, 0.028, 'black', 14);
  for (const p of [j2, j3, j5]) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.05, 18, 12), mat('black')); s.position.set(...p); s.castShadow = true; g.add(s); }
  const grip = new THREE.Group();
  box(grip, 0.07, 0.06, 0.05, 'black', 0, -0.03, 0);
  box(grip, 0.012, 0.06, 0.02, 'steel', -0.025, -0.09, 0);
  box(grip, 0.012, 0.06, 0.02, 'steel', 0.025, -0.09, 0);
  grip.position.set(...tip);
  g.add(grip);
  return g;
}

// ---------------------------------------------------------------- printers
// Bambu Lab H2D: 492 x 514 x 626 mm.
export function h2d({ ams = true } = {}) {
  const g = new THREE.Group();
  const W = 0.492, D = 0.514, H = 0.626;
  box(g, W, H, D, 'greyDark', 0, 0, 0, 0.02);
  box(g, W - 0.12, H - 0.11, 0.006, 'tinted', -0.025, 0.05, D / 2 + 0.002);
  box(g, 0.05, 0.09, 0.004, 'screen', W / 2 - 0.04, H - 0.18, D / 2 + 0.004);
  box(g, 0.35, 0.008, 0.32, 'steel', -0.02, 0.25, 0.0);
  if (ams) {
    box(g, 0.37, 0.25, 0.29, 'greyDark', 0, H, -0.05, 0.02);
    box(g, 0.33, 0.12, 0.004, 'tinted', 0, H + 0.1, 0.096);
  }
  return g;
}

export function printerStand({ w = 0.6, d = 0.6, h = 0.7, casters = true } = {}) {
  const g = new THREE.Group();
  const y0 = casters ? 0.08 : 0;
  if (casters) for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(g, 0.035, 0.08, 'black', sx * (w / 2 - 0.05), 0, sz * (d / 2 - 0.05));
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) sqbar(g, [sx * (w / 2 - 0.02), y0, sz * (d / 2 - 0.02)], [sx * (w / 2 - 0.02), h, sz * (d / 2 - 0.02)], 0.035, 'black');
  box(g, w, 0.03, d, 'black', 0, h - 0.03, 0);
  box(g, w - 0.04, 0.02, d - 0.04, 'black', 0, y0 + 0.12, 0);
  return g;
}

// Bambu Lab A1 mini: 347 x 315 x 365 mm, open frame, bed slides along y, Z column on the right.
export function a1mini({ spool = true } = {}) {
  const g = new THREE.Group();
  const W = 0.347, D = 0.315, H = 0.365;
  box(g, 0.08, 0.05, D - 0.02, 'white', -0.02, 0, 0);
  box(g, 0.075, 0.05, 0.17, 'white', 0.105, 0, -0.035);
  box(g, 0.19, 0.006, 0.19, 'steel', -0.02, 0.075, 0.0);
  box(g, 0.052, H - 0.05, 0.042, 'white', 0.105, 0.05, -0.045);
  box(g, 0.26, 0.021, 0.024, 'steel', -0.04, 0.235, -0.08);
  box(g, 0.065, 0.1, 0.052, 'white', -0.02, 0.17, -0.06);
  box(g, 0.062, 0.062, 0.062, 'white', 0.155, 0.22, -0.045);
  if (spool) {
    const sp = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.065, 28), mat('orange'));
    sp.rotation.z = Math.PI / 2; sp.position.set(0.105, H + 0.06, -0.03); sp.castShadow = true; g.add(sp);
  }
  return g;
}

// Bambu AMS lite: four spools on a T-stand beside the A1 mini (PiPER front cam, 2026-11-29).
export function amsLite({ colors = ['white', 'bluePlate', 'white', 'pink'] } = {}) {
  const g = new THREE.Group();
  box(g, 0.2, 0.012, 0.16, 'grey', 0, 0, 0);
  box(g, 0.03, 0.3, 0.03, 'grey', 0, 0.012, 0);
  box(g, 0.3, 0.03, 0.04, 'grey', 0, 0.28, 0);
  const pos = [[-0.1, 0.36, 0.02], [0.1, 0.36, 0.02], [-0.1, 0.2, 0.07], [0.1, 0.2, 0.07]];
  pos.forEach(([x, y, z], i) => {
    const sp = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.066, 28), mat(colors[i] || 'white'));
    sp.rotation.x = Math.PI / 2; sp.position.set(x, y, z); sp.castShadow = true; g.add(sp);
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.07, 12), mat('grey'));
    hub.rotation.x = Math.PI / 2; hub.position.set(x, y, z + 0.002); g.add(hub);
  });
  return g;
}

// A flat plate on four short feet: the black slotted mock-up of the CubXL deck in the PiPER cell.
export function mockDeck({ w = 0.42, d = 0.33, h = 0.06, m = 'black' } = {}) {
  const g = new THREE.Group();
  box(g, w, 0.012, d, m, 0, h - 0.012, 0);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(g, 0.018, h - 0.012, m, sx * (w / 2 - 0.04), 0, sz * (d / 2 - 0.04));
  for (let i = 0; i < 6; i++) for (let j = 0; j < 4; j++) box(g, 0.035, 0.002, 0.012, 'greyDark', -w / 2 + 0.06 + i * ((w - 0.12) / 5), h, -d / 2 + 0.06 + j * ((d - 0.12) / 3));
  return g;
}

// An open-topped cardboard carton.
export function carton({ w = 0.5, d = 0.45, h = 0.36 } = {}) {
  const g = new THREE.Group();
  const t = 0.006;
  box(g, w, t, d, 'cardboard', 0, 0, 0);
  box(g, w, h, t, 'cardboard', 0, 0, -d / 2 + t / 2); box(g, w, h, t, 'cardboard', 0, 0, d / 2 - t / 2);
  box(g, t, h, d, 'cardboard', -w / 2 + t / 2, 0, 0); box(g, t, h, d, 'cardboard', w / 2 - t / 2, 0, 0);
  return g;
}

// ---------------------------------------------------------------- powder doser
// Auger doser as its own camera shows it (Oct-Nov 2026): an A&D HR-100A balance with its round glass draft
// shield, two dark wooden uprights either side, a blue printed cross-bar with a servo at each end, and the
// auger (blue gear wheels, white hopper) on top, dosing through a black funnel. Its Pi Zero lies beside it.
export function doser() {
  const g = new THREE.Group();
  // balance: white body, dark display along the front, glass draft shield on top
  box(g, 0.21, 0.085, 0.33, 'white', 0, 0, 0.0, 0.012);
  box(g, 0.13, 0.03, 0.004, 'screen', 0, 0.035, 0.166);
  cyl(g, 0.088, 0.14, 'glass', 0, 0.085, -0.03, 28);
  cyl(g, 0.06, 0.006, 'steel', 0, 0.09, -0.03, 24);
  // uprights and the blue cross-bar with its two servos
  for (const sx of [-1, 1]) {
    box(g, 0.035, 0.42, 0.04, 'woodDesk', sx * 0.15, 0, -0.03);
    box(g, 0.06, 0.045, 0.05, 'black', sx * 0.12, 0.33, -0.03);
  }
  box(g, 0.38, 0.03, 0.07, 'bluePlate', 0, 0.3, -0.03);
  // funnel through the bar, auger and hopper on top
  cyl(g, 0.012, 0.05, 'black', 0, 0.25, -0.03, 16, 0.03);
  for (const sx of [-1, 1]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.02, 20), mat('bluePlate')); w.rotation.z = Math.PI / 2; w.position.set(sx * 0.055, 0.39, -0.03); w.castShadow = true; g.add(w); }
  box(g, 0.08, 0.06, 0.06, 'bluePlate', 0, 0.33, -0.03);
  const hop = cyl(g, 0.022, 0.11, 'white', 0, 0.37, -0.01, 16); hop.rotation.x = -0.5;
  // the doser's Pi Zero on the table beside it
  box(g, 0.065, 0.006, 0.03, 'pcb', 0.25, 0, 0.08);
  return g;
}

export function bin({ w = 0.4, d = 0.3, h = 0.25, m = 'white' } = {}) {
  const g = new THREE.Group();
  box(g, w, h, d, m, 0, 0, 0, 0.01);
  return g;
}

export function column({ s = 0.35, h = 2.9 } = {}) {
  const g = new THREE.Group();
  box(g, s, h, s, 'wall');
  return g;
}


// Built-in counter: base cabinets with a worktop; optional sink and wall cabinets above.
export function counter({ w = 1.8, d = 0.66, h = 0.91, top = 'counterBlack', base = 'woodCab', sink = false, upper = false, upperH = 0.75, upperY = 1.45, upperW = null, upperDx = 0, legs = false } = {}) {
  const g = new THREE.Group();
  if (legs) {
    for (const sx of [-1, 1]) sqbar(g, [sx * (w / 2 - 0.06), 0, -d / 2 + 0.08], [sx * (w / 2 - 0.06), h - 0.04, -d / 2 + 0.08], 0.04, 'steelDark');
  } else {
    box(g, w, 0.1, d - 0.08, 'black', 0, 0, -0.04);
    box(g, w, h - 0.14, d - 0.03, base, 0, 0.1, -0.015);
    const n = Math.max(1, Math.round(w / 0.6));
    for (let i = 1; i < n; i++) box(g, 0.006, h - 0.2, 0.004, 'black', -w / 2 + (i * w) / n, 0.13, d / 2 - 0.003);
    for (let i = 0; i < n; i++) box(g, 0.1, 0.012, 0.02, 'steel', -w / 2 + ((i + 0.5) * w) / n, h - 0.17, d / 2);
  }
  box(g, w, 0.04, d, top, 0, h - 0.04, 0);
  if (sink) {
    box(g, 0.55, 0.012, 0.4, 'steel', w / 2 - 0.45, h, 0.03);
    cyl(g, 0.014, 0.3, 'steel', w / 2 - 0.45, h, -d / 2 + 0.07);
    bar(g, [w / 2 - 0.45, h + 0.3, -d / 2 + 0.07], [w / 2 - 0.45, h + 0.3, -d / 2 + 0.24], 0.013, 'steel');
  }
  if (upper) {
    // wall cabinets: full length unless upperW is given, centred upperDx along the counter (+x = the counter's right end)
    const uw = upperW ?? w;
    box(g, uw, upperH, 0.33, base, upperDx, upperY, -d / 2 + 0.165);
    const n = Math.max(1, Math.round(uw / 0.45));
    for (let i = 1; i < n; i++) box(g, 0.006, upperH - 0.04, 0.004, 'black', upperDx - uw / 2 + (i * uw) / n, upperY + 0.02, -d / 2 + 0.333);
  }
  return g;
}

// Open wall shelves (wooden boxes with a dark frame) above a desk.
export function wallShelves({ w = 1.6, d = 0.3, h = 0.6, y = 1.2, n = 3 } = {}) {
  const g = new THREE.Group();
  box(g, w, 0.025, d, 'woodLight', 0, y, 0);
  box(g, w, 0.025, d, 'woodLight', 0, y + h - 0.025, 0);
  box(g, w, 0.025, d, 'woodLight', 0, y + h / 2, 0);
  for (let i = 0; i <= n; i++) box(g, 0.03, h, d, 'black', -w / 2 + 0.015 + (i * (w - 0.03)) / n, y, 0);
  for (let i = 0; i < n; i++) {
    const x0 = -w / 2 + ((i + 0.5) * w) / n;
    box(g, 0.12, 0.2, 0.12, 'white', x0 - 0.12, y + 0.025, 0);
    box(g, 0.18, 0.14, 0.2, 'cardboard', x0 + 0.08, y + 0.025, 0);
    box(g, 0.08, 0.18, 0.08, 'white', x0 - 0.05, y + h / 2 + 0.012, 0);
    box(g, 0.2, 0.1, 0.15, 'yellow', x0 + 0.1, y + h / 2 + 0.012, 0);
  }
  return g;
}

export function whiteboard({ w = 2.4, h = 1.2, y = 0.9 } = {}) {
  const g = new THREE.Group();
  box(g, w + 0.04, h + 0.04, 0.02, 'steel', 0, y - 0.02, 0);
  box(g, w, h, 0.024, 'boardWhite', 0, y, 0.002);
  box(g, w * 0.9, 0.03, 0.06, 'steel', 0, y - 0.03, 0.03);
  return g;
}

// Black-top bench. base: colour of legs and lower shelf; riser: a raised light-wood shelf on black posts
// along the middle (the island's, robot-arms#2 spot E).
export function labBench({ w = 1.36, d = 1.29, h = 0.91, top = 'counterBlack', base = 'greyDark', riser = false } = {}) {
  const g = new THREE.Group();
  box(g, w, 0.035, d, top, 0, h - 0.035, 0);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) sqbar(g, [sx * (w / 2 - 0.05), 0, sz * (d / 2 - 0.05)], [sx * (w / 2 - 0.05), h - 0.035, sz * (d / 2 - 0.05)], 0.05, base);
  box(g, w - 0.1, 0.02, d - 0.1, base, 0, 0.2, 0);
  if (riser) {
    box(g, w - 0.2, 0.025, 0.25, 'woodLight', 0, h + 0.36, 0);
    for (const sx of [-1, 0, 1]) box(g, 0.03, 0.36, 0.03, 'black', sx * (w / 2 - 0.15), h, 0);
  }
  return g;
}

// Pine table with X-braced legs, under the PiPER cell since about 10-23 (jss265, robot-arms PR 9 photo, 10-26).
export function pineTable({ w = 1.22, d = 1.22, h = 0.76 } = {}) {
  const g = new THREE.Group();
  const lx = w / 2 - 0.05, lz = d / 2 - 0.05;
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) sqbar(g, [sx * lx, 0, sz * lz], [sx * lx, h - 0.02, sz * lz], 0.07, 'woodLight');
  for (const sx of [-1, 1]) { bar(g, [sx * lx, 0.08, -lz], [sx * lx, h - 0.1, lz], 0.018, 'woodLight'); bar(g, [sx * lx, 0.08, lz], [sx * lx, h - 0.1, -lz], 0.018, 'woodLight'); }
  for (const sz of [-1, 1]) box(g, w - 0.1, 0.08, 0.03, 'woodLight', 0, h - 0.1, sz * lz);
  return g;
}

// The PiPER cell as built (robot-arms#38): a 48 in cube of 3/4 in white PVC with canvas
// drop-cloth walls and top, front flap rolled up. s = outside size of the frame (m).
export function pvcCell({ s = 1.278, h = 1.278, open = 'front', left = true } = {}) {
  const g = new THREE.Group();
  const r = 0.0135, a = s / 2 - r;
  const corners = [[-a, -a], [a, -a], [a, a], [-a, a]];
  for (const [x, z] of corners) bar(g, [x, 0, z], [x, h, z], r, 'pvc', 10);
  for (const y of [r, h - r]) {
    bar(g, [-a, y, -a], [a, y, -a], r, 'pvc', 10); bar(g, [-a, y, a], [a, y, a], r, 'pvc', 10);
    bar(g, [-a, y, -a], [-a, y, a], r, 'pvc', 10); bar(g, [a, y, -a], [a, y, a], r, 'pvc', 10);
  }
  const cloth = (w, hh, x, y, z, ry, rx = 0) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, hh), mat('canvas'));
    m.position.set(x, y, z); m.rotation.set(rx, ry, 0); m.renderOrder = 3; m.userData.noBounds = true; g.add(m);
  };
  cloth(2 * a, h - 0.02, 0, h / 2, -a - 0.002, 0);
  if (left) cloth(2 * a, h - 0.02, -a - 0.002, h / 2, 0, Math.PI / 2);   // left = false: that side is the room's block wall
  cloth(2 * a, h - 0.02, a + 0.002, h / 2, 0, -Math.PI / 2);
  cloth(2 * a, 2 * a, 0, h + 0.002, 0, 0, -Math.PI / 2);
  // rolled-up front flap
  bar(g, [-a, h - 0.06, a + 0.02], [a, h - 0.06, a + 0.02], 0.035, 'canvasSolid', 12);
  return g;
}

// Wall-mounted wooden desk on steel brackets (no base cabinets), optional open shelves above.
export function wallDesk({ w = 2.8, d = 0.8, h = 0.86, shelves = false, shelfY = 1.3, shelfH = 0.62, shelfW = 0, shelfDx = 0 } = {}) {
  const g = new THREE.Group();
  box(g, w, 0.04, d, 'woodDesk', 0, h - 0.04, 0);
  const n = Math.max(2, Math.round(w / 0.9));
  for (let i = 0; i < n; i++) {
    const x = -w / 2 + 0.1 + (i * (w - 0.2)) / (n - 1);
    box(g, 0.03, 0.3, 0.03, 'steelDark', x, h - 0.34, -d / 2 + 0.02);
    bar(g, [x, h - 0.32, -d / 2 + 0.03], [x, h - 0.05, -d / 2 + d * 0.6], 0.012, 'steelDark');
  }
  if (shelves) {
    const sw = shelfW || w;
    const ws = wallShelves({ w: sw, d: 0.3, h: shelfH, y: shelfY, n: Math.max(2, Math.round(sw / 0.8)) });
    ws.position.set(shelfDx, 0, -d / 2 + 0.15); g.add(ws);
  }
  return g;
}

// Roll-down pass-through shutter: slat curtain in a frame, aluminium hood on top, light-wood ledge below.
export function shutter({ w = 1.2, h = 0.9, y = 1.0, frameW = 0, hood = 0, ledge = 0 } = {}) {
  const g = new THREE.Group();
  const fw = frameW || w + 0.08;
  box(g, fw, h + 0.08, 0.03, 'steelDark', 0, y - 0.04, 0);
  for (let i = 0; i < 12; i++) box(g, w, h / 12 - 0.008, 0.02, 'white', 0, y + (i * h) / 12, 0.01);
  if (hood > 0) box(g, fw + 0.04, hood, 0.2, 'steel', 0, y + h + 0.04, 0.08);
  if (ledge > 0) box(g, fw, 0.03, ledge, 'woodLight', 0, y - 0.07, ledge / 2);
  return g;
}

export const BUILDERS = {
  pvcCell, wallDesk, shutter, standDesk, wallPipes, crate, amsLite, mockDeck, carton, extinguisher, stool, pineTable,
  counter, wallShelves, whiteboard, labBench,
  table, workbench, cabinet, shelving, sinkUnit, eyewash, chair, trash, floorMat, monitor, pcTower,
  atomizer, genericUnit, gasCylinder, vacuum, dehumidifier, airgradient, camera, pi, ot2, cubxl,
  potentiostat, piper, h2d, printerStand, a1mini, doser, bin, column,
};
