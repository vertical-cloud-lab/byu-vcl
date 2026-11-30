// CB154 lab tour: builds the room from lab.js and renders one of three views.
//   index.html?mode=overview   three-quarter still with every station labelled
//   index.html?mode=plan       top-down floor plan
//   index.html?mode=tour       fly-through; render.mjs calls LAB.frame(t) for each frame
//   index.html?mode=capture    two-phone capture walkthrough (capture.js), same LAB.frame(t)
// Plan coordinates (lab.js) are metres: x to the right of the Facilities plan's page, y down the
// page, origin at the inside corner of the page-top and page-left walls. World: X = x, Z = y, Y up.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import * as MD from './models.js';
import { META, ROOM, ENCLOSURE, STATIONS, PROPS, TOUR, AREAS } from './lab.js';

const W = 1920, H = 1080, DEG = Math.PI / 180;
const MODE = new URLSearchParams(location.search).get('mode') || 'overview';
const FACING = { down: 0, right: Math.PI / 2, up: Math.PI, left: -Math.PI / 2 };
const svg = document.getElementById('svg');
const overlay = document.getElementById('overlay');
const NS = 'http://www.w3.org/2000/svg';

// ------------------------------------------------------------------ renderer + scene
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = true;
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
scene.environmentIntensity = 0.35;
scene.add(new THREE.HemisphereLight(0xffffff, 0xb8b2a6, 1.1));
const sun = new THREE.DirectionalLight(0xffffff, 1.7);
const RC = new THREE.Vector3(ROOM.w / 2, 0, ROOM.l / 2);
sun.position.set(RC.x - 4, 12, RC.z - 6);
sun.target.position.copy(RC);
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
const sc = sun.shadow.camera;
sc.left = -8; sc.right = 8; sc.top = 8; sc.bottom = -8; sc.near = 1; sc.far = 30;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.02;
scene.add(sun, sun.target);

// ------------------------------------------------------------------ helpers
const v2 = (x, y) => new THREE.Vector2(x, y);
function bounds(obj) {
  const b = new THREE.Box3();
  obj.updateMatrixWorld(true);
  obj.traverse((o) => {
    if (o.isMesh && !o.userData.noBounds && o.material !== MD.mat('cone')) {
      o.geometry.computeBoundingBox();
      b.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld));
    }
  });
  return b;
}
function project(p, cam) {
  const v = p.clone().project(cam);
  return { x: (v.x + 1) / 2 * W, y: (1 - v.y) / 2 * H, z: v.z };
}
function el(tag, attrs = {}, parent = svg) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  parent.appendChild(e);
  return e;
}
function div(cls, html, parent = overlay) {
  const d = document.createElement('div');
  d.className = cls; d.innerHTML = html; parent.appendChild(d);
  return d;
}
const areaColor = (a) => (AREAS[a] || AREAS.infra).color;

// ------------------------------------------------------------------ room shell
const WALLS = [];  // {group, curb, a, n}
function wallMats() {
  return [MD.mat('wall'), MD.mat('wall'), MD.mat('wallTop'), MD.mat('wall'), MD.mat('wall'), MD.mat('wall')];
}
function slab(group, a, dir, n, s0, s1, t, y0, y1, mats) {
  const len = s1 - s0;
  if (len <= 0.001 || y1 - y0 <= 0.001) return;
  const m = new THREE.Mesh(new THREE.BoxGeometry(len, y1 - y0, t), mats);
  const cx = a.x + dir.x * (s0 + len / 2) + n.x * t / 2;
  const cz = a.y + dir.y * (s0 + len / 2) + n.y * t / 2;
  m.position.set(cx, (y0 + y1) / 2, cz);
  m.rotation.y = Math.atan2(-dir.y, dir.x);
  m.castShadow = true; m.receiveShadow = true;
  group.add(m);
}
function buildWall(w) {
  const a = v2(...w.a), b = v2(...w.b), n = v2(...w.n);
  const len = a.distanceTo(b), dir = b.clone().sub(a).normalize();
  const t = w.t ?? ROOM.wallT, h = w.h ?? ROOM.h;
  const full = new THREE.Group(), curb = new THREE.Group();
  const ops = (w.openings || []).slice().sort((p, q) => p.from - q.from);
  let s = 0;
  for (const o of ops) {
    slab(full, a, dir, n, s, o.from, t, 0, h, wallMats());
    slab(curb, a, dir, n, s, o.from, t, 0, ROOM.curb, wallMats());
    if (o.kind !== 'gap') {
      const dh = o.h ?? 2.13;
      slab(full, a, dir, n, o.from, o.to, t, dh, h, wallMats());            // lintel
      slab(full, a, dir, n, o.from + 0.03, o.to - 0.03, 0.045, 0, dh - 0.02, [MD.mat('door'), MD.mat('door'), MD.mat('door'), MD.mat('door'), MD.mat('door'), MD.mat('door')]);
    }
    s = o.to;
  }
  slab(full, a, dir, n, s, len, t, 0, h, wallMats());
  slab(curb, a, dir, n, s, len, t, 0, ROOM.curb, wallMats());
  scene.add(full, curb);
  curb.visible = false;
  WALLS.push({ full, curb, a, n, cut: w.cut !== false, closet: !!w.closet });
}

