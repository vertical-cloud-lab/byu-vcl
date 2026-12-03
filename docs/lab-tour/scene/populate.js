// CB154, emptied and filled again one object at a time, from ../populate/inventory.json.
//   populate.html?mode=populate   the animation; render.mjs calls LAB.frame(t) per frame
//   populate.html?mode=full       the finished room, three-quarter still
//   populate.html?mode=plan       the finished room from above, every object numbered by group
//   populate.html?mode=empty      the empty room still
//   populate.html?mode=view&cam=x,y,z&at=x,y,z&fov=60   any view of the finished room (to compare with a frame)
// Plan coordinates are metres: x right of the Facilities plan's page-left wall, y down the page. World: X = x,
// Z = y, Y up (as main.js).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import * as MD from './models.js';
import { ASSET_BUILDERS } from './assets.js';
import { BUILDERS as FURNITURE } from './assets_furniture.js';
import { BUILDERS as ROOMKIT } from './assets_room.js';
import { BUILDERS as EQUIPMENT } from './assets_equipment.js';
import { BUILDERS as CLUTTER } from './assets_clutter.js';
import { MATERIALS } from './tex.js';
import { ROOM, ENCLOSURE } from './lab.js';

const W = 1920, H = 1080, DEG = Math.PI / 180;
const Q = new URLSearchParams(location.search);
const MODE = Q.get('mode') || 'populate';
const FACING = { down: 0, right: Math.PI / 2, up: Math.PI, left: -Math.PI / 2 };
if (Q.get('tex') !== '0') MD.useMaterials(MATERIALS);   // procedural block, concrete, oak, epoxy, galvanized ... (?tex=0: flat colours)
const BUILDERS = { ...MD.BUILDERS, ...ASSET_BUILDERS, ...CLUTTER, ...EQUIPMENT, ...FURNITURE, ...ROOMKIT };   // later modules win (benchScale: equipment's, pineTable: furniture's)
const overlay = document.getElementById('overlay');

const renderer = new THREE.WebGLRenderer({ antialias: Q.get('aa') !== '0', preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = Q.get('shadow') !== '0';
renderer.shadowMap.type = Q.get('soft') === '0' ? THREE.PCFShadowMap : THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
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
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.02;
scene.add(sun, sun.target);
const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 200);
// ambient occlusion (GTAO; ?ao=0 to skip): darkens corners, the floor under furniture and between packed objects, as room light does
let composer = null;
if (Q.get('ao') !== '0') {   // on by default; ?ao=0 turns it off
  composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  const ao = new GTAOPass(scene, camera, W, H);
  ao.output = GTAOPass.OUTPUT.Default;
  ao.blendIntensity = +(Q.get('aoi') || 0.85);
  ao.updateGtaoMaterial({ radius: +(Q.get('aor') || 0.35), distanceExponent: 1.5, thickness: 1.0, scale: 1.0, samples: +(Q.get('aos') || 12), distanceFallOff: 1.0 });
  ao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 8 });
  composer.addPass(ao);
  composer.addPass(new OutputPass());
}
const draw = () => (composer ? composer.render() : renderer.render(scene, camera));

const v2 = (x, y) => new THREE.Vector2(x, y);
function div(cls, html, parent = overlay) { const d = document.createElement('div'); d.className = cls; d.innerHTML = html; parent.appendChild(d); return d; }
const ease = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u));
const easeOutBack = (u) => { const c1 = 1.4, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2); };

