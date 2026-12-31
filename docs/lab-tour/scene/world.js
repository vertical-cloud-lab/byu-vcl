// The walk-based CB154 (../populate/inventory.json) built into a three.js scene: the empty room (walls with door frames,
// the pilasters, the pillar, closet CB158), the atomizer enclosure, the built-in fixtures and every freestanding object.
// populate.js (the room filling up) and main.js (the labelled overview, floor plan, tour and two-phone walk) both draw it:
//   const world = await createWorld(scene);   // then world.updateCutaway(cameraPosition) before each render
// Returns { INV, ITEMS: [{ it, g, bb, size }], FIXTURES: [{ it, g }], WALLS, CLOSET, setCloset, showCloset, updateCutaway,
// ENC, buildItem }.
// The caller sets up the renderer and the lights, and calls MD.useMaterials(MATERIALS) first for the textured look.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import * as MD from './models.js';
import { ASSET_BUILDERS } from './assets.js';
import { BUILDERS as FURNITURE } from './assets_furniture.js';
import { BUILDERS as ROOMKIT } from './assets_room.js';
import { BUILDERS as EQUIPMENT } from './assets_equipment.js';
import { BUILDERS as CLUTTER } from './assets_clutter.js';
import { ROOM, ENCLOSURE } from './lab.js';

const DEG = Math.PI / 180;
export const FACING = { down: 0, right: Math.PI / 2, up: Math.PI, left: -Math.PI / 2 };
export const BUILDERS = { ...MD.BUILDERS, ...ASSET_BUILDERS, ...CLUTTER, ...EQUIPMENT, ...FURNITURE, ...ROOMKIT };   // later modules win (benchScale: equipment's, pineTable: furniture's)
const v2 = (x, y) => new THREE.Vector2(x, y);