function buildRoom() {
  // floor (slightly larger than the room so the walls stand on it)
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(ROOM.w + 2 * ROOM.wallT, ROOM.l + 2 * ROOM.wallT), MD.mat('floor'));
  fl.rotation.x = -Math.PI / 2;
  fl.position.set(ROOM.w / 2, 0, ROOM.l / 2);
  fl.receiveShadow = true;
  scene.add(fl);
  // a faint 1 ft grid on the floor, for scale
  if (MODE !== 'tour' && MODE !== 'capture') {
    const pts = [], ft = 0.3048;
    for (let x = 0; x <= ROOM.w + 1e-6; x += ft) pts.push(x, 0.002, 0, x, 0.002, ROOM.l);
    for (let z = 0; z <= ROOM.l + 1e-6; z += ft) pts.push(0, 0.002, z, ROOM.w, 0.002, z);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
    scene.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0xc4bfb5, transparent: true, opacity: 0.55 })));
  }
  for (const w of ROOM.walls) buildWall(w);
  for (const p of ROOM.pilasters || []) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(p.x1 - p.x0, ROOM.h, p.y1 - p.y0), wallMats());
    m.position.set((p.x0 + p.x1) / 2, ROOM.h / 2, (p.y0 + p.y1) / 2); m.castShadow = true; m.receiveShadow = true;
    scene.add(m); WALLS.push({ full: m, curb: new THREE.Group(), a: v2(p.x0, p.y0), n: v2(0, 0), cut: false });
  }
  for (const c of ROOM.columns || []) {
    const g = MD.column({ s: c.s, h: ROOM.h });
    g.position.set(c.x, 0, c.y); scene.add(g);
  }
  // spaces that are not part of the lab (the closet) get a flat grey roof so they read as "not ours"
  for (const r of ROOM.blocked || []) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(r.x1 - r.x0, 0.02, r.y1 - r.y0), MD.mat('wallTop'));
    m.position.set((r.x0 + r.x1) / 2, ROOM.curb + 0.01, (r.y0 + r.y1) / 2);   // capped at curb height, with its walls cut down, so it hides nothing
    m.userData.blocked = true;
    scene.add(m);
    r.mesh = m;
  }
}

// ------------------------------------------------------------------ atomizer enclosure
const ENC_PANELS = [];
function buildEnclosure() {
  if (!ENCLOSURE) return;
  const E = ENCLOSURE, h = E.h;
  for (const s of E.sides) {
    if (s.kind === 'wall') continue;
    const a = v2(...s.a), b = v2(...s.b), len = a.distanceTo(b), dir = b.clone().sub(a).normalize();
    const g = new THREE.Group();
    const ang = Math.atan2(-dir.y, dir.x);
    const put = (mesh, sAlong, y) => {
      mesh.position.set(a.x + dir.x * sAlong, y, a.y + dir.y * sAlong);
      mesh.rotation.y = ang; g.add(mesh); return mesh;
    };
    const ops = (s.openings || []).slice().sort((p, q) => p.from - q.from);
    let cur = 0;
    const panel = (s0, s1, y0 = 0, y1 = h) => {
      if (s1 - s0 < 0.01) return;
      const m = new THREE.Mesh(new THREE.BoxGeometry(s1 - s0, y1 - y0, 0.02), MD.mat('panel'));
      m.renderOrder = 3; m.userData.noBounds = true;
      put(m, (s0 + s1) / 2, (y0 + y1) / 2);
    };
    for (const o of ops) { panel(cur, o.from); cur = o.to; }
    panel(cur, len);
    // frame: posts every ~1.2 m and a top rail, drawn opaque so the outline reads
    const nPost = Math.max(1, Math.round(len / 1.2));
    for (let i = 0; i <= nPost; i++) {
      const p = new THREE.Mesh(new THREE.BoxGeometry(0.04, h, 0.04), MD.mat('panelEdge'));
      p.castShadow = true; put(p, (i * len) / nPost, h / 2);
    }
    const rail = new THREE.Mesh(new THREE.BoxGeometry(len, 0.05, 0.05), MD.mat('panelEdge'));
    put(rail, len / 2, h - 0.025);
    // strip-curtain doorways
    for (const o of ops) {
      if (o.kind !== 'strip') continue;
      const c = MD.stripCurtain(o.to - o.from, o.h ?? h);
      c.position.set(a.x + dir.x * (o.from + o.to) / 2, 0, a.y + dir.y * (o.from + o.to) / 2);
      c.rotation.y = ang; g.add(c);
      if ((o.h ?? h) < h) panel(o.from, o.to, o.h, h);
    }
    scene.add(g);
    ENC_PANELS.push({ g, a, n: v2(...s.n) });
  }
  if (E.roof) {
    const [x0, y0] = E.outline[0], [x1, y1] = E.outline[2];
    const g = new THREE.Group();
    const beam = (len, x, z, ry) => { const m = new THREE.Mesh(new THREE.BoxGeometry(len, 0.06, 0.06), MD.mat('panelEdge')); m.position.set(x, h - 0.03, z); m.rotation.y = ry; m.castShadow = true; g.add(m); };
    beam(x1 - x0, (x0 + x1) / 2, y0 + 0.03, 0); beam(x1 - x0, (x0 + x1) / 2, y1, 0);
    beam(y1 - y0, x0 + 0.03, (y0 + y1) / 2, Math.PI / 2); beam(y1 - y0, x1, (y0 + y1) / 2, Math.PI / 2);
    for (const f of [0.33, 0.66]) beam(y1 - y0, x0 + f * (x1 - x0), (y0 + y1) / 2, Math.PI / 2);
    const roof = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, 0.01, y1 - y0), MD.mat('roof'));
    roof.position.set((x0 + x1) / 2, h, (y0 + y1) / 2); roof.renderOrder = 6; roof.userData.noBounds = true;
    g.add(roof);
    scene.add(g);
    ENCLOSURE.roofMesh = roof;
  }
}