// ------------------------------------------------------------------ the empty room (walls, floor, doors, built-ins)
const WALLS = [];
const wallMats = () => [MD.mat('wall'), MD.mat('wall'), MD.mat('wallTop'), MD.mat('wall'), MD.mat('wall'), MD.mat('wall')];
function slab(group, a, dir, n, s0, s1, t, y0, y1, mats) {
  const len = s1 - s0;
  if (len <= 0.001 || y1 - y0 <= 0.001) return;
  const m = new THREE.Mesh(new THREE.BoxGeometry(len, y1 - y0, t), mats);
  m.position.set(a.x + dir.x * (s0 + len / 2) + n.x * t / 2, (y0 + y1) / 2, a.y + dir.y * (s0 + len / 2) + n.y * t / 2);
  m.rotation.y = Math.atan2(-dir.y, dir.x);
  m.castShadow = true; m.receiveShadow = true;
  group.add(m);
}
function buildWall(w) {
  const a = v2(...w.a), b = v2(...w.b), n = v2(...w.n), len = a.distanceTo(b), dir = b.clone().sub(a).normalize();
  const t = w.t ?? ROOM.wallT, h = w.h ?? ROOM.h;
  const full = new THREE.Group(), curb = new THREE.Group();
  let s = 0;
  // the closet's own door (page-bottom wall, inside CB158) isn't the lab's: leave that stretch of wall solid
  const ops = (w.openings || []).filter((o) => !(w.n[1] === 1 && a.x + o.to <= ROOM.blocked[0].x1 + 1e-6 && w.a[0] === 0));
  for (const o of ops.slice().sort((p, q) => p.from - q.from)) {
    slab(full, a, dir, n, s, o.from, t, 0, h, wallMats());
    slab(curb, a, dir, n, s, o.from, t, 0, ROOM.curb, wallMats());
    slab(full, a, dir, n, o.from, o.to, t, 2.13, h, wallMats());
    const door = Array(6).fill(MD.mat('door'));
    slab(full, a, dir, n, o.from + 0.03, o.to - 0.03, 0.045, 0, 2.11, door);
    // hollow-metal frame: two jambs and a head standing 2 cm proud of the room-side face (n points out of the room)
    const frame = (s0, s1, y0, y1) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(s1 - s0, y1 - y0, 0.02), MD.mat('doorFrame'));
      m.position.set(a.x + dir.x * (s0 + s1) / 2 - n.x * 0.01, (y0 + y1) / 2, a.y + dir.y * (s0 + s1) / 2 - n.y * 0.01);
      m.rotation.y = Math.atan2(-dir.y, dir.x); m.castShadow = true; m.receiveShadow = true; full.add(m);
    };
    frame(o.from - 0.05, o.from + 0.02, 0, 2.18); frame(o.to - 0.02, o.to + 0.05, 0, 2.18); frame(o.from - 0.05, o.to + 0.05, 2.11, 2.18);
    slab(curb, a, dir, n, o.from + 0.03, o.to - 0.03, 0.045, 0, ROOM.curb, door);
    s = o.to;
  }
  slab(full, a, dir, n, s, len, t, 0, h, wallMats());
  slab(curb, a, dir, n, s, len, t, 0, ROOM.curb, wallMats());
  scene.add(full, curb);
  curb.visible = false;
  WALLS.push({ full, curb, a, b, n, closet: !!w.closet });
}
function buildRoom() {
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(ROOM.w + 2 * ROOM.wallT, ROOM.l + 2 * ROOM.wallT), MD.mat('floor'));
  fl.rotation.x = -Math.PI / 2; fl.position.set(ROOM.w / 2, 0, ROOM.l / 2); fl.receiveShadow = true;
  scene.add(fl);
  for (const w of ROOM.walls) buildWall(w);
  for (const p of ROOM.pilasters || []) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(p.x1 - p.x0, ROOM.h, p.y1 - p.y0), wallMats());
    m.position.set((p.x0 + p.x1) / 2, ROOM.h / 2, (p.y0 + p.y1) / 2); m.castShadow = true; m.receiveShadow = true;
    const curb = new THREE.Mesh(new THREE.BoxGeometry(p.x1 - p.x0, ROOM.curb, p.y1 - p.y0), wallMats());
    curb.position.set((p.x0 + p.x1) / 2, ROOM.curb / 2, (p.y0 + p.y1) / 2); curb.visible = false;
    scene.add(m, curb);
    const nx = p.x1 >= ROOM.w - 1e-3 ? 1 : p.x0 <= 1e-3 ? -1 : 0, nz = p.y1 >= ROOM.l - 1e-3 ? 1 : p.y0 <= 1e-3 ? -1 : 0;
    WALLS.push({ full: m, curb, a: v2(nx > 0 ? ROOM.w : 0, nz > 0 ? ROOM.l : 0), n: v2(nx, nz), closet: false });
  }
  for (const c of ROOM.columns || []) { const g = MD.column({ s: c.s, h: ROOM.h }); g.position.set(c.x, 0, c.y); scene.add(g); }
  for (const r of ROOM.blocked || []) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(r.x1 - r.x0, 0.02, r.y1 - r.y0), MD.mat('wallTop'));
    m.position.set((r.x0 + r.x1) / 2, ROOM.curb + 0.01, (r.y0 + r.y1) / 2);
    scene.add(m);
    buildCloset(r);
  }
}
// Closet CB158 is not part of the lab: from the lab's side it is just wall. Seen from above it is drawn as what it is,
// a solid block of wall, for the empty room at the start; then it turns see-through (faint faces and its edges), so
// that the PiPER corner behind it stays in view. It only shows when the closet's walls are cut away (views from
// above); from inside the room the walls themselves are the closet.
const CLOSET = { solid: null, ghost: null, edges: null, mats: [], u: 0, shown: false, top: null };
function buildCloset(r) {
  const w = r.x1 - r.x0, d = r.y1 - r.y0, h = ROOM.h;
  const geo = new THREE.BoxGeometry(w, h, d);
  CLOSET.mats = [MD.mat('wall'), MD.mat('wall'), MD.mat('wallTop'), MD.mat('wall'), MD.mat('wall'), MD.mat('wall')].map((m) => { const c = m.clone(); c.transparent = true; return c; });
  CLOSET.solid = new THREE.Mesh(geo, CLOSET.mats);
  CLOSET.solid.castShadow = true; CLOSET.solid.receiveShadow = true;
  CLOSET.ghost = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.8, transparent: true, opacity: 0, depthWrite: false }));
  CLOSET.edges = new THREE.LineSegments(new THREE.EdgesGeometry(geo), new THREE.LineBasicMaterial({ color: 0x334155, transparent: true, opacity: 0, depthWrite: false }));
  CLOSET.ghost.renderOrder = 4; CLOSET.edges.renderOrder = 5;
  for (const m of [CLOSET.solid, CLOSET.ghost, CLOSET.edges]) { m.position.set((r.x0 + r.x1) / 2, h / 2, (r.y0 + r.y1) / 2); scene.add(m); }
  CLOSET.top = new THREE.Vector3((r.x0 + r.x1) / 2, h, (r.y0 + r.y1) / 2);
  setCloset(0);
}
// u = 0: a solid block of wall; u = 1: see-through (faces at 12 %, edges at 55 %)
function setCloset(u) {
  if (!CLOSET.solid) return;
  CLOSET.u = u;
  const a = 1 - u;
  for (const m of CLOSET.mats) { m.opacity = a; m.depthWrite = a > 0.98; }
  CLOSET.solid.castShadow = a > 0.5;
  CLOSET.ghost.material.opacity = 0.12 * u;
  CLOSET.edges.material.opacity = 0.55 * u;
  showCloset(CLOSET.shown);
}
function showCloset(on) {
  if (!CLOSET.solid) return;
  CLOSET.shown = on;
  CLOSET.solid.visible = on && CLOSET.u < 0.99;
  CLOSET.ghost.visible = CLOSET.edges.visible = on && CLOSET.u > 0.01;
}
const WALL_FIX = [];   // wall-mounted fixtures: hidden with the wall they hang on when it is cut down
function updateCutaway(camPos) {
  const c = v2(camPos.x, camPos.z);
  for (const f of WALL_FIX) f.g.visible = true;
  let closetCut = false;
  for (const w of WALLS) {
    const cut = c.clone().sub(w.a).dot(w.n) > 0.01 || (w.closet && camPos.y > 5);   // closet walls only for the high views
    w.full.visible = !cut; w.curb.visible = cut;
    if (w.closet && cut) { closetCut = true; w.curb.visible = CLOSET.u > 0.5; }   // inside the solid block: hidden
    if (cut && w.b) {
      const dir = w.b.clone().sub(w.a), len = dir.length();
      dir.normalize();
      for (const f of WALL_FIX) {
        const d = f.p.clone().sub(w.a);
        if (Math.abs(d.dot(w.n)) < 0.4 && d.dot(dir) > -0.3 && d.dot(dir) < len + 0.3) f.g.visible = false;
      }
    }
  }
  showCloset(closetCut);
}

