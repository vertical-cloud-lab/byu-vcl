// CB154 rebuilt from the two-phone walk (PR 441): a point cloud from the two Galaxy A12 videos.
//   recon.html?mode=walk       the tour: orbit the room, then follow the walk at SPEED x with both phones' frames
//   recon.html?mode=overview   three-quarter still
//   recon.html?mode=plan       top-down still with both phones' paths
// Data: ../recon/cloud.ply (metres, Y up, floor at y = 0) and ../recon/path.json (made by recon/fuse.py).
// render.mjs calls LAB.frame(t) for each frame, as for the other modes.
import * as THREE from 'three';
import { PLYLoader } from 'three/addons/loaders/PLYLoader.js';

const W = 1920, H = 1080;
const Q = new URLSearchParams(location.search);
const MODE = Q.get('mode') || 'walk';
const SPEED = Number(Q.get('speed') || 8);
const COL = { R: '#fb923c', L: '#38bdf8' };

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.outputColorSpace = THREE.LinearSRGBColorSpace; // the PLY's colours are already sRGB
renderer.localClippingEnabled = true;
renderer.domElement.id = 'gl';
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b1220);

const [geo, P] = await Promise.all([
  new PLYLoader().loadAsync('../recon/cloud.ply'),
  fetch('../recon/path.json').then((r) => r.json()),
]);
const M = P.meta;
const CLIP = new THREE.Plane(new THREE.Vector3(0, -1, 0), M.clip_y ?? 2.6); // drop the ceiling so we can see in
const mat = new THREE.PointsMaterial({ size: 0.03, vertexColors: true, sizeAttenuation: true, clippingPlanes: [CLIP] });
scene.add(new THREE.Points(geo, mat));
geo.computeBoundingBox();
const BOX = geo.boundingBox;
const ROOM = M.room || { x: [BOX.min.x, BOX.max.x], z: [BOX.min.z, BOX.max.z] };
const RC = new THREE.Vector3((ROOM.x[0] + ROOM.x[1]) / 2, 0, (ROOM.z[0] + ROOM.z[1]) / 2);
const RAD = Math.hypot(ROOM.x[1] - ROOM.x[0], ROOM.z[1] - ROOM.z[0]) / 2;

// ------------------------------------------------------------------ phone paths
const v3 = (a) => new THREE.Vector3(a[0], a[1], a[2]);
const PATHS = {};
for (const tag of ['R', 'L']) {
  const p = P.paths[tag];
  if (!p) continue;
  PATHS[tag] = { t: p.t, c: p.c.map(v3), f: p.f.map(v3), u: p.u.map(v3), near: p.near || p.t.map(() => 1) };
}
const T0 = Math.max(...Object.values(PATHS).map((p) => p.t[0]));
const T1 = Math.min(...Object.values(PATHS).map((p) => p.t[p.t.length - 1]));
function at(tag, t, key) { // linear interpolation on the 0.25 s grid
  const p = PATHS[tag], n = p.t.length;
  const x = Math.min(Math.max((t - p.t[0]) / 0.25, 0), n - 1.0001);
  const i = Math.floor(x), w = x - i;
  return p[key][i].clone().lerp(p[key][Math.min(i + 1, n - 1)], w);
}
function smoothed(tag, t, key, sigma) { // Gaussian average over real time, for a calm camera
  const acc = new THREE.Vector3();
  let ws = 0;
  for (let k = -3 * sigma; k <= 3 * sigma + 1e-6; k += 0.5) {
    const w = Math.exp(-0.5 * (k / sigma) ** 2);
    acc.addScaledVector(at(tag, Math.min(Math.max(t + k, T0), T1), key), w);
    ws += w;
  }
  return acc.multiplyScalar(1 / ws);
}

