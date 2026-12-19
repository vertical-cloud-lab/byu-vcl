// Two-phone capture of CB154 for a 3D reconstruction, drawn for the people doing the filming.
// One person walks a loop through the room and the enclosure with two identical phones held about
// a shoulder-width apart, both aimed at the same spot. Each frame shows what each phone records
// (top), both audio tracks with the sync clicks (middle), and the steps beside the room seen from
// above, with the walker, both view cones and the path (bottom).
//   index.html?mode=capture   render.mjs calls LAB.frame(t) for each frame
// KEYS positions are plan feet as in lab.js (x right, y down the Facilities plan); heights are metres.
import * as THREE from 'three';
import * as MD from './models.js';
import { ROOM } from './lab.js';

const F = (v) => v * 0.3048;
const DEG = Math.PI / 180;
export const SIZE = { w: 1280, h: 1014 };
const C = { A: '#257de0', B: '#f47230', ink: '#0f172a', muted: '#475569', soft: '#94a3b8', walked: '#334155' };
// The lab's phones are US Galaxy A12s (#40). Their main lens has a 78° diagonal view (Samsung's spec sheet),
// roughly 66° x 41° in landscape 16:9 video, filmed at 1080p30, the A12's maximum.
const PHONE = { vfov: 41, aspect: 16 / 9, fwd: 0.38, cone: 0.8, lens: '1× · 1080p30' };
const BOX = {
  A: { x: 8, y: 48, w: 628, h: 353 },
  B: { x: 644, y: 48, w: 628, h: 353 },
  wave: { x: 8, y: 410, w: 1264, h: 62 },
  caption: { x: 8, y: 480, w: 1264, h: 48 },
  steps: { x: 8, y: 536, w: 424, h: 470 },
  room: { x: 440, y: 536, w: 832, h: 470 },
};
const ROOMVIEW = { az: 34, el: 54, dist: 19.5, fov: 30, target: [ROOM.w / 2 + 0.2, 0.2, ROOM.l / 2 + 0.35] };
const REAL_MIN = 15;   // a real walk of the whole lab takes about this long

const STEPS = [
  { t: 0.0, short: 'Start both, click 3 times', long: 'Hit record on both phones, hold still, and click your tongue three times, a second apart' },
  { t: 2.6, short: 'Sidestep past benches', long: 'Move sideways past things, both phones on one spot. Turning on the spot gives no depth' },
  { t: 6.4, short: 'Arc round stations, high', long: 'Walk an arc around each station, phones up high and looking down' },
  { t: 9.8, short: '…and low', long: 'Then a pass at waist height, looking across and under' },
  { t: 12.6, short: 'Slowly through a strip door', long: 'Hold the strips aside and keep filming all the way through the doorway' },
  { t: 16.0, short: 'Circle the atomizer', long: 'Inside the enclosure, circle the atomizer the same way' },
  { t: 20.4, short: 'Out the other strip door', long: 'Leave by the other strip door, so the walk closes a loop' },
  { t: 22.6, short: 'Arc round the PiPER cell', long: 'Arc around the PiPER cell, and every other station the same way' },
  { t: 25.6, short: 'Back to start, 3 more clicks', long: 'Finish where you started and click three more times: the end clicks check the sync' },
];
// Both hands hold a phone, so the sync marks are tongue clicks, not claps (PR 441): three at the start and three
// at the end, about a second apart for real. A click is ~3 ms long, sharper and quieter than a clap.
const CLICKS = [[0.6, 1.0, 1.4], [30.5, 30.9, 31.3]];
const CLICK_T = CLICKS.flat();