// ------------------------------------------------------------------ the enclosure (an asset: it rises in the animation)
// galvanized panels and strip doors from models.js; MD.enclosureCutaway() cuts its faces down per view
let ENC = null;
function buildEnclosure() {
  ENC = MD.enclosure(ENCLOSURE);
  return ENC;
}

// ------------------------------------------------------------------ assets
const loader = new GLTFLoader();
const GLB = new Map();
async function glb(url) {
  if (!GLB.has(url)) GLB.set(url, loader.loadAsync(url).then((g) => g.scene));
  return (await GLB.get(url)).clone(true);
}
async function buildItem(it) {
  let obj;
  if (it.glb) {
    const raw = await glb(it.glb);
    const holder = new THREE.Group();
    if (it.up === 'z') raw.rotation.x = -Math.PI / 2;
    raw.rotation.y = (it.glbYaw || 0) * DEG;
    holder.add(raw);
    holder.updateMatrixWorld(true);
    let bb = new THREE.Box3().setFromObject(holder);
    if (it.fit) {   // scale (uniformly, or per axis with fitAxes) to the measured size [w, h, d]
      const sz = bb.getSize(new THREE.Vector3());
      if (it.fitAxes) raw.scale.multiply(new THREE.Vector3(it.fit[0] / sz.x, it.fit[1] / sz.y, it.fit[2] / sz.z));
      else { const k = Math.min(it.fit[0] / sz.x, it.fit[1] / sz.y, it.fit[2] / sz.z); raw.scale.multiplyScalar(k); }
      holder.updateMatrixWorld(true);
      bb = new THREE.Box3().setFromObject(holder);
    } else if (it.scale) { raw.scale.multiplyScalar(it.scale); holder.updateMatrixWorld(true); bb = new THREE.Box3().setFromObject(holder); }
    const c = bb.getCenter(new THREE.Vector3());
    raw.position.x -= c.x; raw.position.z -= c.z; raw.position.y -= bb.min.y;
    const tints = it.tint ? (typeof it.tint === 'string' ? { '*': it.tint } : it.tint) : null;
    raw.traverse((o) => {
      if (!o.isMesh) return;
      o.castShadow = true; o.receiveShadow = true;
      if (tints) {
        const nm = (o.name || '').toLowerCase().replace(/_/g, ' ');   // GLTFLoader turns spaces in node names into underscores
        const key = Object.keys(tints).find((k) => k !== '*' && nm.includes(k.toLowerCase())) || (tints['*'] ? '*' : null);
        if (key) { o.material = o.material.clone(); o.material.color = new THREE.Color(tints[key]); if (o.material.map) o.material.map = null; o.material.metalness = Math.min(o.material.metalness ?? 0, 0.3); }
      }
    });
    obj = holder;
  } else if (it.kind === 'enclosure') {
    obj = buildEnclosure();
  } else {
    const f = BUILDERS[it.kind];
    if (!f) { console.error('no builder', it.kind, it.id); obj = new THREE.Group(); } else obj = f(it.opts || {});
    if (it.scale) obj.scale.setScalar(it.scale);
  }
  const g = new THREE.Group();
  g.add(obj);
  for (const d of it.decals || []) g.add(decal(obj, d));
  for (const p of it.parts || []) {
    const sub = await buildItem({ ...p, x: 0, y: 0 });
    sub.position.set(p.dx || 0, p.elev || 0, p.dz || 0);
    sub.rotation.y = (p.rot || 0) * DEG;
    g.add(sub);
  }
  if (it.kind !== 'enclosure') { g.position.set(it.x ?? 0, it.elev || 0, it.y ?? 0); g.rotation.y = FACING[it.facing || 'down'] + (it.rot || 0) * DEG; }
  return g;
}


