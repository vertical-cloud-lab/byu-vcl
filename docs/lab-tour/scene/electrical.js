// CB154's electrical setup, as filmed in seven shorts on 16 December 2026 (../electrical/), drawn as its own layer
// over the walk-based room (world.js):
//   electrical.html?mode=overview   three-quarter still, every panel, disconnect, transformer and receptacle labelled
//   electrical.html?mode=plan       top-down plan: the items and conduit runs, coloured by voltage
//   electrical.html?mode=tour       fly-through that stops at each item with the real frame inset; LAB.frame(t)
//   electrical.html?mode=pose&w=540&h=960   blank until LAB.pose(p) renders the room from a solved frame pose
// Data: ../electrical/inventory.json (written by ../electrical/inventory.py). Plan coordinates [x, y, h] in metres:
// x right of the Facilities plan's page-left wall, y down the page, h up. World: X = x, Y = h, Z = y (as main.js).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import * as MD from './models.js';
import { MATERIALS } from './tex.js';
import { createWorld } from './world.js';
import { ROOM, ENCLOSURE } from './lab.js';

const Q = new URLSearchParams(location.search);
const MODE = Q.get('mode') || 'overview';
const W = Number(Q.get('w') || 1920), H = Number(Q.get('h') || 1080), DEG = Math.PI / 180;
document.body.style.width = W + 'px'; document.body.style.height = H + 'px';
if (Q.get('tex') !== '0') MD.useMaterials(MATERIALS);
const svg = document.getElementById('svg');
svg.setAttribute('width', W); svg.setAttribute('height', H);
const overlay = document.getElementById('overlay');
overlay.style.width = W + 'px'; overlay.style.height = H + 'px';
const NS = 'http://www.w3.org/2000/svg';
const DATA = await (await fetch('../electrical/' + (Q.get('inv') || 'inventory.json'))).json();   // inv=: another file, for tests
const V = (p) => new THREE.Vector3(p[0], p[2], p[1]);          // plan [x, y, h] -> world

// ------------------------------------------------------------------ renderer, lights (as main.js)
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = Q.get('shadow') !== '0';
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.id = 'gl';
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(MODE === 'plan' ? 0xffffff : 0xeef1f4);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.4;
scene.add(new THREE.HemisphereLight(0xffffff, 0xb8b2a6, 1.15));
const sun = new THREE.DirectionalLight(0xffffff, 1.6);
const RC = new THREE.Vector3(ROOM.w / 2, 0, ROOM.l / 2);
sun.position.set(RC.x - 4, 12, RC.z - 6);
sun.target.position.copy(RC);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 30 });
sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02;
scene.add(sun, sun.target);
const persp = new THREE.PerspectiveCamera(40, W / H, 0.03, 200);

// ------------------------------------------------------------------ helpers
function project(p, cam) { const v = p.clone().project(cam); return { x: (v.x + 1) / 2 * W, y: (1 - v.y) / 2 * H, z: v.z }; }
function el(tag, attrs = {}, parent = svg) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  parent.appendChild(e); return e;
}
function div(cls, html, parent = overlay) { const d = document.createElement('div'); d.className = cls; d.innerHTML = html; parent.appendChild(d); return d; }
function measure(html, cls = 'lbl') { const d = div(cls, html); d.style.visibility = 'hidden'; const r = { w: d.offsetWidth, h: d.offsetHeight }; d.remove(); return r; }
const CIRCUIT = DATA.circuits;                                  // { key: { name, color } }
const colorOf = (c) => (CIRCUIT[c] || CIRCUIT.other).color;

// ------------------------------------------------------------------ the room (world.js), less the electrical stand-ins it already has
const world = await createWorld(scene, { merge: true });
const { ITEMS, FIXTURES, ENC, CLOSET, setCloset, showCloset } = world;
// removed rather than hidden: the cutaway re-shows wall fixtures (WALL_FIX in world.js) every frame
for (const x of [...ITEMS, ...FIXTURES]) if ((DATA.replaces || []).includes(x.it.name)) x.g.removeFromParent();
function updateCutaway(camPos, target = null) { world.updateCutaway(camPos); MD.enclosureCutaway(ENC, camPos, target); }