// [t s, walker x ft, y ft, aim x ft, y ft, aim height m, phone height m, phone spacing m]. Routed on 5 December round the
// room as the 30 November walk placed it (scene/world.js), clear of every object's footprint (chairs and stools as circles).
const KEYS = [
  [0.0, 14.9, 27.3, 11.4, 15.0, 1.25, 1.45, 0.6],
  [2.4, 14.9, 27.3, 11.4, 15.0, 1.25, 1.45, 0.6],
  [3.6, 15.2, 25.0, 16.0, 30.2, 1.05, 1.45, 0.6],       // turn to the OT-2 bench (run B), a metre back from it
  [5.0, 16.4, 24.9, 17.4, 30.2, 1.1, 1.45, 0.6],        // sidestep along it
  [6.4, 17.5, 24.8, 19.4, 30.2, 1.1, 1.45, 0.6],
  [7.6, 18.6, 24.2, 24.0, 28.0, 1.1, 1.85, 0.6],        // arc round the CubXL, high (behind the chairs)
  [8.7, 20.6, 23.4, 24.2, 27.6, 1.05, 1.95, 0.6],
  [9.8, 22.3, 22.6, 24.4, 27.4, 1.0, 1.95, 0.6],
  [11.0, 22.6, 20.2, 22.6, 13.0, 0.9, 0.85, 0.6],       // low up the aisle between the vise bench and the whiteboard benches
  [12.6, 22.6, 15.6, 22.6, 9.0, 1.0, 0.85, 0.6],
  [13.7, 21.4, 10.4, 24.4, 6.6, 1.15, 1.45, 0.6],       // the sink, then the strip door at the wall end of that face
  [14.8, 19.2, 6.6, 14.0, 6.0, 1.2, 1.45, 0.55],        // (its lower half: the vacuum and a trash can stand inside the upper half)
  [16.0, 16.0, 6.4, 11.5, 5.5, 1.2, 1.45, 0.5],
  [16.9, 13.4, 6.0, 11.0, 1.7, 1.1, 1.5, 0.55],         // circle the atomizer: an arc in front, since it stands against the wall
  [17.7, 11.8, 6.2, 11.0, 1.6, 1.1, 1.5, 0.55],
  [18.6, 9.6, 6.0, 10.9, 1.6, 1.05, 1.5, 0.55],
  [19.5, 7.6, 5.0, 10.6, 1.8, 1.05, 1.5, 0.55],
  [20.4, 7.2, 4.1, 10.2, 1.8, 1.05, 1.5, 0.55],
  [21.2, 9.6, 6.6, 12.6, 9.6, 1.1, 1.45, 0.55],         // out by the other strip door
  [21.9, 12.6, 8.4, 13.8, 12.5, 1.0, 1.45, 0.5],
  [22.6, 13.4, 11.5, 9.0, 14.5, 1.1, 1.45, 0.5],        // between the tall carton and the grey chair, the way the 30 November walk went
  [23.4, 11.6, 13.5, 3.0, 15.4, 1.1, 1.5, 0.6],         // arc round the PiPER cell
  [24.2, 9.4, 14.0, 2.1, 15.95, 1.1, 1.55, 0.6],        // (kept outside the AprilTag bench and the step stool)
  [25.0, 9.1, 15.0, 2.1, 15.95, 1.1, 1.55, 0.6],
  [25.6, 9.4, 17.0, 2.1, 15.95, 1.1, 1.55, 0.6],
  [26.6, 10.6, 18.8, 15.8, 15.5, 0.95, 1.85, 0.6],      // high over the island, round its south end, back to the start
  [27.5, 13.6, 19.0, 16.2, 15.0, 0.95, 1.85, 0.6],
  [28.2, 14.0, 21.8, 16.0, 17.0, 0.95, 1.6, 0.6],
  [28.9, 15.6, 24.4, 17.0, 19.0, 0.95, 1.5, 0.6],
  [29.6, 15.2, 26.4, 13.0, 18.0, 1.15, 1.45, 0.6],
  [30.2, 14.9, 27.3, 11.4, 15.0, 1.25, 1.45, 0.6],
  [31.6, 14.9, 27.3, 11.4, 15.0, 1.25, 1.45, 0.6],
];
const DURATION = KEYS[KEYS.length - 1][0];