// decal {src, w, h, x = 0, y = h/2 (centre height), z = 'front' (just in front of the object's bounding box) | number,
//        ry = 0 (deg), rough = 0.5}: a photo texture cut from the walk (populate/phototex.py) on the object's face
const TEXL = new THREE.TextureLoader();
const DECAL_TEX = new Map();
const PENDING = [];
function decal(obj, d) {
  if (!DECAL_TEX.has(d.src)) {
    const t = TEXL.load('../populate/' + d.src);
    t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    DECAL_TEX.set(d.src, t);
    PENDING.push(new Promise((r) => { const iv = setInterval(() => { if (t.image && t.image.complete !== false) { clearInterval(iv); r(); } }, 20); }));
  }
  obj.updateMatrixWorld(true);
  const bb = new THREE.Box3().setFromObject(obj);
  const m = new THREE.MeshStandardMaterial({ map: DECAL_TEX.get(d.src), roughness: d.rough ?? 0.5, metalness: 0, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(d.w, d.h), m);
  mesh.position.set(d.x ?? 0, d.y ?? d.h / 2, d.z === undefined || d.z === 'front' ? bb.max.z + 0.002 : d.z);
  mesh.rotation.y = (d.ry || 0) * DEG;
  mesh.receiveShadow = true;
  return mesh;
}

// one mesh per material per object: SwiftShader's cost is mostly draw calls, and the objects never deform
function mergeItem(g) {
  g.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(g.matrixWorld).invert();
  const groups = new Map(), drop = [];
  g.traverse((o) => {
    if (!o.isMesh || o.isInstancedMesh || !o.visible) return;
    const m = o.material;
    if (Array.isArray(m)) return;
    const geo = (o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone());
    for (const k of Object.keys(geo.attributes)) if (k !== 'position' && k !== 'normal' && k !== 'uv' && !(k === 'color' && m.vertexColors)) geo.deleteAttribute(k);
    if (!geo.attributes.normal) geo.computeVertexNormals();
    if (!geo.attributes.uv) geo.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(geo.attributes.position.count * 2), 2));
    for (const k of Object.keys(geo.morphAttributes)) delete geo.morphAttributes[k];
    geo.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld));
    const key = m.uuid;
    if (!groups.has(key)) groups.set(key, { m, geos: [] });
    groups.get(key).geos.push(geo);
    drop.push(o);
  });
  if (drop.length < 2) return g;
  for (const o of drop) o.parent.remove(o);
  for (const { m, geos } of groups.values()) {
    const merged = geos.length === 1 ? geos[0] : mergeGeometries(geos, false);
    if (!merged) continue;
    const mesh = new THREE.Mesh(merged, m);
    mesh.castShadow = true; mesh.receiveShadow = true;
    if (m.transparent) mesh.renderOrder = 3;
    g.add(mesh);
  }
  // drop now-empty groups
  const empty = [];
  g.traverse((o) => { if (o !== g && o.isGroup && o.children.length === 0) empty.push(o); });
  for (const o of empty) o.parent && o.parent.remove(o);
  return g;
}

// ------------------------------------------------------------------ inventory and the timeline
const INV = await (await fetch('../populate/inventory.json')).json();
buildRoom();
const CEILING_FIX = [];   // fixtures on the enclosure's ceiling: hidden with it in the views from above
for (const f of INV.fixtures) {
  const g = await buildItem(f); scene.add(g); mergeItem(g); g.userData.fixture = f.name;
  if (/enclosure ceiling/.test(f.name)) CEILING_FIX.push(g);
  if (['wallBoard', 'towelDispenser', 'fireAlarm', 'wallSign', 'disconnect', 'hook', 'shutter', 'wallPipes'].includes(f.kind)) WALL_FIX.push({ g, p: v2(f.x, f.y) });
}
const ITEMS = [];
for (const it of INV.items) {
  const g = await buildItem(it);
  g.userData.base = g.position.clone();
  scene.add(g);
  if (Q.get('merge') !== '0') {
    if (it.kind === 'enclosure') for (const part of [...ENC.userData.faces.flatMap((f) => [f.full, f.cut]), ENC.userData.roof]) { const v = part.visible; part.visible = true; mergeItem(part); part.visible = v; }
    else mergeItem(g);
  }
  const bb = new THREE.Box3().setFromObject(g);
  ITEMS.push({ it, g, bb, size: bb.getSize(new THREE.Vector3()).length() });
}
if (ENC) ENC.userData.withRoof = CEILING_FIX;
// world-space boxes of every object and fixture, for checking the layout against the walk (populate/still.mjs BOXES=...)
const FIXBOX = [];
scene.traverse((o) => { if (o.userData?.fixture) FIXBOX.push({ name: o.userData.fixture, box: new THREE.Box3().setFromObject(o) }); });
window.BOXES = () => [...ITEMS.map((x) => ({ name: x.it.name, group: x.it.group, kind: x.it.kind || x.it.glb, box: [x.bb.min.toArray(), x.bb.max.toArray()] })),
  ...FIXBOX.map((f) => ({ name: f.name, group: 'fixture', box: [f.box.min.toArray(), f.box.max.toArray()] }))];
await Promise.all(PENDING);   // decal photos loaded before the first frame
const GROUPS = INV.groups.map((gr) => ({ ...gr, items: ITEMS.filter((x) => x.it.group === gr.id) }));
for (const x of ITEMS) if (!GROUPS.find((gr) => gr.id === x.it.group)) console.error('item in unknown group', x.it.id, x.it.group);