// ------------------------------------------------------------------ stations and props
function place(item, parent = scene) {
  const g = new THREE.Group();
  const parts = item.parts || [{ kind: item.kind, opts: item.opts }];
  for (const p of parts) {
    const m = MD.BUILDERS[p.kind](p.opts || {});
    m.position.set(p.dx || 0, p.elev || 0, p.dz || 0);
    m.rotation.y = (p.rot || 0) * DEG;
    if (p.noBounds) m.traverse((o) => { o.userData.noBounds = true; });
    g.add(m);
  }
  g.position.set(item.x, item.elev || 0, item.y);
  g.rotation.y = FACING[item.facing || 'down'] + (item.rot || 0) * DEG;
  parent.add(g);
  item.obj = g;
  return g;
}

buildRoom();
buildEnclosure();
for (const p of PROPS) place(p);
STATIONS.forEach((s, i) => {
  place(s);
  s.num = i + 1;
  const b = s.boxOverride ? new THREE.Box3(new THREE.Vector3(s.boxOverride[0], 0, s.boxOverride[1]), new THREE.Vector3(s.boxOverride[2], ENCLOSURE ? ENCLOSURE.h : 2.4, s.boxOverride[3])) : bounds(s.obj);
  s.box = b;
  const c = b.getCenter(new THREE.Vector3());
  s.center = c;
  s.anchor = s.anchorAt ? new THREE.Vector3(...s.anchorAt) : new THREE.Vector3(c.x, b.max.y + 0.04, c.z);
});

// ------------------------------------------------------------------ cutaway walls
function updateCutaway(camPos, forceAll = false) {
  const c = v2(camPos.x, camPos.z);
  for (const w of WALLS) {
    const outside = c.clone().sub(w.a).dot(w.n) > 0.01;
    const cut = w.cut && (forceAll || outside || w.closet);
    w.full.visible = !cut; w.curb.visible = cut;
  }
  for (const r of ROOM.blocked || []) r.mesh.visible = !forceAll;
}

// ------------------------------------------------------------------ callout labels
function measure(html, cls = 'lbl') {
  const d = div(cls, html); d.style.visibility = 'hidden';
  const r = { w: d.offsetWidth, h: d.offsetHeight }; d.remove();
  return r;
}
function labelHTML(s) {
  return `<span class="n">${s.num}</span>${s.est ? '≈ ' : ''}${s.label || s.name}`;
}
function balanceSides(items) {
  const free = items.filter((it) => !it.forced).sort((p, q) => p.ax - q.ax);
  const nL = Math.round(items.length / 2) - items.filter((it) => it.forced && it.side === 'L').length;
  free.forEach((it, i) => { it.side = i < nL ? 'L' : 'R'; });
  return items;
}
function callouts(items, { xL, xR, top = 140, bottom = H - 80, gap = 12, balance = true }) {
  if (balance) balanceSides(items);
  const cols = { L: [], R: [] };
  for (const it of items) cols[it.side].push(it);
  for (const [side, list] of Object.entries(cols)) {
    list.sort((p, q) => p.ay - q.ay);
    for (const it of list) { const m = measure(it.html); it.w = m.w; it.h = m.h; it.y = it.ay - m.h / 2; }
    for (let i = 0; i < list.length; i++) list[i].y = Math.max(list[i].y, i ? list[i - 1].y + list[i - 1].h + gap : top);
    for (let i = list.length - 1; i >= 0; i--) list[i].y = Math.min(list[i].y, i < list.length - 1 ? list[i + 1].y - list[i].h - gap : bottom - list[i].h);
    for (let i = 0; i < list.length; i++) list[i].y = Math.max(list[i].y, i ? list[i - 1].y + list[i - 1].h + gap : top);
    for (const it of list) {
      const x = side === 'L' ? xL - it.w : xR;
      const d = div('lbl' + (it.est ? ' est' : ''), it.html);
      d.style.left = x + 'px'; d.style.top = it.y + 'px'; d.style.setProperty('--c', it.color);
      const ex = side === 'L' ? xL : xR, ey = it.y + it.h / 2;
      const elbow = side === 'L' ? Math.min(it.ax - 20, ex + 40) : Math.max(it.ax + 20, ex - 40);
      const pts = `${ex},${ey} ${elbow},${ey} ${it.ax},${it.ay}`;
      el('polyline', { points: pts, fill: 'none', stroke: '#ffffff', 'stroke-width': 7, 'stroke-linejoin': 'round', opacity: 0.9 });
      el('polyline', { points: pts, fill: 'none', stroke: it.color, 'stroke-width': 3, 'stroke-linejoin': 'round' });
      el('circle', { cx: it.ax, cy: it.ay, r: 8, fill: it.color, stroke: '#fff', 'stroke-width': 3 });
    }
  }
}

