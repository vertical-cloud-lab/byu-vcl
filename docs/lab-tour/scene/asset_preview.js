// Lays out a builder module's assets in a grid and renders them, for checking new models.
//   asset_preview.html?m=assets_furniture.js            every inventory object whose kind the module builds
//   asset_preview.html?m=assets_furniture.js&kinds=officeChair,labStool   only those kinds
//   ...&samples=1   the module's own SAMPLES list ([{kind, opts, label}]) instead of the inventory
//   ...&cols=8&w=1920&h=1080&el=28&az=35&cell=1.0   grid columns, image size, view elevation/azimuth (deg), min cell (m)
// Each tile is labelled with the object's inventory name. Sets window.READY when drawn.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const Q = new URLSearchParams(location.search);
const W = Number(Q.get('w') || 1920), H = Number(Q.get('h') || 1080);
const mod = await import('./' + (Q.get('m') || 'assets.js'));
const B = mod.BUILDERS || mod.ASSET_BUILDERS || {};
let list;
if (Q.get('samples')) list = (mod.SAMPLES || []).map((s) => ({ name: s.label || s.kind, kind: s.kind, opts: s.opts || {} }));
else {
  const inv = await (await fetch('../populate/inventory.json')).json();
  list = [];
  const want = Q.get('kinds') ? new Set(Q.get('kinds').split(',')) : null;
  const push = (it) => { if (it.kind && B[it.kind] && (!want || want.has(it.kind))) list.push({ name: it.name || it.kind, kind: it.kind, opts: it.opts || {} }); };
  for (const it of [...inv.items, ...inv.fixtures]) { push(it); for (const p of it.parts || []) push({ ...p, name: (it.name || '') + ' / part' }); }
}
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xe9edf1);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.4;
scene.add(new THREE.HemisphereLight(0xffffff, 0xb8b2a6, 1.15));
const sun = new THREE.DirectionalLight(0xffffff, 1.6);
scene.add(sun, sun.target);
const objs = [];
let tris = 0;
for (const s of list) {
  let o;
  try { o = B[s.kind](s.opts); } catch (e) { console.error('builder failed', s.kind, e.message); o = new THREE.Group(); }
  o.updateMatrixWorld(true);
  o.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; const gg = m.geometry; tris += (gg.index ? gg.index.count : gg.attributes.position.count) / 3 * (m.isInstancedMesh ? m.count : 1); } });
  const bb = new THREE.Box3().setFromObject(o);
  objs.push({ s, o, bb, size: bb.getSize(new THREE.Vector3()) });
}
const cols = Number(Q.get('cols') || Math.ceil(Math.sqrt(objs.length * W / H)));
// fit=1 (default): every object scaled to fill its tile, so small things can be inspected; fit=0: true relative size
const FIT = Q.get('fit') !== '0';
if (FIT) for (const x of objs) {
  const k = Math.min(0.8 / Math.max(x.size.x, x.size.z, 1e-3), 1.0 / Math.max(x.size.y, 1e-3));
  x.o.scale.multiplyScalar(k); x.o.updateMatrixWorld(true);
  x.bb = new THREE.Box3().setFromObject(x.o); x.size = x.bb.getSize(new THREE.Vector3()); x.k = k;
}
const cell = FIT ? 1 : Math.max(Number(Q.get('cell') || 0), ...objs.map((x) => Math.max(x.size.x, x.size.z) * 1.15), 0.25);
const rows = Math.ceil(objs.length / cols);
objs.forEach((x, i) => {
  const c = i % cols, r = Math.floor(i / cols);
  const cx = (c - (cols - 1) / 2) * cell, cz = (r - (rows - 1) / 2) * cell;
  const ctr = x.bb.getCenter(new THREE.Vector3());
  x.o.position.x += cx - ctr.x; x.o.position.z += cz - ctr.z; x.o.position.y -= x.bb.min.y;
  x.at = new THREE.Vector3(cx, 0, cz + cell * 0.42);
  scene.add(x.o);
});
const floor = new THREE.Mesh(new THREE.PlaneGeometry(cols * cell + 2, rows * cell + 2), new THREE.MeshStandardMaterial({ color: 0xd9dcdf, roughness: 0.95 }));
floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
const span = Math.max(cols * cell, rows * cell);
const el = Number(Q.get('el') || 32) * Math.PI / 180, az = Number(Q.get('az') || 0) * Math.PI / 180;
const fov = 30, hfov = 2 * Math.atan(Math.tan(fov / 2 * Math.PI / 180) * W / H);
const dW = (cols * cell / 2) / Math.tan(hfov / 2) * 1.02 + rows * cell / 2 * Math.cos(el);
const dH = (rows * cell * Math.sin(el) / 2 + cell) / Math.tan(fov / 2 * Math.PI / 180) * 1.1;
const camera = new THREE.PerspectiveCamera(fov, W / H, 0.05, 500);
const r = Math.max(dW, dH, 2);
camera.position.set(r * Math.cos(el) * Math.sin(az), r * Math.sin(el) + cell * 0.3, r * Math.cos(el) * Math.cos(az));
camera.lookAt(0, cell * 0.3, 0);
sun.position.set(-span * 0.4, span * 1.2, span * 0.6); sun.target.position.set(0, 0, 0);
sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096);
Object.assign(sun.shadow.camera, { left: -span, right: span, top: span, bottom: -span, near: 0.1, far: span * 4 });
sun.shadow.camera.updateProjectionMatrix(); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.01;
renderer.render(scene, camera);
const ov = document.getElementById('overlay');
ov.style.width = W + 'px'; ov.style.height = H + 'px';
for (const x of objs) {
  const p = x.at.clone().project(camera);
  const d = document.createElement('div'); d.className = 'lbl';
  d.textContent = x.s.name + (x.k && Math.abs(x.k - 1) > 0.05 ? ` (×${x.k.toFixed(1)})` : ''); d.style.left = ((p.x + 1) / 2 * W) + 'px'; d.style.top = ((1 - p.y) / 2 * H) + 'px';
  ov.appendChild(d);
}
window.STATS = { n: objs.length, tris: Math.round(tris) };
console.log('preview', JSON.stringify(window.STATS));
window.READY = true;