// timeline: per group, the camera moves (1.4 s), then its items drop in, big ones first; each waits for the one before
const TL = { intro: 4.0, move: 1.5, after: 0.8, outro: 7.5 };
let t = TL.intro;
for (const gr of GROUPS) {
  gr.tMove = t;
  t += TL.move;
  gr.items.sort((p, q) => (p.it.seq ?? 0) - (q.it.seq ?? 0) || q.size - p.size);
  for (const x of gr.items) {
    x.tIn = t;
    const big = x.size > 1.2 || x.it.label;
    t += big ? 0.55 : x.size > 0.45 ? 0.2 : 0.09;
  }
  gr.tEnd = t + 0.5;
  t += TL.after;
}
const DURATION = t + TL.outro;

function groupView(gr) {
  if (gr.cam) return { pos: new THREE.Vector3(...gr.cam), at: new THREE.Vector3(...gr.at), fov: gr.fov || 42 };
  const bb = new THREE.Box3();
  for (const x of gr.items) bb.union(x.bb);
  const c = bb.getCenter(new THREE.Vector3()), s = bb.getSize(new THREE.Vector3());
  const r = Math.max(1.6, 0.75 * Math.hypot(s.x, s.z) + 0.6 * s.y);
  const az = (gr.az ?? 30) * DEG, el = (gr.el ?? 35) * DEG;
  return { pos: new THREE.Vector3(c.x + r * Math.cos(el) * Math.sin(az), c.y + r * Math.sin(el), c.z + r * Math.cos(el) * Math.cos(az)), at: c, fov: gr.fov || 42 };
}
const OVER = { pos: new THREE.Vector3(ROOM.w / 2 + 10.2, 12.2, ROOM.l / 2 + 11.2), at: new THREE.Vector3(ROOM.w / 2 - 0.3, 0.9, ROOM.l / 2 - 0.1), fov: 34 };
for (const gr of GROUPS) gr.view = groupView(gr);

const WIDE = { pos: new THREE.Vector3(ROOM.w / 2 + 8.6, 10.6, ROOM.l / 2 + 9.6), at: new THREE.Vector3(ROOM.w / 2 - 0.2, 0.7, ROOM.l / 2 - 0.1), fov: 36 };
function camAt(time) {
  if (Q.get('cam') === 'wide') return WIDE;    // one fixed view of the whole room (for the GIF: only what changes is stored)
  if (time < TL.intro) {   // slow push over the empty room
    const u = time / TL.intro;
    const a = (-12 + 10 * u) * DEG, base = OVER.pos.clone().sub(OVER.at);
    const p = base.applyAxisAngle(new THREE.Vector3(0, 1, 0), a).add(OVER.at);
    return { pos: p, at: OVER.at, fov: OVER.fov };
  }
  let prev = { pos: OVER.pos.clone().sub(OVER.at).applyAxisAngle(new THREE.Vector3(0, 1, 0), -2 * DEG).add(OVER.at), at: OVER.at, fov: OVER.fov };
  for (const gr of GROUPS) {
    if (time < gr.tMove + TL.move) {
      const u = ease((time - gr.tMove) / TL.move);
      return { pos: prev.pos.clone().lerp(gr.view.pos, u), at: prev.at.clone().lerp(gr.view.at, u), fov: prev.fov + (gr.view.fov - prev.fov) * u };
    }
    const next = GROUPS[GROUPS.indexOf(gr) + 1];
    const tEnd = next ? next.tMove : DURATION - TL.outro;
    if (time < tEnd) {   // drift slowly while the group fills
      const u = (time - gr.tMove - TL.move) / Math.max(1, tEnd - gr.tMove - TL.move);
      const p = gr.view.pos.clone().sub(gr.view.at).applyAxisAngle(new THREE.Vector3(0, 1, 0), (gr.drift ?? 6) * DEG * u).add(gr.view.at);
      return { pos: p, at: gr.view.at, fov: gr.view.fov };
    }
    const p = gr.view.pos.clone().sub(gr.view.at).applyAxisAngle(new THREE.Vector3(0, 1, 0), (gr.drift ?? 6) * DEG).add(gr.view.at);
    prev = { pos: p, at: gr.view.at, fov: gr.view.fov };
  }
  const u = ease((time - (DURATION - TL.outro)) / 1.8), w = (time - (DURATION - TL.outro)) / TL.outro;
  const end = OVER.pos.clone().sub(OVER.at).applyAxisAngle(new THREE.Vector3(0, 1, 0), (-25 + 40 * w) * DEG).add(OVER.at);
  return { pos: prev.pos.clone().lerp(end, u), at: prev.at.clone().lerp(OVER.at, u), fov: prev.fov + (OVER.fov - prev.fov) * u };
}