// ------------------------------------------------------------------ the floor at the rePowder, from the refined model
// The sidecar (../populate/assets/repowder_refined.json, written by ../populate/build_repowder.py from the export at the
// commit build_assets.py pins) carries Audrey's readings in Mark A's frame: mm, x to the operator's right, y back into
// the machine, z up. Each builder below draws in that frame turned into the item's (X = x, Y = z, Z = -y, meters), so
// the item stands at Mark A and faces the operator like the machine (facing 'down' = the machine's front to page-down).
const SIDECARS = new Map();
function sidecar(url) {
  if (!SIDECARS.has(url)) SIDECARS.set(url, fetch(url).then((r) => { if (!r.ok) throw new Error(`${url}: ${r.status} (run populate/build_assets.py)`); return r.json(); }));
  return SIDECARS.get(url);
}
const mm = (v) => v / 1000;
// a box from Mark A mm bounds [x0, x1, y0, y1, z0, z1]
function markABox(b, material) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(mm(b[1] - b[0]), mm(b[5] - b[4]), mm(b[3] - b[2])), material);
  m.position.set(mm(b[0] + b[1]) / 2, mm(b[4] + b[5]) / 2, -mm(b[2] + b[3]) / 2);
  m.castShadow = false; m.receiveShadow = true;
  return m;
}
// dashes along a closed outline (Mark A mm, [[x, y], ...]) at height z: thin raised strips, which read at any distance
// (lines are 1 px in WebGL). dashed = the outline is estimated, as everywhere in the tour.
function dashedOutline(pts, z, material, { dash = 90, gap = 60, w = 22, h = 1.6 } = {}) {
  const g = new THREE.Group();
  for (let i = 0; i < pts.length; i++) {
    const [ax, ay] = pts[i], [bx, by] = pts[(i + 1) % pts.length];
    const len = Math.hypot(bx - ax, by - ay), ux = (bx - ax) / len, uy = (by - ay) / len;
    for (let s = 0; s < len - 1; s += dash + gap) {
      const e = Math.min(len, s + dash), c = (s + e) / 2;
      const m = new THREE.Mesh(new THREE.BoxGeometry(mm(e - s), mm(h), mm(w)), material);
      m.position.set(mm(ax + ux * c), mm(z + h / 2), -mm(ay + uy * c));
      m.rotation.y = Math.atan2(uy, ux);
      g.add(m);
    }
  }
  return g;
}
const MARK_A_KINDS = {
  // the antistatic mat, 8.86 mm thick (measured); where its edges are is assumed (open), so they are drawn dashed
  repowderMat(sc, { color = '#3f444b' } = {}) {
    const g = new THREE.Group();
    const [x0, x1, y0, y1] = sc.dims['room.mat'].value, t = sc.dims['room.mat_t'].value;
    g.add(markABox([x0, x1, y0, y1, 0, t], new THREE.MeshStandardMaterial({ color, roughness: 0.92, metalness: 0 })));
    g.add(dashedOutline([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], t, new THREE.MeshStandardMaterial({ color: '#f1f5f9', roughness: 0.6 })));
    return g;
  },
  // the walkway line, 400 mm in front of Mark A (measured): nothing fixed may stand beyond it. x0/x1 (mm from Mark A)
  // clip it to the tour's own walls; Mark A itself, the taped mark on the bare concrete under the cone's axis
  repowderWalkway(sc, { x0 = sc.dims['room.wall_left_x'].value, x1 = sc.dims['room.wall_right_x'].value } = {}) {
    const g = new THREE.Group();
    const y = sc.dims['room.walkway_y'].value, lb = sc.room_parts_box.room_walkway_line, wd = lb[3] - lb[2];
    const t = sc.dims['room.mat_t'].value + 1.5;   // it crosses the mat: sit just above it
    g.add(markABox([x0, x1, y - wd, y, 0.5, t], new THREE.MeshStandardMaterial({ color: '#d91f1a', roughness: 0.55 })));
    const mb = sc.room_parts_box.room_mark_a, tape = new THREE.MeshStandardMaterial({ color: '#ede3b8', roughness: 0.6 });
    g.add(markABox([mb[0], mb[1], -11, 11, 0.2, 1.4], tape), markABox([-11, 11, mb[2], mb[3], 0.2, 1.4], tape));
    return g;
  },
};

// merge: one mesh per material per object (much faster in SwiftShader); merge = false keeps the meshes as built
export async function createWorld(scene, { merge = true, inventoryUrl = '../populate/inventory.json' } = {}) {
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
      if (!it.origin) { raw.position.x -= c.x; raw.position.z -= c.z; raw.position.y -= bb.min.y; }   // origin: keep the GLB's own (Mark A for the rePowder)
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
    } else if (MARK_A_KINDS[it.kind]) {
      obj = MARK_A_KINDS[it.kind](await sidecar(it.sidecar), it.opts || {});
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
  const INV = await (await fetch(inventoryUrl)).json();
  buildRoom();
  const CEILING_FIX = [];   // fixtures on the enclosure's ceiling: hidden with it in the views from above
  const FIXTURES = [];   // the built-ins: [{ it, g }]
  for (const f of INV.fixtures) {
    const g = await buildItem(f); scene.add(g); mergeItem(g); g.userData.fixture = f.name;
    FIXTURES.push({ it: f, g });
    if (/enclosure ceiling/.test(f.name)) CEILING_FIX.push(g);
    if (['wallBoard', 'towelDispenser', 'fireAlarm', 'wallSign', 'disconnect', 'hook', 'shutter', 'wallPipes'].includes(f.kind)) WALL_FIX.push({ g, p: v2(f.x, f.y) });
  }
  const ITEMS = [];
  for (const it of INV.items) {
    const g = await buildItem(it);
    g.userData.base = g.position.clone();
    scene.add(g);
    if (merge) {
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

  return { INV, ITEMS, FIXTURES, WALLS, CLOSET, setCloset, showCloset, updateCutaway, ENC, buildItem };
}