// ------------------------------------------------------------------ the electrical layer
const LAYER = new THREE.Group(); LAYER.name = 'electrical'; scene.add(LAYER);
const matCache = new Map();
function m(color, { metal = 0.3, rough = 0.55, emissive = 0 } = {}) {
  const k = `${color}|${metal}|${rough}|${emissive}`;
  if (!matCache.has(k)) {
    const c = new THREE.Color(color);
    matCache.set(k, new THREE.MeshStandardMaterial({ color: c, metalness: metal, roughness: rough, emissive: c, emissiveIntensity: emissive }));
  }
  return matCache.get(k);
}
const NORMALS = { '+x': [1, 0, 0], '-x': [-1, 0, 0], '+y': [0, 0, 1], '-y': [0, 0, -1], up: [0, 1, 0], down: [0, -1, 0] };
// a box of size [w, h, d] (d out of the surface) with its back on the surface at pos, facing n
function mounted(it, mats, size = it.size) {
  const [w, h, d] = size;
  const n = new THREE.Vector3(...NORMALS[it.n || '+y']);
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mats.body);
  body.castShadow = true; body.receiveShadow = true;
  g.add(body);
  if (mats.face) {   // a front plate a little proud of the body, in the circuit colour
    const f = new THREE.Mesh(new THREE.BoxGeometry(w * (mats.faceW || 0.62), h * (mats.faceH || 0.62), 0.006), mats.face);
    f.position.z = d / 2 + 0.003; g.add(f);
  }
  if (mats.handle) {   // a disconnect's operating handle on its right side
    const hd = new THREE.Mesh(new THREE.BoxGeometry(0.035, h * 0.34, 0.06), mats.handle);
    hd.position.set(w / 2 + 0.018, h * 0.12, 0); g.add(hd);
  }
  if (it.n === 'up' || it.n === 'down') g.rotation.x = it.n === 'up' ? -Math.PI / 2 : Math.PI / 2;
  else g.rotation.y = Math.atan2(n.x, n.z);
  g.position.copy(V(it.pos)).addScaledVector(n, d / 2);
  return g;
}
function build(it) {
  const col = colorOf(it.circuit);
  const k = it.kind;
  if (k === 'transformer') {
    const g = mounted({ ...it, n: it.n || '+y' }, { body: m('#8a9196', { metal: 0.4, rough: 0.5 }), face: m(col, { emissive: 0.25 }), faceW: 0.5, faceH: 0.18 });
    return g;
  }
  if (k === 'panel') return mounted(it, { body: m('#9aa1a6', { metal: 0.5, rough: 0.45 }), face: m(col, { emissive: 0.3 }), faceW: 0.8, faceH: 0.85 });
  if (k === 'disconnect') return mounted(it, { body: m('#7d858c', { metal: 0.5, rough: 0.45 }), face: m(col, { emissive: 0.3 }), handle: m('#1f2937'), faceW: 0.55, faceH: 0.3 });
  if (k === 'receptacle' || k === 'switch' || k === 'gfci') return mounted(it, { body: m('#b9bcbf', { metal: 0.1, rough: 0.6 }), face: m(col, { emissive: 0.45 }), faceW: 0.72, faceH: 0.72 });
  if (k === 'power_strip' || k === 'ups') return mounted(it, { body: m('#1f2328', { rough: 0.7 }), face: m(col, { emissive: 0.4 }), faceW: 0.85, faceH: 0.2 });
  if (k === 'junction_box' || k === 'light_switch') return mounted(it, { body: m('#a3a9ae', { metal: 0.5, rough: 0.45 }), face: m(col, { emissive: 0.35 }), faceW: 0.5, faceH: 0.5 });
  if (k === 'label') return mounted(it, { body: m('#f8fafc', { metal: 0, rough: 0.8 }), face: m(col, { emissive: 0.2 }), faceW: 0.9, faceH: 0.2 });
  return mounted(it, { body: m('#94a3b8'), face: m(col, { emissive: 0.3 }) });
}
function tube(run) {
  const pts = run.pts.map(V);
  const g = new THREE.Group();
  const r = (run.dia || 0.025) / 2 * (MODE === 'pose' ? 1 : 1.6);   // drawn 1.6x thicker in the overview views, so they read
  const mt = run.kind === 'cord' ? m('#16181b', { rough: 0.8 }) : run.kind === 'flex' ? m(colorOf(run.circuit), { metal: 0.5, rough: 0.4, emissive: 0.2 })
    : m(colorOf(run.circuit), { metal: 0.6, rough: 0.35, emissive: 0.25 });
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1], len = a.distanceTo(b);
    if (len < 1e-4) continue;
    const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 12), mt);
    c.position.copy(a).add(b).multiplyScalar(0.5);
    c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
    c.castShadow = true; g.add(c);
    const j = new THREE.Mesh(new THREE.SphereGeometry(r * 1.05, 12, 8), mt); j.position.copy(b); g.add(j);
  }
  return g;
}
const OBJ = new Map();
for (const it of DATA.items) {
  const g = build(it); g.userData.it = it; LAYER.add(g);
  const box = new THREE.Box3().setFromObject(g);
  OBJ.set(it.id, { it, g, box, center: box.getCenter(new THREE.Vector3()) });
}
for (const run of DATA.runs) { const g = tube(run); g.userData.run = run; LAYER.add(g); OBJ.set(run.id, { it: run, g, box: new THREE.Box3().setFromObject(g) }); }
const anchorOf = (id) => { const o = OBJ.get(id); return o.it.pts ? V(o.it.pts[Math.floor(o.it.pts.length / 2)]) : o.center.clone(); };