// ------------------------------------------------------------------ overlay
const style = document.createElement('style');
style.textContent = `
 .ttl{position:absolute;left:44px;top:30px;font-size:46px;font-weight:900;color:#0f172a;text-shadow:0 2px 10px rgba(255,255,255,.9)}
 .sub{position:absolute;left:46px;top:88px;font-size:32px;color:#334155;text-shadow:0 2px 8px rgba(255,255,255,.9)}
 .cnt{position:absolute;right:44px;top:30px;text-align:right;font-size:34px;font-weight:700;color:#0f172a;background:rgba(255,255,255,.88);border-radius:12px;padding:8px 18px;line-height:44px}
 .cnt small{display:block;font-size:24px;font-weight:400;color:#475569;line-height:30px}
 .cap{position:absolute;left:0;right:0;bottom:0;padding:16px 48px 22px;background:linear-gradient(rgba(15,23,42,0),rgba(15,23,42,.86) 24%);color:#fff}
 .cap .g{font-size:44px;font-weight:900;line-height:56px}
 .cap .l{font-size:32px;line-height:44px;color:#e5e7eb;white-space:nowrap;overflow:hidden}
 .cap .l b{color:#fde68a}
 .tag{display:inline-block;font-size:26px;font-weight:700;border-radius:8px;padding:0 10px;margin-left:12px;vertical-align:4px;line-height:36px}
 .tag.cad{background:#2563eb}.tag.new{background:#0d9488}.tag.tour{background:#64748b}.tag.est{background:#b45309}
 .pip{position:absolute;right:40px;bottom:150px;width:420px;height:236px;border:4px solid #fff;border-radius:10px;overflow:hidden;box-shadow:0 6px 22px rgba(0,0,0,.28);background:#000}
 .pip img{width:100%;height:100%;display:block}
 .pip span{position:absolute;left:0;top:0;background:rgba(15,23,42,.82);color:#fde68a;font-size:22px;font-weight:700;padding:2px 10px 4px;border-bottom-right-radius:8px}
 .big{position:absolute;left:50%;transform:translateX(-50%);top:118px;text-align:center;background:rgba(255,255,255,.9);border-radius:18px;padding:14px 40px 18px;box-shadow:0 4px 18px rgba(0,0,0,.12);white-space:nowrap}
 .big .a{font-size:64px;font-weight:900;color:#0f172a}
 .big .b{font-size:34px;font-weight:700;color:#1e293b}
 .clo{position:absolute;transform:translate(-50%,-50%);text-align:center;font-size:30px;font-weight:800;color:#fff;background:rgba(30,41,59,.84);border-radius:10px;padding:6px 16px 8px;white-space:nowrap;line-height:36px}
 .clo small{display:block;font-size:22px;font-weight:500;color:#e2e8f0;line-height:28px}
`;
document.head.appendChild(style);
const UI = {};
async function setupOverlay() {
  UI.ttl = div('ttl', INV.meta.title);
  UI.sub = div('sub', INV.meta.subtitle);
  UI.cnt = div('cnt', '');
  UI.cap = div('cap', '');
  UI.big = div('big', '');
  UI.clo = div('clo', 'CB158<small>a closet, not part of the lab</small>');
  // the walk's own photo of each area, preloaded so that every frame shows it from the first
  UI.pip = {};
  for (const gr of GROUPS.filter((g) => g.photo)) {
    const box = div('pip', `<img src="../populate/photos/${gr.photo.frame}.jpg"><span>the walk, ${gr.photo.t}</span>`);
    box.style.opacity = 0;
    await box.querySelector('img').decode();
    UI.pip[gr.id] = box;
  }
}
const nCad = ITEMS.filter((x) => x.it.source && x.it.source.cad).length;
function overlayAt(time) {
  const placed = ITEMS.filter((x) => time >= x.tIn).length;
  UI.cnt.innerHTML = `${placed} / ${ITEMS.length} objects<small>${ITEMS.filter((x) => time >= x.tIn && x.it.source && x.it.source.cad).length} from the lab's CAD and vendor files</small>`;
  let html = '';
  const gr = GROUPS.find((g) => time >= g.tMove && time < (GROUPS[GROUPS.indexOf(g) + 1]?.tMove ?? DURATION - TL.outro));
  if (gr) {
    const cur = [...gr.items].reverse().find((x) => time >= x.tIn && (x.it.label || x.size > 1.2));
    let line = gr.sub || '';
    if (cur && time < cur.tIn + 2.2) {
      const s = cur.it.source || {};
      line = `<b>${cur.it.name}</b>${s.cad ? `<span class="tag cad">${s.label}</span>` : s.label === 'lab-tour model' ? '<span class="tag tour">lab-tour model</span>' : '<span class="tag new">new model</span>'}${cur.it.est ? '<span class="tag est">≈ position</span>' : ''}`;
    }
    html = `<div class="g">${gr.title}</div><div class="l">${line}</div>`;
  }
  UI.cap.innerHTML = html;
  UI.cap.style.display = html ? 'block' : 'none';
  for (const [id, box] of Object.entries(UI.pip)) {
    const g = GROUPS.find((x) => x.id === id), next = GROUPS[GROUPS.indexOf(g) + 1];
    const t0 = g.tMove + TL.move * 0.6, t1 = next ? next.tMove : DURATION - TL.outro;
    box.style.opacity = Math.max(0, Math.min(1, (time - t0) / 0.4, (t1 - time) / 0.4));
  }
  placeClosetLabel(Math.min(1, time / 0.5) * Math.min(1, (CLOSET_FADE + 1.0 - time) / 0.6));
  if (time < TL.intro) {
    const o = Math.min(1, time / 0.6) * Math.min(1, (TL.intro - time) / 0.6);
    UI.big.innerHTML = `<div class="a">${INV.meta.introA}</div><div class="b">${INV.meta.introB}</div>`;
    UI.big.style.opacity = o; UI.big.style.display = 'block';
  } else if (time > DURATION - TL.outro + 1.8) {
    const o = Math.min(1, (time - (DURATION - TL.outro + 1.8)) / 0.8);
    UI.big.innerHTML = `<div class="a">${ITEMS.length} objects</div><div class="b">${nCad} from the lab's own CAD and vendor files · ${ITEMS.length - nCad} modelled from the walk</div>`;
    UI.big.style.opacity = o; UI.big.style.display = 'block';
    UI.cap.style.display = 'none';
  } else UI.big.style.display = 'none';
}