// ------------------------------------------------------------------ path: C1 Hermite through KEYS,
// with zero velocity at the ends of a hold so the walker really stands still
const sameState = (a, b) => a.every((v, i) => i === 0 || v === b[i]);
const TAN = KEYS.map((k, i) => {
  const p = KEYS[i - 1], n = KEYS[i + 1];
  if (!p || !n || sameState(k, p) || sameState(k, n)) return k.map(() => 0);
  return k.map((v, c) => (c === 0 ? 0 : (n[c] - p[c]) / (n[0] - p[0])));
});
function sample(t) {
  t = Math.min(Math.max(t, 0), DURATION);
  let i = 0;
  while (i < KEYS.length - 2 && t > KEYS[i + 1][0]) i++;
  const a = KEYS[i], b = KEYS[i + 1], h = b[0] - a[0], s = (t - a[0]) / h;
  const h00 = 2 * s ** 3 - 3 * s ** 2 + 1, h10 = s ** 3 - 2 * s ** 2 + s, h01 = -2 * s ** 3 + 3 * s ** 2, h11 = s ** 3 - s ** 2;
  const v = a.map((_, c) => h00 * a[c] + h10 * h * TAN[i][c] + h01 * b[c] + h11 * h * TAN[i + 1][c]);
  return { P: new THREE.Vector3(F(v[1]), 0, F(v[2])), T: new THREE.Vector3(F(v[3]), v[5], F(v[4])), H: v[6], B: v[7] };
}
// where the two phones are: a shoulder-width apart, in front of the walker, both aimed at T
function rig(st) {
  const f = new THREE.Vector3(st.T.x - st.P.x, 0, st.T.z - st.P.z).normalize();
  const r = new THREE.Vector3(-f.z, 0, f.x);                  // walker's right
  const mid = st.P.clone().addScaledVector(f, PHONE.fwd).setY(st.H);
  return { f, r, A: mid.clone().addScaledVector(r, -st.B / 2), B: mid.clone().addScaledVector(r, st.B / 2) };
}
// the clicks come from the walker's mouth, behind both phones: heard by both, seen by neither
const mouthPoint = (st, rg) => st.P.clone().addScaledVector(rg.f, 0.1).setY(1.6);

// ------------------------------------------------------------------ overlay helpers
const NS = 'http://www.w3.org/2000/svg';
let svg, overlay;
function el(tag, attrs = {}, parent = svg) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  parent.appendChild(e);
  return e;
}
function div(cls, html, x, y, style = '') {
  const d = document.createElement('div');
  d.className = 'cap ' + cls; d.innerHTML = html;
  d.style.cssText = `left:${x}px;top:${y}px;${style}`;
  overlay.appendChild(d);
  return d;
}
function proj(p, cam, b) {
  const v = p.clone().project(cam);
  return { x: b.x + ((v.x + 1) / 2) * b.w, y: b.y + ((1 - v.y) / 2) * b.h, ok: v.z > -1 && v.z < 1 };
}
const pts = (a) => a.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
function burst(x, y, age, parent) {
  const life = 0.34;   // seconds of animation: shorter than the gap between two clicks
  if (age < 0 || age > life) return;
  const a = 1 - age / life, r0 = 12, r1 = 24 + 70 * age;
  const g = el('g', { opacity: a.toFixed(3) }, parent);
  for (let i = 0; i < 12; i++) {
    const th = (i / 12) * Math.PI * 2, c = Math.cos(th), s = Math.sin(th);
    const L = { x1: x + r0 * c, y1: y + r0 * s, x2: x + r1 * c, y2: y + r1 * s, 'stroke-linecap': 'round' };
    el('line', { ...L, stroke: '#fff', 'stroke-width': 9 }, g);
    el('line', { ...L, stroke: C.ink, 'stroke-width': 4 }, g);
  }
  const tx = el('text', { x, y: y - r1 - 10, 'text-anchor': 'middle', 'font-size': 30, 'font-weight': 900, fill: C.ink,
    stroke: '#fff', 'stroke-width': 6, 'paint-order': 'stroke', 'stroke-linejoin': 'round' }, g);
  tx.textContent = 'CLICK';
}
function rng(seed) { let s = seed >>> 0; return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296); }