// both paths: full path faint, walked part bright; broken where no frame of that phone was placed
const trails = {}, segUpTo = {};
for (const tag of Object.keys(PATHS)) {
  const p = PATHS[tag], pts = [], cum = [0];
  for (let i = 1; i < p.t.length; i++) {
    if (p.near[i - 1] && p.near[i]) pts.push(p.c[i - 1].clone().setY(Math.min(p.c[i - 1].y, 2.5)), p.c[i].clone().setY(Math.min(p.c[i].y, 2.5)));
    cum.push(pts.length);
  }
  segUpTo[tag] = cum;
  const g = new THREE.BufferGeometry().setFromPoints(pts);
  scene.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: COL[tag], transparent: true, opacity: 0.3 })));
  const line = new THREE.LineSegments(g.clone(), new THREE.LineBasicMaterial({ color: COL[tag] }));
  scene.add(line);
  trails[tag] = line;
}
const showAll = (tag) => trails[tag].geometry.setDrawRange(0, Infinity);
// a phone: a small view pyramid at its pose, and a ray to where it is looking
function phoneMesh(color) {
  const g = new THREE.Group();
  const a = 0.2, b = a * 0.5625, d = 0.3; // 16:9 frustum, 0.3 m deep
  const corners = [[-a, -b], [a, -b], [a, b], [-a, b]].map(([x, y]) => new THREE.Vector3(x, y, -d));
  const segs = [];
  for (let i = 0; i < 4; i++) { segs.push(new THREE.Vector3(), corners[i], corners[i], corners[(i + 1) % 4]); }
  const lg = new THREE.BufferGeometry().setFromPoints(segs);
  g.add(new THREE.LineSegments(lg, new THREE.LineBasicMaterial({ color, linewidth: 2 })));
  const face = new THREE.Mesh(new THREE.PlaneGeometry(2 * a, 2 * b), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.35, side: THREE.DoubleSide }));
  face.position.z = -d;
  g.add(face);
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.075, 0.015), new THREE.MeshBasicMaterial({ color }));
  g.add(body);
  return g;
}
const phones = {};
for (const tag of Object.keys(PATHS)) { phones[tag] = phoneMesh(COL[tag]); scene.add(phones[tag]); }
function placePhone(tag, t) {
  const c = at(tag, t, 'c'), f = at(tag, t, 'f').normalize(), u = at(tag, t, 'u').normalize();
  const m = new THREE.Matrix4().lookAt(c, c.clone().add(f), u); // three's camera looks down -Z
  const ph = phones[tag];
  ph.position.copy(c);
  ph.quaternion.setFromRotationMatrix(m);
  ph.visible = true;
  // trail up to t
  const p = PATHS[tag], i = Math.max(0, Math.min(p.t.length - 1, Math.round((t - p.t[0]) / 0.25)));
  trails[tag].geometry.setDrawRange(0, segUpTo[tag][i]);
}

// ------------------------------------------------------------------ overlay
const ov = document.getElementById('ov');
const html = (s) => { ov.innerHTML = s; };
const fmt = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const pipFrames = P.pip || {}; // tag -> [[t, file], ...]
function nearestPip(tag, t) {
  const a = pipFrames[tag];
  if (!a || !a.length) return null;
  let lo = 0, hi = a.length - 1;
  while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (a[mid][0] <= t) lo = mid; else hi = mid; }
  return Math.abs(a[lo][0] - t) <= Math.abs(a[hi][0] - t) ? a[lo][1] : a[hi][1];
}
const STATS = `${M.n_trusted ?? M.n_registered} of ${M.n_total_frames ?? 1050} frames placed · ${(M.n_points / 1e6).toFixed(1)} M points · 2 Galaxy A12s, 4 min 23 s walk`;
const LEGEND = `<div class="legend"><div><i style="background:${COL.R}"></i>right-hand phone</div><div><i style="background:${COL.L}"></i>left-hand phone</div></div>`;

// ------------------------------------------------------------------ camera moves
const camera = new THREE.PerspectiveCamera(50, W / H, 0.05, 200);
const ease = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
function orbitPose(a) {
  const r = RAD * 1.4, h = RAD * 1.1;
  return { pos: new THREE.Vector3(RC.x + r * Math.cos(a), h, RC.z + r * Math.sin(a)), look: new THREE.Vector3(RC.x, 0.4, RC.z) };
}
function chasePose(t) { // behind and above the walker (midpoint of the two phones), looking where the phones aim
  const tags = Object.keys(PATHS);
  const c = new THREE.Vector3(); for (const g of tags) c.add(smoothed(g, t, 'c', 1.5)); c.multiplyScalar(1 / tags.length);
  const f = new THREE.Vector3(); for (const g of tags) f.add(smoothed(g, t, 'f', 2.5)); f.setY(0);
  if (f.lengthSq() < 1e-6) f.set(1, 0, 0);
  f.normalize();
  return { pos: c.clone().addScaledVector(f, -2.6).setY(3.1), look: c.clone().addScaledVector(f, 1.4).setY(0.6) };
}
function setCam(p) { camera.position.copy(p.pos); camera.up.set(0, 1, 0); camera.lookAt(p.look); }
function blend(a, b, w) { return { pos: a.pos.clone().lerp(b.pos, w), look: a.look.clone().lerp(b.look, w) }; }