function stationItems(cam, xMid) {
  return STATIONS.filter((s) => s.labelled !== false).map((s) => {
    const p = project(s.anchor, cam);
    return { s, html: labelHTML(s), ax: p.x, ay: p.y, est: s.est, color: areaColor(s.area), side: s.side || (p.x < xMid ? 'L' : 'R'), forced: !!s.side };
  });
}

// ------------------------------------------------------------------ views
const persp = new THREE.PerspectiveCamera(30, W / H, 0.05, 200);
function overviewCamera(cam = persp) {
  const o = META.overview;
  const t = new THREE.Vector3(...o.target);
  cam.fov = o.fov; cam.updateProjectionMatrix();
  cam.position.set(t.x + o.dist * Math.cos(o.el * DEG) * Math.sin(o.az * DEG), t.y + o.dist * Math.sin(o.el * DEG), t.z + o.dist * Math.cos(o.el * DEG) * Math.cos(o.az * DEG));
  cam.lookAt(t);
  return { pos: cam.position.clone(), target: t.clone(), fov: o.fov };
}

function legendHTML() {
  const used = [...new Set(STATIONS.map((s) => s.area))];
  return used.map((a) => `<span style="display:inline-block;width:26px;height:26px;border-radius:13px;background:${areaColor(a)};vertical-align:-3px;margin:0 10px 0 26px"></span>${AREAS[a].name}`).join('');
}

function renderOverview() {
  overviewCamera();
  updateCutaway(persp.position);
  renderer.render(scene, persp);
  div('title', META.title);
  div('subtitle', META.subtitle);
  const xs = STATIONS.map((s) => project(s.anchor, persp).x);
  const xMid = (Math.min(...xs) + Math.max(...xs)) / 2;
  callouts(stationItems(persp, xMid), { xL: META.overview.xL, xR: META.overview.xR, top: 150, bottom: H - 80 });
  div('foot', META.overviewFoot);
}