// ------------------------------------------------------------------ callouts (as main.js)
function callouts(items, { xL, xR, top: top0 = 140, bottom: bottom0 = H - 80, gap = 10, limits = {} }) {
  const cols = { L: [], R: [] };
  for (const it of items) cols[it.side].push(it);
  for (const [side, list] of Object.entries(cols)) {
    const [top, bottom] = limits[side] || [top0, bottom0];   // per-side column limits, e.g. to keep clear of the legend
    list.sort((p, q) => p.ay - q.ay);
    for (const it of list) { const mm = measure(it.html); it.w = mm.w; it.h = mm.h; it.y = it.ay - mm.h / 2; }
    for (let i = 0; i < list.length; i++) list[i].y = Math.max(list[i].y, i ? list[i - 1].y + list[i - 1].h + gap : top);
    for (let i = list.length - 1; i >= 0; i--) list[i].y = Math.min(list[i].y, i < list.length - 1 ? list[i + 1].y - list[i].h - gap : bottom - list[i].h);
    for (let i = 0; i < list.length; i++) list[i].y = Math.max(list[i].y, i ? list[i - 1].y + list[i - 1].h + gap : top);
    for (const it of list) {
      const x = side === 'L' ? xL - it.w : xR;
      const d = div('lbl' + (it.est ? ' est' : ''), it.html);
      d.style.left = x + 'px'; d.style.top = it.y + 'px'; d.style.setProperty('--c', it.color);
      const ex = side === 'L' ? xL : xR, ey = it.y + it.h / 2;
      const elbow = side === 'L' ? Math.min(it.ax - 16, ex + 34) : Math.max(it.ax + 16, ex - 34);
      const pts = `${ex},${ey} ${elbow},${ey} ${it.ax},${it.ay}`;
      el('polyline', { points: pts, fill: 'none', stroke: '#ffffff', 'stroke-width': 6, 'stroke-linejoin': 'round', opacity: 0.9 });
      el('polyline', { points: pts, fill: 'none', stroke: it.color, 'stroke-width': 3, 'stroke-linejoin': 'round' });
      el('circle', { cx: it.ax, cy: it.ay, r: 7, fill: it.color, stroke: '#fff', 'stroke-width': 3 });
    }
  }
}
const labelHTML = (it) => `<span class="n">${it.num}</span>${it.est ? '≈ ' : ''}${it.label || it.name}`;
DATA.items.filter((it) => it.callout).forEach((it, i) => { it.num = i + 1; });
function legend(x, y, keys) {
  const g = el('g', { transform: `translate(${x},${y})` });
  el('rect', { x: -14, y: -16, width: 470, height: keys.length * 40 + 6, rx: 12, fill: 'rgba(255,255,255,0.86)' }, g);
  keys.forEach((k, i) => {
    el('rect', { x: 0, y: i * 40, width: 44, height: 14, rx: 7, fill: colorOf(k) }, g);
    const t = el('text', { x: 58, y: i * 40 + 8, 'font-size': 28, 'font-weight': 600, fill: '#1f2937', 'dominant-baseline': 'middle' }, g);
    t.textContent = CIRCUIT[k].name;
  });
}
const usedCircuits = () => Object.keys(CIRCUIT).filter((k) => DATA.items.some((it) => it.circuit === k) || DATA.runs.some((r) => r.circuit === k));