const CSS = `
.cap { position: absolute; font-family: Lato, 'Liberation Sans', sans-serif; color: ${C.ink}; white-space: nowrap; }
.cap-lbl { font-size: 26px; font-weight: 700; line-height: 36px; }
.cap-lbl .dot { display: inline-block; width: 20px; height: 20px; border-radius: 10px; margin-right: 10px; vertical-align: -2px; }
.cap-lbl .sub { font-weight: 400; color: ${C.muted}; }
.cap-pill { font-size: 20px; font-weight: 700; padding: 1px 10px; border-radius: 7px; line-height: 28px; }
.cap-rec { background: rgba(15,23,42,0.74); color: #fff; }
.cap-rec .r { display: inline-block; width: 12px; height: 12px; border-radius: 6px; background: #ef4444; margin-right: 8px; vertical-align: 1px; }
.cap-lock { background: #facc15; color: #111827; }
.cap-click { background: #fff; color: ${C.ink}; border: 2px solid ${C.ink}; line-height: 24px; }
.cap-steps { box-sizing: border-box; background: #fff; border: 2px solid #cbd5e1; padding: 12px 18px; }
.cap-steps .h1 { font-size: 27px; font-weight: 900; line-height: 34px; }
.cap-steps .h2 { font-size: 20px; color: ${C.muted}; line-height: 28px; margin-bottom: 8px; }
.cap-steps .row { font-size: 23px; line-height: 40px; color: #64748b; }
.cap-steps .n { display: inline-block; box-sizing: border-box; width: 30px; height: 30px; border-radius: 15px; border: 2px solid ${C.soft};
  text-align: center; line-height: 26px; font-size: 18px; font-weight: 700; margin-right: 12px; vertical-align: 2px; }
.cap-steps .row.done .n { background: ${C.soft}; color: #fff; }
.cap-steps .row.cur { color: ${C.ink}; font-weight: 900; }
.cap-steps .row.cur .n { background: ${C.ink}; border-color: ${C.ink}; color: #fff; }
.cap-caption { box-sizing: border-box; background: ${C.ink}; color: #fff; font-size: 25px; line-height: 48px; padding: 0 16px; }
.cap-caption .n { display: inline-block; box-sizing: border-box; width: 32px; height: 32px; border-radius: 16px; background: #fff; color: ${C.ink};
  text-align: center; line-height: 32px; font-size: 20px; font-weight: 900; margin-right: 14px; vertical-align: 2px; }
.cap-closet { transform: translate(-50%, -50%); text-align: center; font-size: 18px; font-weight: 800; color: #fff; background: rgba(30,41,59,0.84);
  border-radius: 7px; padding: 2px 10px 4px; line-height: 22px; }
.cap-closet small { display: block; font-size: 13px; font-weight: 500; color: #e2e8f0; line-height: 16px; }
.cap-title { font-size: 22px; font-weight: 700; background: rgba(255,255,255,0.9); padding: 2px 10px; border-radius: 8px; line-height: 30px; }
`;