// ---- top-down plan
function renderPlan() {
  const P = META.plan;
  const ortho = new THREE.OrthographicCamera(-P.span * W / H / 2, P.span * W / H / 2, P.span / 2, -P.span / 2, 0.1, 100);
  ortho.position.set(P.cx, 30, P.cz);
  ortho.up.set(0, 0, -1);
  ortho.lookAt(P.cx, 0, P.cz);
  ortho.updateProjectionMatrix();
  updateCutaway(ortho.position, false);
  for (const r of ROOM.blocked || []) r.mesh.visible = true;
  // hide the enclosure's see-through panels' fill on the plan, keep its frame
  sun.position.set(RC.x - 0.6, 16, RC.z - 1.0);
  sun.intensity = 1.2;
  renderer.render(scene, ortho);
  const px = (x, y) => project(new THREE.Vector3(x, 0, y), ortho);
  // footprints: solid = position documented, dashed = estimated
  for (const s of STATIONS) {
    const b = s.box, a = px(b.min.x, b.min.z), c = px(b.max.x, b.max.z);
    el('rect', { x: Math.min(a.x, c.x), y: Math.min(a.y, c.y), width: Math.abs(c.x - a.x), height: Math.abs(c.y - a.y), fill: 'none',
      stroke: areaColor(s.area), 'stroke-width': 4, 'stroke-dasharray': s.est ? '12 8' : 'none', rx: 4 });
  }
  // enclosure outline
  if (ENCLOSURE) {
    const pts = ENCLOSURE.outline.map(([x, y]) => { const p = px(x, y); return `${p.x},${p.y}`; }).join(' ');
    el('polygon', { points: pts, fill: 'rgba(37,99,235,0.05)', stroke: '#1d4ed8', 'stroke-width': 3, 'stroke-dasharray': '4 6' });
  }
  // doors: swing arcs
  for (const d of ROOM.doors || []) {
    const hinge = px(...d.hinge), tipC = px(...d.closed), tipO = px(...d.open);
    const r = Math.hypot(tipC.x - hinge.x, tipC.y - hinge.y);
    el('path', { d: `M ${tipC.x} ${tipC.y} A ${r} ${r} 0 0 ${d.sweep ?? 1} ${tipO.x} ${tipO.y}`, fill: 'none', stroke: '#6b7280', 'stroke-width': 2.5 });
    el('line', { x1: hinge.x, y1: hinge.y, x2: tipO.x, y2: tipO.y, stroke: '#6b7280', 'stroke-width': 3 });
  }
  // dimension lines (interior, from the Facilities plan)
  const dim = (x1, y1, x2, y2, text, off, vertical) => {
    const a = px(x1, y1), b = px(x2, y2);
    const o = vertical ? [off, 0] : [0, off];
    const A = { x: a.x + o[0], y: a.y + o[1] }, B = { x: b.x + o[0], y: b.y + o[1] };
    el('line', { x1: A.x, y1: A.y, x2: B.x, y2: B.y, stroke: '#7f1d1d', 'stroke-width': 2.5 });
    el('line', { x1: a.x, y1: a.y, x2: A.x + Math.sign(o[0]) * 10, y2: A.y + Math.sign(o[1]) * 10, stroke: '#7f1d1d', 'stroke-width': 1.5 });
    el('line', { x1: b.x, y1: b.y, x2: B.x + Math.sign(o[0]) * 10, y2: B.y + Math.sign(o[1]) * 10, stroke: '#7f1d1d', 'stroke-width': 1.5 });
    const t = el('text', { x: (A.x + B.x) / 2 + (vertical ? Math.sign(off) * 12 : 0), y: (A.y + B.y) / 2 + (vertical ? 0 : Math.sign(off) * 14), fill: '#7f1d1d',
      'font-size': 32, 'font-weight': 700, 'text-anchor': vertical ? (off < 0 ? 'end' : 'start') : 'middle', 'dominant-baseline': vertical ? 'middle' : (off < 0 ? 'auto' : 'hanging') });
    t.textContent = text;
  };
  for (const d of P.dims) dim(...d);
  // labels as callouts in two columns
  const xs = STATIONS.map((s) => px(s.center.x, s.center.z).x);
  const items = STATIONS.filter((s) => s.labelled !== false).map((s) => {
    const p = px(s.center.x, s.center.z);
    return { s, html: labelHTML(s), ax: p.x, ay: p.y, est: s.est, color: areaColor(s.area), side: s.planSide || (s.center.x < ROOM.w * 0.5 ? 'L' : 'R') };
  });
  const roomL = px(0, 0).x, roomR = px(ROOM.w, 0).x;
  callouts(items, { xL: roomL - 60, xR: roomR + 60, top: 120, bottom: H - 70, gap: 10, balance: false });
  // room-name text in the free floor area
  for (const t of P.texts || []) {
    const p = px(t.x, t.y);
    const e = el('text', { x: p.x, y: p.y, fill: t.color || '#475569', 'font-size': t.size || 32, 'font-weight': t.weight || 700, 'text-anchor': 'middle', 'dominant-baseline': 'middle', opacity: t.opacity ?? 1 });
    e.textContent = t.text;
  }
  // north arrow (north is page-left on the Facilities plan) and a 5 ft scale bar
  const na = P.north;
  const g = el('g', { transform: `translate(${na.x},${na.y})` });
  el('circle', { cx: 0, cy: 0, r: 46, fill: '#fff', stroke: '#111827', 'stroke-width': 3 }, g);
  el('polygon', { points: '-36,0 18,-18 6,0 18,18', fill: '#111827' }, g);
  const nt = el('text', { x: 64, y: 2, 'font-size': 36, 'font-weight': 900, fill: '#111827', 'dominant-baseline': 'middle' }, g);
  nt.textContent = 'N';
  const s0 = px(0, 0), s1 = px(5 * 0.3048, 0), sbw = s1.x - s0.x;
  const sb = el('g', { transform: `translate(${P.scale.x},${P.scale.y})` });
  el('rect', { x: 0, y: 0, width: sbw / 2, height: 14, fill: '#111827' }, sb);
  el('rect', { x: sbw / 2, y: 0, width: sbw / 2, height: 14, fill: '#fff', stroke: '#111827', 'stroke-width': 2 }, sb);
  const st = el('text', { x: sbw + 14, y: 8, 'font-size': 32, 'font-weight': 700, fill: '#111827', 'dominant-baseline': 'middle' }, sb);
  st.textContent = '5 ft';
  div('title', META.planTitle);
  div('subtitle', META.planSubtitle);
  div('foot', META.planFoot);
}

// ---- fly-through
const STOPS = TOUR.stops.map((st) => {
  const s = STATIONS.find((q) => q.id === st.id);
  if (!s) throw new Error('tour stop without station: ' + st.id);
  const front = new THREE.Vector3(0, 0, 1).applyAxisAngle(new THREE.Vector3(0, 1, 0), s.obj.rotation.y);
  const dirH = front.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), (st.az || 0) * DEG);
  const size = s.box.getSize(new THREE.Vector3());
  const target = st.target ? new THREE.Vector3(...st.target) : new THREE.Vector3(s.center.x, Math.max(0.45, s.box.min.y + size.y * 0.55), s.center.z);
  const dist = st.dist || Math.min(5.5, Math.max(1.7, 1.25 + 1.35 * Math.max(size.x, size.z, size.y * 0.8)));
  const elv = (st.el ?? 24) * DEG;
  const pos = st.cam ? new THREE.Vector3(...st.cam) : target.clone().add(dirH.multiplyScalar(dist * Math.cos(elv))).add(new THREE.Vector3(0, dist * Math.sin(elv), 0));
  return { s, st, pos, target, fov: st.fov || 46 };
});