// the closet label sits over the block's top, as long as the block is drawn
function placeClosetLabel(o) {
  if (!UI.clo) return;
  camera.updateMatrixWorld(); camera.updateProjectionMatrix();
  const v = CLOSET.top.clone().project(camera);
  const on = o > 0.01 && CLOSET.shown && v.z < 1;
  UI.clo.style.display = on ? 'block' : 'none';
  if (!on) return;
  UI.clo.style.opacity = Math.max(0, Math.min(1, o));
  UI.clo.style.left = `${(v.x + 1) / 2 * W}px`; UI.clo.style.top = `${(1 - v.y) / 2 * H}px`;
}

// ------------------------------------------------------------------ one frame
// the closet is a solid block for the empty room, then turns see-through as the camera leaves the overview
const CLOSET_FADE = TL.intro - 0.4;
function frame(time) {
  setCloset(ease((time - CLOSET_FADE) / 1.6));
  for (const x of ITEMS) {
    const u = (time - x.tIn) / 0.45;
    if (u < 0) { x.g.visible = false; continue; }
    x.g.visible = true;
    const k = Math.min(1, u);
    const drop = x.it.wall ? 0 : 0.7 * (1 - easeOutBack(k));
    x.g.position.copy(x.g.userData.base);
    x.g.position.y += drop;
    const s = 0.6 + 0.4 * ease(k);
    x.g.scale.setScalar(x.it.kind === 'enclosure' ? 1 : s);
    if (x.it.kind === 'enclosure') x.g.scale.set(1, Math.max(0.02, ease(k)), 1);
  }
  const v = camAt(time);
  camera.position.copy(v.pos); camera.fov = v.fov; camera.updateProjectionMatrix(); camera.lookAt(v.at);
  updateCutaway(v.pos);
  MD.enclosureCutaway(ENC, v.pos, v.at);
  overlayAt(time);
  draw();
}

function still(view) {
  for (const x of ITEMS) { x.g.visible = MODE !== 'empty'; x.g.position.copy(x.g.userData.base); x.g.scale.setScalar(1); }
  setCloset(MODE === 'empty' ? 0 : 1);
  camera.position.copy(view.pos); camera.fov = view.fov; camera.updateProjectionMatrix(); camera.lookAt(view.at);
  updateCutaway(view.pos);
  MD.enclosureCutaway(ENC, view.pos);   // stills stand at full height unless seen from above, as in the room
  draw();
}