// ------------------------------------------------------------------ setup
export function setup({ renderer, scene, updateCutaway, setCloset = null, closet = null }) {
  svg = document.getElementById('svg');
  overlay = document.getElementById('overlay');
  renderer.setSize(SIZE.w, SIZE.h);
  renderer.shadowMap.autoUpdate = false;
  const style = document.createElement('style'); style.textContent = CSS; document.head.appendChild(style);
  if (setCloset) setCloset(1);   // the room view's CB158: an outline (world.js shows it only when its walls are cut)

  // the walker, two arms and two phones: drawn in the room view only (layer 1), never in a phone's view
  const AIDS = 1;
  const M = {
    body: new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.8 }),
    head: new THREE.MeshStandardMaterial({ color: 0xd2a183, roughness: 0.7 }),
    phone: new THREE.MeshStandardMaterial({ color: 0x0b1220, roughness: 0.35 }),
  };
  const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.17, 1.0, 6, 18), M.body);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.105, 20, 14), M.head);
  const person = new THREE.Group(); person.add(torso, head);
  const arms = [0, 1].map(() => new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1, 10), M.body));
  const phones = [0, 1].map(() => new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.076, 0.012), M.phone));
  for (const o of [person, ...arms, ...phones]) { scene.add(o); o.traverse((m) => m.layers.set(AIDS)); }
  function pose(st, rg) {
    const stand = THREE.MathUtils.clamp((st.H - 0.75) / 0.6, 0, 1);
    const top = 1.3 + 0.45 * stand, headY = top - 0.105, neck = headY - 0.12;
    torso.scale.set(1, neck / 1.34, 1); torso.position.set(0, neck / 2, 0);
    head.position.set(0, headY, 0);
    person.position.copy(st.P);
    [rg.A, rg.B].forEach((ph, i) => {
      const sh = st.P.clone().addScaledVector(rg.r, (i ? 1 : -1) * 0.19).setY(neck - 0.06);
      const d = ph.clone().sub(sh);
      arms[i].position.copy(sh).addScaledVector(d, 0.5);
      arms[i].scale.set(1, d.length(), 1);
      arms[i].quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
      phones[i].position.copy(ph);
      phones[i].lookAt(st.T);
    });
  }

  // the scene's view-cone hints for the lab's own cameras are not something a phone would film
  scene.traverse((o) => { if (o.isMesh && o.material === MD.mat('cone')) o.visible = false; });

  // strip curtains are held aside while the walker passes through them
  const strips = [];
  scene.updateMatrixWorld(true);
  scene.traverse((o) => { if (o.isMesh && (o.material === MD.mat('strip') || o.material === MD.mat('stripEdge'))) strips.push({ o, p: new THREE.Vector3().setFromMatrixPosition(o.matrixWorld) }); });
  const xz = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);

  // cameras
  const povCam = [0, 1].map(() => new THREE.PerspectiveCamera(PHONE.vfov, PHONE.aspect, 0.05, 60));
  const R = ROOMVIEW, RT = new THREE.Vector3(...R.target);
  const roomCam = new THREE.PerspectiveCamera(R.fov, BOX.room.w / BOX.room.h, 0.1, 200);
  roomCam.position.set(RT.x + R.dist * Math.cos(R.el * DEG) * Math.sin(R.az * DEG), RT.y + R.dist * Math.sin(R.el * DEG),
    RT.z + R.dist * Math.cos(R.el * DEG) * Math.cos(R.az * DEG));
  roomCam.lookAt(RT);
  roomCam.layers.enable(AIDS);
  roomCam.updateMatrixWorld(true);
  const viewport = (b) => [b.x, SIZE.h - b.y - b.h, b.w, b.h];
  function draw(cam, b) {
    renderer.setViewport(...viewport(b)); renderer.setScissor(...viewport(b));
    renderer.render(scene, cam);
  }

  // the walker's whole path on the floor, projected once (the room view does not move)
  const PATH = [];
  for (let t = 0; t <= DURATION + 1e-9; t += 0.05) PATH.push({ t, p: proj(sample(t).P.setY(0.01), roomCam, BOX.room) });

  // audio tracks: the phones start recording at different moments; both hear the same clicks
  const W0 = BOX.wave.x + 112, WW = BOX.wave.w - 112 - 10, T0 = -1.3, T1 = DURATION + 1.0;
  const xOf = (t) => W0 + ((t - T0) / (T1 - T0)) * WW;
  const TRACKS = [{ k: 'A', from: -0.45, to: DURATION + 0.4, seed: 7, y: BOX.wave.y + 17 }, { k: 'B', from: -1.0, to: DURATION + 0.75, seed: 19, y: BOX.wave.y + 46 }]
    .map((tr) => {
      const r = rng(tr.seed), bars = [], dt = (4 / WW) * (T1 - T0);
      for (let x = xOf(tr.from); x <= xOf(tr.to); x += 4) {
        const t = T0 + ((x - W0) / WW) * (T1 - T0);
        // standing still at either end is quiet (no footsteps), which is when the clicks are made
        const still = t < KEYS[1][0] || t > KEYS[KEYS.length - 2][0];
        let a = still ? 0.05 + 0.1 * r() : 0.12 + 0.22 * r() + 0.12 * Math.max(0, Math.sin(t * 1.7 + tr.seed));
        // a click is far shorter than one bar: a bar whose span holds a click is a full spike, then a quick decay
        for (const c of CLICK_T) if (Math.abs(t - c) <= dt / 2) a = 0.92; else if (t > c) a = Math.max(a, 0.92 * Math.exp(-(t - c) / 0.06));
        bars.push({ x, t, a: Math.min(1, a) });
      }
      return { ...tr, bars };
    });

  function frame(t) {
    t = Math.min(Math.max(t, 0), DURATION);
    svg.innerHTML = '';
    for (const n of [...overlay.querySelectorAll('div')]) n.remove();
    const st = sample(t), rg = rig(st);
    pose(st, rg);
    for (const s of strips) s.o.visible = Math.min(xz(s.p, st.P), xz(s.p, rg.A), xz(s.p, rg.B)) > 1.1;

    // ---- render: the room from above, then each phone
    renderer.setScissorTest(false);
    renderer.setClearColor(0xffffff, 1);
    renderer.clear();
    renderer.setScissorTest(true);
    renderer.shadowMap.needsUpdate = true;
    updateCutaway(roomCam.position);
    draw(roomCam, BOX.room);
    [rg.A, rg.B].forEach((ph, i) => {
      const cam = povCam[i];
      cam.position.copy(ph); cam.lookAt(st.T); cam.updateMatrixWorld(true);
      updateCutaway(cam.position);
      draw(cam, BOX[i ? 'B' : 'A']);
    });
    renderer.setScissorTest(false);
    renderer.setViewport(0, 0, SIZE.w, SIZE.h);

    // ---- panel frames and clip paths
    const defs = el('defs');
    for (const k of ['A', 'B', 'room']) {
      const b = BOX[k], cp = el('clipPath', { id: 'clip-' + k }, defs);
      el('rect', { x: b.x, y: b.y, width: b.w, height: b.h }, cp);
    }

    // ---- phone views
    const clickAge = Math.min(...CLICK_T.map((c) => (t >= c ? t - c : 99)));
    const recS = Math.round((t / DURATION) * REAL_MIN * 60);
    const rec = `${String(Math.floor(recS / 60)).padStart(2, '0')}:${String(recS % 60).padStart(2, '0')}`;
    [['A', 'left hand'], ['B', 'right hand']].forEach(([k, hand], i) => {
      const b = BOX[k], cam = povCam[i];
      div('cap-lbl', `<span class="dot" style="background:${C[k]}"></span>Phone ${k} <span class="sub">· ${hand} · what it records</span>`, b.x + 2, 6);
      el('rect', { x: b.x - 1, y: b.y - 1, width: b.w + 2, height: b.h + 2, fill: 'none', stroke: C[k], 'stroke-width': 3 });
      div('cap-pill cap-rec', `<span class="r"></span>REC ${rec}`, b.x + 10, b.y + 10);
      div('cap-pill cap-lock', 'FOCUS · EXPOSURE · WB LOCKED', b.x + b.w / 2, b.y + 10, 'transform:translateX(-50%)');
      div('cap-pill cap-rec', PHONE.lens, b.x + b.w / 2, b.y + b.h - 40, 'transform:translateX(-50%)');
      const g = el('g', { 'clip-path': `url(#clip-${k})` });
      const aim = proj(st.T, cam, b);
      if (aim.ok) {
        el('circle', { cx: aim.x, cy: aim.y, r: 15, fill: 'none', stroke: '#fff', 'stroke-width': 6 }, g);
        el('circle', { cx: aim.x, cy: aim.y, r: 15, fill: 'none', stroke: C.ink, 'stroke-width': 2.5 }, g);
      }
      if (clickAge <= 0.3) div('cap-pill cap-click', 'CLICK', b.x + b.w - 10, b.y + 10, 'transform:translateX(-100%)');
    });

    // ---- audio tracks
    const wb = BOX.wave;
    el('rect', { x: wb.x, y: wb.y, width: wb.w, height: wb.h, fill: '#f8fafc', stroke: '#cbd5e1', 'stroke-width': 2 });
    for (const tr of TRACKS) {
      el('circle', { cx: wb.x + 20, cy: tr.y, r: 8, fill: C[tr.k] });
      const lt = el('text', { x: wb.x + 36, y: tr.y + 7, 'font-size': 20, 'font-weight': 700, fill: C.ink }); lt.textContent = `audio ${tr.k}`;
      const done = tr.bars.filter((q) => q.t <= t), todo = tr.bars.filter((q) => q.t > t);
      const path = (list) => list.map((q) => `M${q.x.toFixed(1)},${(tr.y - 12 * q.a).toFixed(1)}V${(tr.y + 12 * q.a).toFixed(1)}`).join('');
      if (done.length) el('path', { d: path(done), stroke: C[tr.k], 'stroke-width': 2.5, fill: 'none' });
      if (todo.length) el('path', { d: path(todo), stroke: C[tr.k], 'stroke-width': 2.5, fill: 'none', opacity: 0.3 });
    }
    for (const grp of CLICKS) {
      for (const c of grp) el('line', { x1: xOf(c), y1: wb.y + 3, x2: xOf(c), y2: wb.y + wb.h - 3, stroke: C.ink, 'stroke-width': 1.5, 'stroke-dasharray': '3 3' });
      const first = grp[0] < DURATION / 2, label = first ? '3 tongue clicks: line the two up' : '3 more clicks';
      const lw = label.length * 9.6 + 18, lx = first ? xOf(grp[grp.length - 1]) + 8 : xOf(grp[0]) - 8 - lw;
      el('rect', { x: lx, y: wb.y + wb.h / 2 - 14, width: lw, height: 28, rx: 7, fill: '#fff', stroke: C.ink, 'stroke-width': 1.5 });
      const ct = el('text', { x: lx + lw / 2, y: wb.y + wb.h / 2 + 7, 'font-size': 20, 'font-weight': 700, fill: C.ink, 'text-anchor': 'middle' });
      ct.textContent = label;
    }
    el('line', { x1: xOf(t), y1: wb.y + 2, x2: xOf(t), y2: wb.y + wb.h - 2, stroke: C.ink, 'stroke-width': 3 });

    // ---- steps
    const cur = STEPS.reduce((k, s, i) => (t >= s.t ? i : k), 0);
    const sb = BOX.steps;
    div('cap-steps', `<div class="h1">Two-phone walk of CB154</div><div class="h2">About ${REAL_MIN} min for real; sped up here</div>`
      + STEPS.map((s, i) => `<div class="row ${i < cur ? 'done' : i === cur ? 'cur' : ''}"><span class="n">${i + 1}</span>${s.short}</div>`).join(''),
    sb.x, sb.y, `width:${sb.w}px;height:${sb.h}px`);

    // ---- the room from above: path, walker's view cones, aim point
    const rb = BOX.room;
    el('rect', { x: rb.x - 1, y: rb.y - 1, width: rb.w + 2, height: rb.h + 2, fill: 'none', stroke: '#cbd5e1', 'stroke-width': 2 });
    const g = el('g', { 'clip-path': 'url(#clip-room)' });
    el('polyline', { points: pts(PATH.map((q) => q.p)), fill: 'none', stroke: C.soft, 'stroke-width': 3, 'stroke-dasharray': '7 7', 'stroke-linejoin': 'round' }, g);
    if (closet) { const q = proj(closet.at, roomCam, rb); div('cap-closet', `${closet.text}<small>${closet.sub}</small>`, q.x, q.y); }
    const walked = PATH.filter((q) => q.t <= t).map((q) => q.p);
    walked.push(proj(st.P.clone().setY(0.01), roomCam, rb));
    el('polyline', { points: pts(walked), fill: 'none', stroke: '#fff', 'stroke-width': 8, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', opacity: 0.8 }, g);
    el('polyline', { points: pts(walked), fill: 'none', stroke: C.walked, 'stroke-width': 4, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }, g);
    const aim = proj(st.T, roomCam, rb);
    const cones = [['A', rg.A], ['B', rg.B]].map(([k, ph]) => {
      const dir = st.T.clone().sub(ph).normalize();
      const right = new THREE.Vector3().crossVectors(dir, new THREE.Vector3(0, 1, 0)).normalize();
      const up = new THREE.Vector3().crossVectors(right, dir);
      const hh = PHONE.cone * Math.tan((PHONE.vfov / 2) * DEG), hw = hh * PHONE.aspect, c = ph.clone().addScaledVector(dir, PHONE.cone);
      const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([sx, sy]) => proj(c.clone().addScaledVector(right, sx * hw).addScaledVector(up, sy * hh), roomCam, rb));
      return { k, apex: proj(ph, roomCam, rb), corners, depth: ph.distanceTo(roomCam.position) };
    }).sort((p, q) => q.depth - p.depth);
    for (const cn of cones) {
      el('line', { x1: cn.apex.x, y1: cn.apex.y, x2: aim.x, y2: aim.y, stroke: C[cn.k], 'stroke-width': 2.5, 'stroke-dasharray': '6 5' }, g);
      for (let i = 0; i < 4; i++) {
        const a = cn.corners[i], b = cn.corners[(i + 1) % 4];
        el('polygon', { points: pts([cn.apex, a, b]), fill: C[cn.k], 'fill-opacity': 0.14, stroke: C[cn.k], 'stroke-width': 2, 'stroke-linejoin': 'round' }, g);
      }
    }
    el('circle', { cx: aim.x, cy: aim.y, r: 9, fill: '#fff', stroke: C.ink, 'stroke-width': 3 }, g);
    el('circle', { cx: aim.x, cy: aim.y, r: 3, fill: C.ink }, g);
    // direct labels A / B beside each phone, pushed outward from the pair
    const pa = cones.find((q) => q.k === 'A').apex, pb = cones.find((q) => q.k === 'B').apex;
    const dx = pa.x - pb.x, dy = pa.y - pb.y, dl = Math.hypot(dx, dy) || 1;
    for (const [k, p, s] of [['A', pa, 1], ['B', pb, -1]]) {
      const x = p.x + (s * dx / dl) * 22, y = p.y + (s * dy / dl) * 22;
      el('circle', { cx: x, cy: y, r: 14, fill: '#fff', stroke: C[k], 'stroke-width': 3 }, g);
      const lt = el('text', { x, y: y + 7, 'text-anchor': 'middle', 'font-size': 20, 'font-weight': 900, fill: C.ink }, g); lt.textContent = k;
    }
    const cpr = proj(mouthPoint(st, rg), roomCam, rb);
    burst(cpr.x, cpr.y, clickAge, g);
    div('cap-title', 'CB154 from above', rb.x + 10, rb.y + 10);
    const cb = BOX.caption;
    div('cap-caption', `<span class="n">${cur + 1}</span>${STEPS[cur].long}`, cb.x, cb.y, `width:${cb.w}px;height:${cb.h}px`);
    return { t, duration: DURATION };
  }
  return { frame, duration: DURATION, size: { width: SIZE.w, height: SIZE.h } };
}