const T = TOUR.timing;
const SEG = [];
(function buildTimeline() {
  const ov = overviewCamera(new THREE.PerspectiveCamera());
  let t = 0;
  SEG.push({ t0: t, t1: t + T.intro, from: ov, to: ov, hold: true, intro: true }); t += T.intro;
  let prev = ov;
  STOPS.forEach((k, i) => {
    SEG.push({ t0: t, t1: t + T.move, from: prev, to: k, move: true, stop: i }); t += T.move;
    SEG.push({ t0: t, t1: t + T.hold, from: k, to: k, hold: true, stop: i }); t += T.hold;
    prev = k;
  });
  SEG.push({ t0: t, t1: t + T.outMove, from: prev, to: ov, move: true, outro: true }); t += T.outMove;
  SEG.push({ t0: t, t1: t + T.outHold, from: ov, to: ov, hold: true, outro: true }); t += T.outHold;
})();
const DURATION = SEG[SEG.length - 1].t1;
const ease = (u) => u * u * u * (u * (u * 6 - 15) + 10);

let ring = null;
function highlight(s, alpha) {
  if (ring) { scene.remove(ring); ring = null; }
  if (!s || alpha <= 0) return;
  const b = s.box, pad = 0.12;
  const w = b.max.x - b.min.x + 2 * pad, d = b.max.z - b.min.z + 2 * pad;
  const shape = new THREE.Shape();
  shape.moveTo(-w / 2, -d / 2); shape.lineTo(w / 2, -d / 2); shape.lineTo(w / 2, d / 2); shape.lineTo(-w / 2, d / 2); shape.closePath();
  const hole = new THREE.Path();
  const iw = w - 0.12, id = d - 0.12;
  hole.moveTo(-iw / 2, -id / 2); hole.lineTo(-iw / 2, id / 2); hole.lineTo(iw / 2, id / 2); hole.lineTo(iw / 2, -id / 2); hole.closePath();
  shape.holes.push(hole);
  ring = new THREE.Mesh(new THREE.ShapeGeometry(shape), new THREE.MeshBasicMaterial({ color: areaColor(s.area), transparent: true, opacity: 0.85 * alpha, depthWrite: false }));
  ring.rotation.x = -Math.PI / 2;
  ring.position.set((b.min.x + b.max.x) / 2, 0.006, (b.min.z + b.max.z) / 2);
  ring.renderOrder = 2;
  scene.add(ring);
}

function miniMap(camPos, camTarget, cur) {
  const sz = 330, pad = 14;
  const sx = (sz - 2 * pad) / ROOM.w, sy = sx;
  const hgt = ROOM.l * sy + 2 * pad;
  const g = el('g', { transform: `translate(${W - sz - 30},${30})` });
  el('rect', { x: 0, y: 0, width: sz, height: hgt, rx: 14, fill: 'rgba(255,255,255,0.9)', stroke: '#334155', 'stroke-width': 2 }, g);
  const P = (x, y) => [pad + x * sx, pad + y * sy];
  const outline = ROOM.outline.map(([x, y]) => P(x, y).join(',')).join(' ');
  el('polygon', { points: outline, fill: '#f1efe9', stroke: '#334155', 'stroke-width': 4 }, g);
  if (ENCLOSURE) el('polygon', { points: ENCLOSURE.outline.map(([x, y]) => P(x, y).join(',')).join(' '), fill: 'rgba(37,99,235,0.08)', stroke: '#1d4ed8', 'stroke-width': 2, 'stroke-dasharray': '3 4' }, g);
  for (const s of STATIONS) {
    const [x0, y0] = P(s.box.min.x, s.box.min.z), [x1, y1] = P(s.box.max.x, s.box.max.z);
    const on = cur && s === cur;
    el('rect', { x: x0, y: y0, width: Math.max(3, x1 - x0), height: Math.max(3, y1 - y0), fill: on ? areaColor(s.area) : '#9ca3af', opacity: on ? 1 : 0.7, rx: 2 }, g);
  }
  const [cx, cy] = P(camPos.x, camPos.z), [tx, ty] = P(camTarget.x, camTarget.z);
  const ang = Math.atan2(ty - cy, tx - cx);
  const fl = 34, half = 0.42;
  el('polygon', { points: `${cx},${cy} ${cx + fl * Math.cos(ang - half)},${cy + fl * Math.sin(ang - half)} ${cx + fl * Math.cos(ang + half)},${cy + fl * Math.sin(ang + half)}`, fill: 'rgba(234,88,12,0.35)', stroke: '#ea580c', 'stroke-width': 2 }, g);
  el('circle', { cx, cy, r: 7, fill: '#ea580c', stroke: '#fff', 'stroke-width': 2 }, g);
}