function shortName(n) {   // plan labels: up to the first bracket or comma, at most ~24 characters on a word boundary
  let t = n.split(/[(,"]/)[0].trim();
  if (t.length > 24) t = t.slice(0, 25).replace(/\s+\S*$/, '');
  return t;
}

// ------------------------------------------------------------------ lineup: one tile per asset, scaled to fit, true colours
async function lineup() {
  const pick = new Map();
  for (const x of ITEMS) {
    const key = x.it.glb || `${x.it.kind}:${x.it.opts?.kind || ''}`;
    if (x.it.kind === 'enclosure') continue;
    if (!pick.has(key) || (x.it.source.cad && !pick.get(key).it.source.cad)) pick.set(key, x);
  }
  const list = [...pick.values()].sort((a, b) => (b.it.source.cad - a.it.source.cad) || b.size - a.size);
  const cols = +(Q.get('cols') || 10), rows = Math.ceil(list.length / cols);
  const cw = W / cols, ch = (H - 120) / rows;
  renderer.setScissorTest(true);
  renderer.setClearColor(0xf3f4f6, 1);
  renderer.clear();
  for (const o of scene.children) if (!o.isLight) o.visible = false;
  const lbl = document.createElement('style');
  lbl.textContent = '.tile{position:absolute;font-size:15px;line-height:17px;font-weight:700;color:#111827;text-align:center;overflow:hidden}.tile b,.tile i{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;padding:0 4px}.tile i{font-style:normal;font-weight:400;color:#2563eb}.tile i.n{color:#0d9488}';
  document.head.appendChild(lbl);
  div('ttl', `${list.length} kinds of asset behind the ${ITEMS.length} objects`).style.top = '18px';
  for (const [k, x] of list.entries()) {
    const g = x.g;
    g.visible = true;
    g.position.set(0, 0, 0); g.rotation.set(0, 0, 0); g.scale.setScalar(1);
    g.updateMatrixWorld(true);
    const bb = new THREE.Box3().setFromObject(g), c = bb.getCenter(new THREE.Vector3()), sz = bb.getSize(new THREE.Vector3());
    const r = Math.max(sz.x, sz.y, sz.z);
    const cam = new THREE.PerspectiveCamera(28, cw / (ch - 34), r / 50, r * 50);
    cam.position.copy(c).add(new THREE.Vector3(0.75, 0.62, 1.25).normalize().multiplyScalar(r * 2.35)); cam.lookAt(c);
    const col = k % cols, row = Math.floor(k / cols);
    const x0 = col * cw, y0 = H - 100 - (row + 1) * ch + 34;
    renderer.setViewport(x0, y0, cw, ch - 34); renderer.setScissor(x0, y0, cw, ch - 34);
    renderer.render(scene, cam);
    g.visible = false;
    const t = document.createElement('div'); t.className = 'tile';
    Object.assign(t.style, { left: `${x0}px`, top: `${H - y0}px`, width: `${cw}px`, height: '34px' });
    const nm = x.it.name;
    t.innerHTML = `<b>${nm}</b><i class="${x.it.source.cad ? '' : 'n'}">${x.it.source.cad ? x.it.source.label : (x.it.source.label === 'lab-tour model' ? 'lab-tour model' : 'new model')}</i>`;
    overlay.appendChild(t);
  }
}

if (MODE === 'lineup') {
  await lineup();
  window.LAB = { ready: true };
} else if (MODE === 'populate') {
  await setupOverlay();
  window.LAB = { duration: DURATION, frame, ready: true, items: ITEMS.length, groups: GROUPS.map((g) => [g.id, g.tMove.toFixed(1)]), size: { width: W, height: H }, info: () => ({ calls: renderer.info.render.calls, tris: renderer.info.render.triangles, geos: renderer.info.memory.geometries }) };
} else if (MODE === 'plan') {
  const cam = new THREE.OrthographicCamera(-ROOM.w / 2 - 0.6, ROOM.w / 2 + 0.6, (ROOM.l / 2 + 0.4) * 1.0, -(ROOM.l / 2 + 0.4), 0.1, 50);
  const asp = W / H, span = ROOM.l + 0.8;
  Object.assign(cam, { left: -span * asp / 2, right: span * asp / 2, top: span / 2, bottom: -span / 2 });
  cam.position.set(ROOM.w / 2, 20, ROOM.l / 2); cam.up.set(0, 0, -1); cam.lookAt(ROOM.w / 2, 0, ROOM.l / 2); cam.updateProjectionMatrix();
  for (const w of WALLS) { w.full.visible = false; w.curb.visible = true; }
  setCloset(0); showCloset(true);   // the closet, solid: not part of the lab
  MD.enclosureCutaway(ENC, cam.position);
  renderer.render(scene, cam);
  const st = document.createElement('style');
  st.textContent = '.pl{position:absolute;font-size:17px;font-weight:700;color:#111827;background:rgba(255,255,255,.86);border-radius:6px;padding:1px 6px;white-space:nowrap;transform:translate(-50%,-50%)}.pl.cad{border:2px solid #2563eb}.pl.est{border:2px dashed #b45309}.ptl{position:absolute;left:40px;top:30px;font-size:34px;font-weight:900;color:#0f172a}.pst{position:absolute;left:40px;top:80px;font-size:24px;color:#334155;width:470px;line-height:32px}';
  document.head.appendChild(st);
  div('ptl', 'CB154, every object placed');
  div('pst', `${ITEMS.length} freestanding objects, from above. Labels: the biggest piece in each spot; <b style="color:#2563eb">blue</b> outline = the lab's own or vendor CAD; dashed = position estimated. Grid: 1 m. The atomizer enclosure is the frame at the top left.`);
  const g = new THREE.Group();
  const lm = new THREE.LineBasicMaterial({ color: 0x94a3b8, transparent: true, opacity: 0.35 });
  for (let x = 0; x <= ROOM.w; x += 1) g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(x, 3.5, 0), new THREE.Vector3(x, 3.5, ROOM.l)]), lm));
  for (let z = 0; z <= ROOM.l; z += 1) g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 3.5, z), new THREE.Vector3(ROOM.w, 3.5, z)]), lm));
  scene.add(g);
  renderer.render(scene, cam);
  // one label per neighbourhood: the biggest labelled object wins, the rest are left to the animation's captions
  const placed = [];
  for (const x of ITEMS.filter((x) => x.it.label && x.it.kind !== 'enclosure').sort((a, b) => b.size - a.size)) {
    const c = x.bb.getCenter(new THREE.Vector3());
    if (placed.some((q) => Math.hypot(q.x - c.x, q.z - c.z) < 0.75)) continue;
    placed.push(c);
    const v = c.clone().project(cam);
    const d = div(`pl${x.it.source.cad ? ' cad' : ''}${x.it.est ? ' est' : ''}`, x.it.short || shortName(x.it.name));
    d.style.left = `${(v.x + 1) / 2 * W}px`; d.style.top = `${(1 - v.y) / 2 * H}px`;
  }
  { const v = CLOSET.top.clone().project(cam); const d = div('pl', 'CB158<br><span style="font-weight:400">a closet, not part of the lab</span>'); Object.assign(d.style, { left: `${(v.x + 1) / 2 * W}px`, top: `${(1 - v.y) / 2 * H}px`, textAlign: 'center', background: 'rgba(30,41,59,.84)', color: '#fff' }); }
  window.LAB = { ready: true };
} else {
  const view = MODE === 'view'
    ? { pos: new THREE.Vector3(...Q.get('cam').split(',').map(Number)), at: new THREE.Vector3(...Q.get('at').split(',').map(Number)), fov: +(Q.get('fov') || 60) }
    : OVER;
  still(view);
  // pose({pos, R, fovY}): a walk frame's solved camera (populate/register.py): R is OpenCV's world-to-camera rotation
  // (rows: camera right, down, forward in world axes), so roll is kept too; nothing is cut away
  const pose = ({ pos, R, fovY }) => {
    for (const x of ITEMS) { x.g.visible = true; x.g.position.copy(x.g.userData.base); x.g.scale.setScalar(1); }
    const m = new THREE.Matrix4().makeBasis(new THREE.Vector3(...R[0]), new THREE.Vector3(...R[1]).negate(), new THREE.Vector3(...R[2]).negate());
    camera.position.set(...pos); camera.quaternion.setFromRotationMatrix(m);
    camera.fov = fovY; camera.near = 0.03; camera.updateProjectionMatrix();
    updateCutaway(camera.position);
    MD.enclosureCutaway(ENC, camera.position);
    draw();
  };
  window.LAB = { ready: true, pose, view: (pos, at, fov = 50) => still({ pos: new THREE.Vector3(...pos), at: new THREE.Vector3(...at), fov }) };
}
window.READY = true;