const ORBIT = 9, IN = 2.5, WALK = (T1 - T0) / SPEED, OUT = 2.5, HOLD = 2;
const A0 = Number(Q.get('a0') || -2.2), A1 = A0 + 1.9;
const DURATION = MODE === 'walk' ? ORBIT + IN + WALK + OUT + HOLD : 0;

async function frame(t) {
  for (const g of Object.keys(PATHS)) phones[g].visible = false;
  let pose, tr = null, title = '', sub = '';
  if (t < ORBIT) {
    pose = orbitPose(A0 + (A1 - A0) * ease(t / ORBIT));
    for (const g of Object.keys(PATHS)) showAll(g);
    title = 'CB154, rebuilt from two phone videos';
    sub = STATS;
  } else if (t < ORBIT + IN + WALK) {
    const tw = Math.max(0, t - ORBIT - IN);
    tr = T0 + tw * SPEED;
    for (const g of Object.keys(PATHS)) placePhone(g, tr);
    pose = chasePose(tr);
    if (t < ORBIT + IN) pose = blend(orbitPose(A1), pose, ease((t - ORBIT) / IN));
    title = 'Following the walk';
    sub = `${SPEED}× speed · the two coloured pyramids are the phones`;
  } else {
    for (const g of Object.keys(PATHS)) { placePhone(g, T1); showAll(g); }
    pose = blend(chasePose(T1), orbitPose(A1 + 0.6), ease((t - ORBIT - IN - WALK) / OUT));
    title = 'CB154, rebuilt from two phone videos';
    sub = STATS;
  }
  setCam(pose);
  mat.size = 0.03;
  let pips = '';
  if (tr !== null) {
    const cards = [];
    for (const g of ['R', 'L']) {
      const f = nearestPip(g, tr);
      if (!f) continue;
      const rot = g === 'L' ? ' style="transform: rotate(180deg)"' : ''; // the left phone filmed upside down
      cards.push(`<div class="pip" style="--c:${COL[g]}"><img src="../recon/pip/${f}"${rot}><div class="tag">${g === 'R' ? 'right' : 'left'} phone</div></div>`);
    }
    pips = `<div class="pips">${cards.join('')}</div>`;
  }
  html(`<div class="title">${title}</div><div class="sub">${sub}</div>`
    + (tr !== null ? `<div class="clock">${fmt(tr)} / ${fmt(T1)}</div>` : '') + pips + LEGEND);
  await Promise.all([...ov.querySelectorAll('img')].map((im) => im.decode().catch(() => {})));
  renderer.render(scene, camera);
}

function overview() {
  for (const g of Object.keys(PATHS)) showAll(g);
  setCam(orbitPose(Number(Q.get('a') || -2.2)));
  renderer.render(scene, camera);
  html(`<div class="title">CB154, rebuilt from two phone videos</div><div class="sub">${STATS}</div>${LEGEND}`);
}
function plan() {
  const w = ROOM.x[1] - ROOM.x[0], d = ROOM.z[1] - ROOM.z[0];
  const s = Math.max(w / (W - 260), d / (H - 220)) * 1.04;
  const cam = new THREE.OrthographicCamera(-W / 2 * s, W / 2 * s, H / 2 * s, -H / 2 * s, 0.1, 50);
  cam.position.set(RC.x, 20, RC.z + 0.0001 + 0.6 * s * 0); cam.up.set(0, 0, -1); cam.lookAt(RC.x, 0, RC.z);
  for (const g of Object.keys(PATHS)) showAll(g);
  const grid = new THREE.GridHelper(Math.ceil(Math.max(w, d)) + 4, Math.ceil(Math.max(w, d)) + 4, 0x334155, 0x1e293b);
  grid.position.set(Math.round(RC.x), -0.01, Math.round(RC.z));
  scene.add(grid);
  mat.size = 2.2; mat.sizeAttenuation = false;
  CLIP.constant = M.plan_clip_y ?? 2.2;
  renderer.render(scene, cam);
  html(`<div class="title">CB154 from above, rebuilt from the walk</div><div class="sub">1 m grid · ceiling removed above ${(M.plan_clip_y ?? 2.2).toFixed(1)} m · ${STATS}</div>${LEGEND}`);
}

window.LAB = { frame, duration: DURATION, mode: MODE };
if (MODE === 'overview') overview();
else if (MODE === 'plan') plan();
else await frame(Number(Q.get('t') || 0));
window.LAB.ready = true;