function frame(t) {
  svg.innerHTML = '';
  for (const n of [...overlay.querySelectorAll('div')]) n.remove();
  t = Math.min(Math.max(t, 0), DURATION - 1e-6);
  const seg = SEG.find((s) => t >= s.t0 && t < s.t1) || SEG[SEG.length - 1];
  const u = (t - seg.t0) / (seg.t1 - seg.t0);
  let pos, target, fov;
  if (seg.move) {
    const e = ease(u);
    pos = seg.from.pos.clone().lerp(seg.to.pos, e);
    target = seg.from.target.clone().lerp(seg.to.target, e);
    pos.y += (T.lift || 0) * Math.sin(Math.PI * e);
    fov = seg.from.fov + (seg.to.fov - seg.from.fov) * e;
  } else {
    pos = seg.from.pos.clone(); target = seg.from.target.clone(); fov = seg.from.fov;
    // slow drift while holding, so the frame never freezes
    const drift = seg.intro || seg.outro ? 0 : 0.06 * (u - 0.5);
    pos.lerp(target, drift);
    if (seg.intro || seg.outro) {
      const a = (seg.intro ? u : 1 - u) * 6 * DEG, rel = pos.clone().sub(target);
      rel.applyAxisAngle(new THREE.Vector3(0, 1, 0), a - 3 * DEG);
      pos = target.clone().add(rel);
    }
  }
  persp.fov = fov; persp.updateProjectionMatrix();
  persp.position.copy(pos); persp.lookAt(target);
  updateCutaway(pos);
  // which stop is "current", and how visible its caption is
  let cur = null, alpha = 0;
  if (seg.stop !== undefined) {
    cur = STOPS[seg.stop].s;
    if (seg.hold) alpha = 1;
    else alpha = Math.max(0, (u - 0.55) / 0.45);
  }
  const nextSeg = SEG[SEG.indexOf(seg) + 1];
  if (seg.hold && seg.stop !== undefined && nextSeg && nextSeg.move) alpha = Math.min(1, (1 - u) / 0.12 + 0.0) > 1 ? 1 : Math.min(1, (1 - u) / 0.12);
  if (seg.hold && seg.stop !== undefined) alpha = Math.min(1, u / 0.06, (1 - u) / 0.08);
  highlight(cur, alpha);
  renderer.render(scene, persp);
  miniMap(pos, target, cur);
  if (cur && alpha > 0) {
    const k = STOPS[seg.stop];
    const pins = (k.st.pins || []).map((id) => STATIONS.find((q) => q.id === id)).filter(Boolean)
      .map((q) => ({ q, p: project(q.anchor, persp) })).filter((o) => o.p.z < 1 && o.p.x > 40 && o.p.x < W - 380 && o.p.y > 60 && o.p.y < H - 220)
      .sort((a, b) => a.p.y - b.p.y);
    const placed = [];
    for (const o of pins) {
      const html = `${o.q.est ? '≈ ' : ''}${o.q.label || o.q.name}`;
      const m = measure(html, 'lbl');
      let x = Math.min(Math.max(o.p.x - m.w / 2, 20), W - 380 - m.w), y = o.p.y - m.h - 26;
      for (const r of placed) if (x < r.x + r.w + 8 && x + m.w + 8 > r.x && y < r.y + r.h + 6 && y + m.h + 6 > r.y) y = r.y - m.h - 6;
      placed.push({ x, y, w: m.w, h: m.h });
      const d = div('lbl' + (o.q.est ? ' est' : ''), html);
      d.style.left = x + 'px'; d.style.top = y + 'px'; d.style.opacity = alpha; d.style.setProperty('--c', areaColor(o.q.area));
      el('line', { x1: o.p.x, y1: o.p.y, x2: o.p.x, y2: y + m.h, stroke: '#fff', 'stroke-width': 6, opacity: 0.9 * alpha });
      el('line', { x1: o.p.x, y1: o.p.y, x2: o.p.x, y2: y + m.h, stroke: areaColor(o.q.area), 'stroke-width': 3, opacity: alpha });
      el('circle', { cx: o.p.x, cy: o.p.y, r: 7, fill: areaColor(o.q.area), stroke: '#fff', 'stroke-width': 3, opacity: alpha });
    }
    const c = div('', `<div class="cname"><span class="idx" style="background:${areaColor(cur.area)}">${seg.stop + 1} / ${STOPS.length}</span>${cur.name}${cur.est ? '<span class="est">≈ position estimated</span>' : ''}</div>`
      + `<div class="cline">${k.st.caption || cur.caption} <b>· ${k.st.driver || cur.driver}</b></div>`);
    c.id = 'caption'; c.style.opacity = alpha;
    const line = c.querySelector('.cline');
    for (let fs = 34; fs >= 32 && line.scrollWidth > line.clientWidth + 1; fs--) line.style.fontSize = fs + 'px';
  }
  if (seg.intro || seg.outro) {
    const a = seg.intro ? Math.min(1, (1 - u) / 0.25) : (seg.hold ? Math.min(1, u / 0.3) : 0);
    if (a > 0) {
      const d = div('', `<div class="t1">${META.tourTitle}</div><div class="t2">${seg.intro ? META.tourIntro : META.tourOutro}</div>`);
      d.id = 'tourtitle'; d.style.opacity = a;
    }
  }
  return { t, duration: DURATION };
}