// ------------------------------------------------------------------ overview
function camAt(cam, pos, at, fov) { cam.fov = fov; cam.aspect = W / H; cam.updateProjectionMatrix(); cam.position.copy(pos); cam.up.set(0, 1, 0); cam.lookAt(at); }
function renderOverview() {
  const o = DATA.views.overview;
  camAt(persp, V(o.cam), V(o.at), o.fov);
  updateCutaway(persp.position, V(o.at));
  setCloset(1);
  renderer.render(scene, persp);
  div('title', DATA.text.title); div('subtitle', DATA.text.subtitle);
  const items = DATA.items.filter((it) => it.callout).map((it) => {
    const p = project(anchorOf(it.id), persp);
    return { html: labelHTML(it), ax: p.x, ay: p.y, est: it.est, color: colorOf(it.circuit), side: it.side || (p.x < W / 2 ? 'L' : 'R') };
  });
  callouts(items, { xL: o.xL, xR: o.xR, top: 150, bottom: H - 90, limits: o.limits || {} });
  const lg = o.legend || [40, H - 70 - 40 * usedCircuits().length];
  legend(lg[0], lg[1], usedCircuits());
  div('foot', DATA.text.overviewFoot);
}

// ------------------------------------------------------------------ plan
function renderPlan() {
  const P = DATA.views.plan;
  const ortho = new THREE.OrthographicCamera(-P.span * W / H / 2, P.span * W / H / 2, P.span / 2, -P.span / 2, 0.1, 100);
  ortho.position.set(P.cx, 30, P.cz); ortho.up.set(0, 0, -1); ortho.lookAt(P.cx, 0, P.cz); ortho.updateProjectionMatrix();
  updateCutaway(ortho.position);
  setCloset(0); showCloset(true);
  sun.position.set(RC.x - 0.6, 16, RC.z - 1.0); sun.intensity = 1.2;
  LAYER.visible = false;                      // the plan draws the layer as symbols instead
  document.body.classList.add('plan');        // smaller callouts: the room fills more of the width here
  // fade the room so the symbols read: a white veil over the render
  renderer.render(scene, ortho);
  el('rect', { x: 0, y: 0, width: W, height: H, fill: '#ffffff', opacity: 0.55 });
  const px = (p) => project(V(p), ortho);
  if (ENCLOSURE) {
    const pts = ENCLOSURE.outline.map(([x, y]) => { const q = px([x, y, 0]); return `${q.x},${q.y}`; }).join(' ');
    el('polygon', { points: pts, fill: 'none', stroke: '#1d4ed8', 'stroke-width': 3, 'stroke-dasharray': '4 6' });
  }
  for (const run of DATA.runs) {
    const pts = run.pts.map((p) => { const q = px(p); return `${q.x},${q.y}`; }).join(' ');
    el('polyline', { points: pts, fill: 'none', stroke: '#fff', 'stroke-width': run.kind === 'cord' ? 6 : 10, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', opacity: 0.9 });
    el('polyline', { points: pts, fill: 'none', stroke: run.kind === 'cord' ? '#111827' : colorOf(run.circuit), 'stroke-width': run.kind === 'cord' ? 3 : 5,
      'stroke-dasharray': run.est ? '10 7' : 'none', 'stroke-linejoin': 'round', 'stroke-linecap': 'round' });
  }
  const SYM = { panel: 'rect', disconnect: 'rect', transformer: 'rect', receptacle: 'circle', gfci: 'circle', switch: 'diamond', light_switch: 'diamond', junction_box: 'square', power_strip: 'rect', ups: 'rect', label: 'square' };
  const marks = [];
  for (const it of DATA.items) {
    const q = px(it.pos), c = colorOf(it.circuit), s = SYM[it.kind] || 'square';
    const dash = it.est ? '5 4' : 'none';
    if (s === 'circle') el('circle', { cx: q.x, cy: q.y, r: 11, fill: c, stroke: '#fff', 'stroke-width': 3, 'stroke-dasharray': dash });
    else if (s === 'diamond') el('polygon', { points: `${q.x},${q.y - 12} ${q.x + 12},${q.y} ${q.x},${q.y + 12} ${q.x - 12},${q.y}`, fill: c, stroke: '#fff', 'stroke-width': 3 });
    else { const sz = it.kind === 'transformer' ? 30 : it.kind === 'square' ? 16 : 22; el('rect', { x: q.x - sz / 2, y: q.y - sz / 2, width: sz, height: sz, rx: 3, fill: c, stroke: '#fff', 'stroke-width': 3, 'stroke-dasharray': dash }); }
    marks.push({ it, q });
  }
  const roomL = px([0, 0, 0]).x, roomR = px([ROOM.w, 0, 0]).x;
  const items = marks.filter((o) => o.it.callout).map((o) => ({ html: labelHTML(o.it), ax: o.q.x, ay: o.q.y, est: o.it.est, color: colorOf(o.it.circuit), side: o.it.planSide || (o.it.pos[0] < ROOM.w * 0.5 ? 'L' : 'R') }));
  callouts(items, { xL: roomL - 36, xR: roomR + 36, top: 130, bottom: H - 60, limits: P.limits || {} });
  legend(P.legend[0], P.legend[1], usedCircuits());
  div('title', DATA.text.planTitle); div('subtitle', DATA.text.planSubtitle); div('foot', DATA.text.planFoot);
}

// ------------------------------------------------------------------ fly-through
const STOPS = (DATA.stops || []).map((s) => ({ ...s, pos: V(s.cam), target: V(s.at), fov: s.fov || 50 }));
const T = DATA.views.tourTiming || { intro: 3, move: 2.2, hold: 3.6, outMove: 2.4, outHold: 2 };
const OV = { pos: V(DATA.views.overview.cam), target: V(DATA.views.overview.at), fov: DATA.views.overview.fov };
const SEG = [];
(() => {
  let t = 0, prev = OV;
  SEG.push({ t0: t, t1: t + T.intro, from: OV, to: OV, hold: true, intro: true }); t += T.intro;
  STOPS.forEach((k, i) => {
    SEG.push({ t0: t, t1: t + T.move, from: prev, to: k, move: true, stop: i }); t += T.move;
    SEG.push({ t0: t, t1: t + (k.hold || T.hold), from: k, to: k, hold: true, stop: i }); t += k.hold || T.hold;
    prev = k;
  });
  SEG.push({ t0: t, t1: t + T.outMove, from: prev, to: OV, move: true, outro: true }); t += T.outMove;
  SEG.push({ t0: t, t1: t + T.outHold, from: OV, to: OV, hold: true, outro: true }); t += T.outHold;
})();
const DURATION = SEG.length ? SEG[SEG.length - 1].t1 : 0;
const ease = (u) => u * u * u * (u * (u * 6 - 15) + 10);
const IMG = new Map();
async function preload() {
  for (const s of STOPS) if (s.frame && !IMG.has(s.frame)) {
    const im = new Image(); im.src = '../electrical/' + s.frame; await im.decode(); IMG.set(s.frame, im);
  }
}
function miniMap(camPos, camTarget, ids) {
  const sz = 300, pad = 12, sx = (sz - 2 * pad) / ROOM.w, hgt = ROOM.l * sx + 2 * pad;
  const g = el('g', { transform: `translate(${W - sz - 26},${26})` });
  el('rect', { x: 0, y: 0, width: sz, height: hgt, rx: 12, fill: 'rgba(255,255,255,0.92)', stroke: '#334155', 'stroke-width': 2 }, g);
  const P = (x, y) => [pad + x * sx, pad + y * sx];
  el('polygon', { points: ROOM.outline.map(([x, y]) => P(x, y).join(',')).join(' '), fill: '#f1efe9', stroke: '#334155', 'stroke-width': 3 }, g);
  if (ENCLOSURE) el('polygon', { points: ENCLOSURE.outline.map(([x, y]) => P(x, y).join(',')).join(' '), fill: 'rgba(37,99,235,0.08)', stroke: '#1d4ed8', 'stroke-width': 2, 'stroke-dasharray': '3 4' }, g);
  for (const run of DATA.runs) if (run.kind !== 'cord') el('polyline', { points: run.pts.map((p) => P(p[0], p[1]).join(',')).join(' '), fill: 'none', stroke: colorOf(run.circuit), 'stroke-width': 2, opacity: 0.8 }, g);
  for (const it of DATA.items) { const [x, y] = P(it.pos[0], it.pos[1]); const on = ids.includes(it.id); el('circle', { cx: x, cy: y, r: on ? 6 : 3.5, fill: on ? colorOf(it.circuit) : '#64748b', stroke: on ? '#fff' : 'none', 'stroke-width': 2 }, g); }
  const [cx, cy] = P(camPos.x, camPos.z), [tx, ty] = P(camTarget.x, camTarget.z), a = Math.atan2(ty - cy, tx - cx), fl = 30, hf = 0.42;
  el('polygon', { points: `${cx},${cy} ${cx + fl * Math.cos(a - hf)},${cy + fl * Math.sin(a - hf)} ${cx + fl * Math.cos(a + hf)},${cy + fl * Math.sin(a + hf)}`, fill: 'rgba(234,88,12,0.35)', stroke: '#ea580c', 'stroke-width': 2 }, g);
  el('circle', { cx, cy, r: 6, fill: '#ea580c', stroke: '#fff', 'stroke-width': 2 }, g);
}
function frame(t) {
  svg.innerHTML = '';
  for (const n of [...overlay.querySelectorAll('div,img')]) n.remove();
  t = Math.min(Math.max(t, 0), DURATION - 1e-6);
  const seg = SEG.find((s) => t >= s.t0 && t < s.t1) || SEG[SEG.length - 1];
  const u = (t - seg.t0) / (seg.t1 - seg.t0);
  let pos, target, fov;
  if (seg.move) {
    const e = ease(u);
    pos = seg.from.pos.clone().lerp(seg.to.pos, e); target = seg.from.target.clone().lerp(seg.to.target, e);
    pos.y += (T.lift || 0.6) * Math.sin(Math.PI * e) * Math.min(1, seg.from.pos.distanceTo(seg.to.pos) / 4);
    fov = seg.from.fov + (seg.to.fov - seg.from.fov) * e;
  } else {
    pos = seg.from.pos.clone(); target = seg.from.target.clone(); fov = seg.from.fov;
    if (!seg.intro && !seg.outro) pos.lerp(target, 0.05 * (u - 0.5));
  }
  camAt(persp, pos, target, fov);
  updateCutaway(pos, target);
  const closetU = Math.min(1, Math.max(0, (t - T.intro) / 1.6));
  setCloset(closetU * closetU * (3 - 2 * closetU));
  renderer.render(scene, persp);
  let cur = null, alpha = 0;
  if (seg.stop !== undefined) { cur = STOPS[seg.stop]; alpha = seg.hold ? Math.min(1, u / 0.08, (1 - u) / 0.08) : Math.max(0, (u - 0.6) / 0.4); }
  miniMap(pos, target, cur ? cur.items : []);
  if (cur && alpha > 0) {
    // pins on the stop's items
    for (const id of cur.items) {
      const o = OBJ.get(id); if (!o) continue;
      const p = project(anchorOf(id), persp);
      if (p.z >= 1 || p.x < 20 || p.x > W - 20 || p.y < 20 || p.y > H - 20) continue;
      el('circle', { cx: p.x, cy: p.y, r: 18, fill: 'none', stroke: '#fff', 'stroke-width': 7, opacity: alpha });
      el('circle', { cx: p.x, cy: p.y, r: 18, fill: 'none', stroke: colorOf(o.it.circuit), 'stroke-width': 4, opacity: alpha });
    }
    if (cur.frame && IMG.has(cur.frame)) {   // the real frame, inset at the left
      const im = IMG.get(cur.frame), ih = 560, iw = Math.round(ih * im.naturalWidth / im.naturalHeight);
      const d = document.createElement('img'); d.src = im.src; d.className = 'inset';
      Object.assign(d.style, { left: '34px', top: '120px', width: iw + 'px', height: ih + 'px', opacity: alpha });
      overlay.appendChild(d);
      const c = div('insetcap', cur.frameCap || ''); Object.assign(c.style, { left: '34px', top: 120 + ih + 8 + 'px', width: iw + 'px', opacity: alpha });
    }
    const c = div('', `<div class="cname"><span class="idx">${STOPS.indexOf(cur) + 1} / ${STOPS.length}</span>${cur.title}${cur.est ? '<span class="est">≈ position estimated</span>' : ''}</div><div class="cline">${cur.caption}</div>`);
    c.id = 'caption'; c.style.opacity = alpha;
  }
  if (seg.intro || seg.outro) {
    const a = seg.intro ? Math.min(1, (1 - u) / 0.25) : (seg.hold ? Math.min(1, u / 0.3) : 0);
    if (a > 0) { const d = div('', `<div class="t1">${DATA.text.tourTitle}</div><div class="t2">${seg.intro ? DATA.text.tourIntro : DATA.text.tourOutro}</div>`); d.id = 'tourtitle'; d.style.opacity = a; }
  }
  return { t, duration: DURATION };
}

// ------------------------------------------------------------------ a solved frame's pose (OpenCV world-to-camera R, as populate.js)
function pose({ pos, R, fovY }, { layer = true } = {}) {
  svg.innerHTML = '';
  const mtx = new THREE.Matrix4().makeBasis(new THREE.Vector3(...R[0]), new THREE.Vector3(...R[1]).negate(), new THREE.Vector3(...R[2]).negate());
  persp.position.set(...pos); persp.quaternion.setFromRotationMatrix(mtx);
  persp.fov = fovY; persp.aspect = W / H; persp.near = 0.03; persp.updateProjectionMatrix();
  for (const w of world.WALLS) { w.full.visible = true; w.curb.visible = false; }   // inside the room every wall stands
  MD.enclosureCutaway(ENC, new THREE.Vector3(2.6, 1.5, 1.57));                    // ... and the enclosure too (camera "inside")
  showCloset(false);
  LAYER.visible = layer;
  renderer.render(scene, persp);
}

// ------------------------------------------------------------------ entry
window.LAB = { frame, pose, duration: DURATION, mode: MODE, size: { width: W, height: H } };
if (MODE === 'overview') renderOverview();
else if (MODE === 'plan') renderPlan();
else if (MODE === 'tour') { await preload(); frame(Number(Q.get('t') || 0)); }
window.LAB.ready = true;
window.READY = true;