// ---- camera match: the scene seen from a real camera's pose, to check the model against its frame.
// x, y in feet (plan), h in metres; yaw in the plan (0 = page-right, 90 = page-down); pitch < 0 looks down.
function renderMatch() {
  const q = new URLSearchParams(location.search);
  const num = (k, d) => (q.has(k) ? Number(q.get(k)) : d);
  const pos = new THREE.Vector3(num('x', 13.5) * 0.3048, num('h', 2.4), num('y', 9.8) * 0.3048);
  const yaw = num('yaw', 216) * DEG, pitch = num('pitch', -38) * DEG;
  const dir = new THREE.Vector3(Math.cos(pitch) * Math.cos(yaw), Math.sin(pitch), Math.cos(pitch) * Math.sin(yaw));
  persp.fov = num('vfov', 40.5); persp.updateProjectionMatrix();
  persp.position.copy(pos); persp.up.set(0, 1, 0); persp.lookAt(pos.clone().add(dir));
  persp.rotateZ(num('roll', 0) * DEG);
  for (const w of WALLS) { w.full.visible = true; w.curb.visible = false; }
  for (const s of STATIONS) if (q.get('hide') && q.get('hide').split(',').includes(s.id)) s.obj.visible = false;
  renderer.render(scene, persp);
  if (q.get('lines') !== '0') {
    // floor/wall junctions, room corners and a 2 ft floor grid, drawn over the photo so the two can be lined up
    overlay.style.zIndex = 20;
    persp.updateMatrixWorld();
    const line = (a, b, color, wd) => {
      let d = '', pen = false;
      for (let i = 0; i <= 80; i++) {
        const p = new THREE.Vector3(...a).lerp(new THREE.Vector3(...b), i / 80);
        const c = p.clone().applyMatrix4(persp.matrixWorldInverse);
        if (c.z > -0.05) { pen = false; continue; }
        const s = project(p, persp);
        d += `${pen ? 'L' : 'M'}${s.x.toFixed(1)},${s.y.toFixed(1)} `; pen = true;
      }
      if (d) el('path', { d, fill: 'none', stroke: color, 'stroke-width': wd, opacity: 0.9 });
    };
    const ft = 0.3048, o = ROOM.outline;
    for (let x = 0; x <= ROOM.w; x += 2 * ft) line([x, 0, 0], [x, 0, ROOM.l], '#22d3ee', 1.5);
    for (let z = 0; z <= ROOM.l; z += 2 * ft) line([0, 0, z], [ROOM.w, 0, z], '#22d3ee', 1.5);
    for (let i = 0; i < o.length; i++) { const a = o[i], b = o[(i + 1) % o.length]; line([a[0], 0, a[1]], [b[0], 0, b[1]], '#ff00cc', 4); }
    for (const [x, z] of o) line([x, 0, z], [x, ROOM.h, z], '#ff00cc', 4);
    if (ENCLOSURE) {
      const e = ENCLOSURE.outline;
      for (let i = 0; i < e.length; i++) { const a = e[i], b = e[(i + 1) % e.length]; line([a[0], 0, a[1]], [b[0], 0, b[1]], '#facc15', 4); line([a[0], ENCLOSURE.h, a[1]], [b[0], ENCLOSURE.h, b[1]], '#facc15', 3); }
      for (const [x, z] of e) line([x, 0, z], [x, ENCLOSURE.h, z], '#facc15', 3);
    }
    for (const p of PROPS) { p.box = bounds(p.obj); p.center = p.box.getCenter(new THREE.Vector3()); p.id = p.kind; p.area = 'infra'; }
    for (const s of [...STATIONS, ...PROPS]) {
      if (!s.obj.visible || s.boxOverride) continue;
      const b = s.box, y = 0.012;
      const c = [[b.min.x, b.min.z], [b.max.x, b.min.z], [b.max.x, b.max.z], [b.min.x, b.max.z]];
      for (let i = 0; i < 4; i++) line([c[i][0], y, c[i][1]], [c[(i + 1) % 4][0], y, c[(i + 1) % 4][1]], areaColor(s.area), 3);
      const t = project(new THREE.Vector3(s.center.x, 0, s.center.z), persp);
      const tx = el('text', { x: t.x, y: t.y, fill: '#fff', stroke: '#000', 'stroke-width': 1, 'font-size': 26, 'font-weight': 900, 'text-anchor': 'middle' });
      tx.textContent = s.id;
    }
  }
}

// ------------------------------------------------------------------ entry
window.LAB = { frame, duration: DURATION, stops: STOPS.map((k) => k.s.id), mode: MODE };
if (MODE === 'overview') renderOverview();
else if (MODE === 'plan') renderPlan();
else if (MODE === 'match') renderMatch();
else if (MODE === 'capture') {
  const cap = (await import('./capture.js')).setup({ renderer, scene, updateCutaway });
  Object.assign(window.LAB, cap);
  cap.frame(Number(new URLSearchParams(location.search).get('t') || 0));
} else frame(Number(new URLSearchParams(location.search).get('t') || 0));
window.LAB.ready = true;
