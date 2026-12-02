// CB154 as it is on 2026-11-29: the room, the atomizer enclosure, and every station.
//
// Units are metres. Positions are written in FEET with F() because the sources are in feet:
// x = feet to the right of the Facilities plan's page-left wall, y = feet down from its page-top wall
// (inside faces of the walls). The plan's north arrow points page-left, so page-top = east,
// page-right = south, page-bottom = west (corridor 101), page-left = north.
// est: true marks a position that no photo or drawing pins down (drawn dashed / with "≈").
// Sources for every row are in ../README.md.
const F = (v) => v * 0.3048;

const W = F(25.78), L = F(31.38);           // interior, Facilities plan (cb154-annotated.pdf)
const X158 = F(8.53), Y158 = F(18.08);      // closet CB158 (not the lab): plan width + Gage's 160 in
// 5.2 x 3.14 x 3.2 m. The length is measured, not the 14 ft of the plan sketch (#31): walk frame t0209_B sees door
// 154-2 square-on, and with that door's frame as the scale the enclosure's face toward the sink meets the wall at
// x = 5.15-5.20 m, leaving 0.85 m of block wall before the door (populate/register.py, populate/poses.json).
// Width 10.3 ft as before. Height 3.2 m, not the 9 ft of the Apr 30 work order: from t0218_B-t0221_B (posed by the
// joint SfM model; door 154-2's head lands within 4 cm) the sink-side face's galvanized sheet runs on above 3.2 m
// with no top edge in view, while a pipe on the wall above its corner shows at about 3.8 m. 3.2 m is the lower bound.
const BOOTH = { x1: 5.2, y1: F(10.3), h: 3.2 };
const DESK_H = 0.9;                         // built-in wood desk: about 4.5 block courses (Feb 4 photos, byu-vcl#7)
const ROOM_H = 4.2;                         // ceiling NOT measured: pipes on the page-top wall show at 3.3-4.1 m (t0220_B, t0221_B)
const RUN_A = 0.8;                          // run A's depth, 800 mm (jss265, robot-arms#2)

export const AREAS = {
  powder: { name: 'Powder / atomizer', color: '#2563eb' },
  robot: { name: 'Robot arm', color: '#ea580c' },
  liquid: { name: 'Liquid handling & electrochemistry', color: '#0d9488' },
  infra: { name: 'Room services', color: '#64748b' },
  sense: { name: 'Cameras & sensors', color: '#b45309' },
};

export const ROOM = {
  w: W, l: L, h: ROOM_H, wallT: 0.2, curb: 0.12,
  outline: [[0, 0], [W, 0], [W, L], [X158, L], [X158, Y158], [0, Y158]],
  walls: [
    { a: [0, 0], b: [W, 0], n: [0, -1], openings: [{ from: F(19.9), to: F(22.9) }] },                       // page-top (E): door 154-2 to room 123
    { a: [W, 0], b: [W, L], n: [1, 0], openings: [{ from: F(11.75), to: F(14.75) }] },                      // page-right (S): door to 154A
    { a: [0, L], b: [W, L], n: [0, 1], openings: [{ from: F(0.4), to: F(3.9) }, { from: F(10.2), to: F(14.0) }] }, // page-bottom (W): closet door, main entrance
    { a: [0, 0], b: [0, L], n: [-1, 0], openings: [{ from: F(13.6), to: F(17.5) }] },                       // page-left (N): door 154-1, kept sealed
    { a: [0, Y158], b: [X158, Y158], n: [0, 1], t: 0.12, closet: true },   // closet CB158: drawn cut down to the curb
    { a: [X158, Y158], b: [X158, L], n: [-1, 0], t: 0.12, closet: true },
  ],
  doors: [
    { hinge: [F(22.9), 0], closed: [F(19.9), 0], open: [F(22.9), F(3.0)], sweep: 0 },
    { hinge: [W, F(14.75)], closed: [W, F(11.75)], open: [W + F(3.0), F(14.75)], sweep: 1 },
    { hinge: [F(10.2), L], closed: [F(14.0), L], open: [F(10.2), L - F(3.8)], sweep: 0 },
    { hinge: [0, F(17.5)], closed: [0, F(13.6)], open: [F(3.9), F(17.5)], sweep: 0 },
  ],
  blocked: [{ x0: 0, x1: X158, y0: Y158, y1: L }],
  columns: [
    { x: F(5.46), y: F(11.08), s: 0.48 },                 // free-standing pillar, 19 in (Gage), top face 10.29 ft (plan)
  ],
  pilasters: [
    { x0: W - 0.33, x1: W, y0: F(10.25), y1: F(11.75) },  // 18 x 13 in on the page-right wall (Gage)
    { x0: W - 0.28, x1: W, y0: L - 0.36, y1: L },          // 14 x 11 in, page-bottom-right corner (Gage)
  ],
};

// Galvanized sheet-steel panels about 2 ft wide on the two free faces, a galvanized ceiling, and a clear PVC strip
// curtain in each free face. The page-bottom face's doorway is at the free corner with 0.9 ft of steel beside it
// (#288 photo, the walk's 1:33-1:35 from inside), about 4.3 x 7 ft, two panels wide with two transom panels over it
// (Jun 18 build photo, digital-alloy-lab#142; the walk at 1:13 from outside). The other face's is at the wall end.
const DOOR_W = F(4.3), DOOR_H = F(7), CORNER = F(0.9);
export const ENCLOSURE = {
  h: BOOTH.h,
  panelW: F(2),
  outline: [[0, 0], [BOOTH.x1, 0], [BOOTH.x1, BOOTH.y1], [0, BOOTH.y1]],
  sides: [
    { a: [0, BOOTH.y1], b: [BOOTH.x1, BOOTH.y1], n: [0, 1], openings: [{ from: BOOTH.x1 - CORNER - DOOR_W, to: BOOTH.x1 - CORNER, kind: 'strip', h: DOOR_H }] },
    // the face toward the sink: its strip door is at the WALL end, not at the corner, y = 0.55-2.25 m with its head at
    // 2.3 m (rays from the SfM-posed t0217_B and t0219_B onto the face; door 154-2's frame lands within 1 cm in t0219_B)
    { a: [BOOTH.x1, 0], b: [BOOTH.x1, BOOTH.y1], n: [1, 0], openings: [{ from: 0.55, to: 2.25, kind: 'strip', h: 2.3 }] },
  ],
  roof: true,
};

// Furniture and fittings that are not stations (no label, no tour stop).
export const PROPS = [
  // inside the booth
  { kind: 'floorMat', opts: { w: 0.9, d: 1.2 }, x: F(7.2), y: F(4.6) },
  // chilled-water and power drops on the wall behind the atomizer, a small pump box at the foot of the
  // wall beside it, and a white bucket under the prep table (10/01 enclosure-camera frame)
  { kind: 'wallPipes', opts: { h: ROOM_H, y0: 1.62 }, x: F(6.3), y: 0.0, facing: 'down' },
  { kind: 'crate', opts: { w: 0.3, d: 0.22, h: 0.2, m: 'grey' }, x: F(9.05), y: F(0.5) },
  { kind: 'crate', opts: { w: 0.12, d: 0.06, h: 0.16, m: 'red' }, x: F(8.4), y: 0.05 },
  { kind: 'trash', opts: { r: 0.14, h: 0.3, m: 'white' }, x: F(7.9), y: F(9.0) },
  { kind: 'chair', x: F(12.0), y: F(8.0), rot: 200 },
  { kind: 'trash', opts: { r: 0.27, h: 0.8, m: 'greyDark' }, x: F(13.0), y: F(6.9) },
  // a black drafting stool holding the power strip at the free corner, a clamp-lid pail and AMAZEMET boxes
  // under the desk, and the ceiling's two LED strips (Oct 20 photos in #288; Jun-Aug build photos, digital-alloy-lab#142)
  { kind: 'stool', x: F(13.3), y: F(9.6) },
  { kind: 'trash', opts: { r: 0.15, h: 0.36, m: 'black' }, x: F(1.0), y: F(1.1) },
  { kind: 'crate', opts: { w: 0.5, d: 0.4, h: 0.32 }, x: F(3.1), y: F(1.2) },
  { kind: 'crate', opts: { w: 0.4, d: 0.35, h: 0.25 }, x: F(4.3), y: F(1.3) },
  { kind: 'bin', opts: { w: 1.2, d: 0.08, h: 0.04, m: 'ledLight' }, x: F(7.0), y: F(3.4), elev: BOOTH.h - 0.05 },
  { kind: 'bin', opts: { w: 1.2, d: 0.08, h: 0.04, m: 'ledLight' }, x: F(7.0), y: F(6.9), elev: BOOTH.h - 0.05 },
  // built-in wood L-desk in the page-bottom-right corner (Gage's sketch: 109.5 in up the page-right
  // wall, 34 in deep; 128 in along the page-bottom wall, 31.5 in deep), open shelves over the A run
  { kind: 'wallDesk', opts: { w: F(9.13), d: RUN_A, h: DESK_H, shelves: true, shelfY: DESK_H + 0.55, shelfH: 0.62, shelfW: F(9.13 - 1.2), shelfDx: -F(1.2) / 2 }, x: W - RUN_A / 2, y: F(22.25) + F(9.13) / 2, facing: 'left' },
  { kind: 'wallDesk', opts: { w: F(7.85), d: F(2.625), h: DESK_H }, x: F(15.1) + F(7.85) / 2, y: L - F(2.625) / 2, facing: 'up' },
  { kind: 'shutter', opts: { w: 1.17, h: 1.04, y: DESK_H + 0.15, frameW: 1.3, hood: 0.4, ledge: 0.2 }, x: F(21.1), y: L - 0.02, facing: 'up' },
  // under the desk: bins and a white 5-gallon jug (robot-arms#2, byu-vcl#133)
  { kind: 'bin', opts: { w: 0.55, d: 0.4, h: 0.3, m: 'greyDark' }, x: W - 0.4, y: F(24.0) },
  { kind: 'trash', opts: { r: 0.14, h: 0.48, m: 'white' }, x: F(16.4), y: L - 0.3 },
  // whiteboard on the page-right wall, light-wood table under it
  { kind: 'whiteboard', opts: { w: 2.2, h: 1.15, y: 0.95 }, x: W - 0.02, y: F(18.95), facing: 'left' },
  { kind: 'table', opts: { w: 1.8, d: 0.75, h: 0.76, top: 'white' }, x: W - 0.4, y: F(18.6), facing: 'left' },
  // between the sink run and the 154A door: a grey bin under the towel dispenser, and the yellow
  // Class D extinguisher standing on the floor by the door (PiPER gripper cam, 2026-11-05 17:03 MST)
  { kind: 'trash', opts: { r: 0.27, h: 0.75, m: 'grey' }, x: W - 0.32, y: F(10.95) },
  { kind: 'extinguisher', x: W - 0.2, y: F(12.15), facing: 'left' },
  // black-top island (spot E): clear top in front of a long bench with a raised wood shelf (jss265, 9/22)
  { kind: 'labBench', opts: { w: 2.6, d: 1.3, h: 0.91, riser: true }, x: F(13.2), y: F(21.6) },
  // black-top benches near the PiPER cell: one on a wood open-shelf base along CB158's wall (the cell's own
  // cameras, 11-02 to 11-05; robot-arms PR 83 photo, 11-24), one just off the cell's front-right corner (wrist
  // camera, 11-04; gripper cam, 11-05)
  { kind: 'labBench', opts: { w: 1.29, d: 0.68, h: 0.9, base: 'woodLight' }, x: F(6.4), y: F(16.95) },
  { kind: 'labBench', opts: { w: 1.29, d: 0.68, h: 0.9 }, x: F(6.3), y: F(13.25) },
  { kind: 'chair', opts: { m: 'black' }, x: F(13.6), y: F(24.2), rot: 10 },
  { kind: 'chair', opts: { m: 'black' }, x: F(21.0), y: F(28.0), rot: 175 },
];

export const STATIONS = [
  // ---------------------------------------------------------------- atomizer enclosure
  { id: 'atomizer', name: 'Ultrasonic atomizer (AMAZEMET rePowder)', label: 'Ultrasonic atomizer', area: 'powder',
    kind: 'atomizer', x: F(7.15), y: F(1.65), facing: 'down',
    caption: 'Melts an alloy rod and shatters the melt into metal powder on an ultrasonic plate',
    driver: 'run by hand; alloys picked by BOFN in digital-alloy-lab' },
  { id: 'booth', name: 'Atomizer enclosure (14 × 10 ft)', label: 'Atomizer enclosure + strip doors', area: 'powder', planSide: 'R',
    parts: [], anchorAt: [F(12.4), BOOTH.h + 0.05, F(9.9)], x: F(12.4), y: F(9.9), boxOverride: [0, 0, F(14), F(10.3)],
    caption: 'Steel booth with exhaust and vinyl strip doors keeps metal powder in',
    driver: 'built 2026; daily SOP in byu-vcl' },
  { id: 'hx', name: 'Heat exchanger (chiller loop)', label: 'Heat exchanger', area: 'powder',
    kind: 'genericUnit', opts: { w: 0.6, d: 0.6, h: 0.7, m: 'greyDark', screen: true }, x: F(4.7), y: F(3.6), facing: 'down',
    caption: 'Closed cooling loop between building chilled water and the atomizer', driver: 'part of the rePowder' },
  { id: 'argon', name: 'Argon cylinders (5N), two-place rack', label: 'Argon cylinders', area: 'powder', planSide: 'R',
    kind: 'gasCylinder', opts: { n: 2, spacing: 0.3, rackW: 0.75, rackDx: 0.15 }, x: F(12.15), y: F(0.8), facing: 'down',
    caption: 'Process gas for the atomizer: two cylinders chained in a wall rack (two-cylinder limit)', driver: 'safety rules in byu-vcl' },
  { id: 'vacuum', name: 'Nilfisk ATEX vacuum', label: 'ATEX vacuum', area: 'powder',
    kind: 'vacuum', x: F(12.9), y: F(2.5), facing: 'down',
    caption: 'Explosion-proof vacuum for metal-powder clean-up', driver: 'atomizer SOP' },
  { id: 'desk', name: 'Consumables desk', label: 'Consumables desk', area: 'powder',
    parts: [{ kind: 'table', opts: { w: 1.52, d: 0.76, h: 0.74, top: 'white' } }, { kind: 'bin', opts: { w: 0.4, d: 0.3, h: 0.22 }, dx: -0.4, elev: 0.74 },
      { kind: 'bin', opts: { w: 0.35, d: 0.28, h: 0.3, m: 'cardboard' }, dx: 0.35, elev: 0.74 }],
    x: F(2.8), y: F(1.45), facing: 'down',
    caption: 'Plates, crucibles and tools for the atomizer', driver: 'atomizer SOP' },
  { id: 'prep', name: 'Prep table', label: 'Prep table', area: 'powder',
    kind: 'table', opts: { w: 1.52, d: 0.76, h: 0.76, top: 'white' }, x: F(7.25), y: F(8.85), facing: 'up',
    caption: 'Where charges, nozzles and the ultrasonic stack are prepared', driver: 'atomizer SOP' },
  { id: 'cabinet', name: 'Powder storage cabinet', label: 'Powder storage cabinet', area: 'powder',
    kind: 'cabinet', opts: { w: 0.91, d: 0.51, h: 1.9 }, x: F(0.85), y: F(4.2), facing: 'right',
    caption: 'Steel cabinet for powders, rods and cups (becoming a desiccant dry box)', driver: 'byu-vcl #288' },
  { id: 'dehum', name: 'Quest Dual 155 dehumidifier (on the roof)', label: 'Dehumidifier (on roof)', area: 'infra', est: true, planSide: 'R',
    kind: 'dehumidifier', opts: { w: 0.81, d: 0.43, h: 0.47, rods: ROOM_H - BOOTH.h - 0.1 }, x: F(10.8), y: F(2.4), elev: BOOTH.h + 0.1, facing: 'down',
    caption: 'Dries the enclosure air; hung on threaded rod just above the roof', driver: 'humidity logged by the AirGradient' },
  { id: 'airgradient', name: 'AirGradient ONE air monitor', label: 'AirGradient monitor', area: 'sense', est: true,
    parts: [{ kind: 'airgradient' }], x: F(5.7), y: F(9.95), elev: 0.76 + 0.03, facing: 'up',
    caption: 'PM2.5, CO₂, temperature and humidity inside the enclosure', driver: 'dashboard + weekly safety review in byu-vcl' },
  { id: 'roomcam', name: 'Enclosure livestream camera (picam-ot2)', label: 'Enclosure camera', area: 'sense', est: true,
    parts: [{ kind: 'camera', opts: { cone: 1.3, fov: 95, tilt: -38 } }, { kind: 'pi', dx: 0.0, elev: 0.06 }],
    x: F(13.55), y: F(9.85), elev: BOOTH.h - 0.15, facing: 'down', rot: -126,
    caption: 'Pi Zero 2 W streaming the enclosure to YouTube (144p, pixelated)', driver: 'streamingLambda + byu-vcl stream cams' },
  // ---------------------------------------------------------------- outside the enclosure
  { id: 'transformer', name: 'Atomizer transformer', label: 'Atomizer transformer', area: 'infra', est: true,
    // between the page-left wall, the pillar, the enclosure and door 154-1's swing; its +y face about 0.8 ft
    // short of the PiPER cell (camera fits to the 10-09 cell frames). Size between two readings: 0.55 m (9/1
    // video) and about 1 m (cell frames).
    kind: 'genericUnit', opts: { w: 0.85, d: 0.55, h: 0.8, m: 'greyDark' }, x: F(2.0), y: F(12.1), facing: 'down',
    caption: 'High-voltage transformer feeding the atomizer; 7.5 in keep-clear', driver: 'facilities' },
  { id: 'piper', name: 'PiPER arm cell + A1 mini printer', label: 'PiPER arm cell + A1 mini', area: 'robot',
    // 50 in PVC frame on 48 in plywood, flush on CB158's block wall, back to door 154-1 (camera fits to the cell's
    // own frames, 11-02 to 11-20). Contents as the front cam shows them at 2026-11-29 23:55 MST (YouTube
    // h5TJ0nLUljU, live). Local +z is the open front (+x in the plan), local -x the block-wall side.
    x: F(2.1), y: F(15.95), facing: 'right',
    parts: [
      { kind: 'pineTable', opts: { w: 1.22, d: 1.22, h: 0.76 } },
      { kind: 'bin', opts: { w: 1.22, d: 1.22, h: 0.019, m: 'plywood' }, elev: 0.76 },
      { kind: 'pvcCell', opts: { s: 1.278, left: false }, elev: 0.78 },
      { kind: 'piper', opts: { base: false }, elev: 0.78, dx: -0.02, dz: -0.03, rot: -40 },
      { kind: 'a1mini', opts: { spool: false }, elev: 0.78, dx: -0.35, dz: 0.18, rot: 45 },
      { kind: 'amsLite', elev: 0.78, dx: -0.24, dz: -0.33, rot: 45 },
      { kind: 'bin', opts: { w: 0.5, d: 0.22, h: 0.16, m: 'plywood' }, elev: 0.78, dx: 0.0, dz: -0.5 },
      { kind: 'carton', elev: 0.78, dx: 0.27, dz: -0.34, rot: 10 },
      { kind: 'mockDeck', elev: 0.78, dx: -0.08, dz: 0.3, rot: 15 },
      { kind: 'bin', opts: { w: 0.2, d: 0.14, h: 0.07, m: 'pink' }, elev: 0.78, dx: -0.45, dz: 0.46, rot: 80 },
      { kind: 'bin', opts: { w: 0.2, d: 0.09, h: 0.03, m: 'bluePlate' }, elev: 0.78, dx: 0.1, dz: 0.06, rot: 25 },
      { kind: 'bin', opts: { w: 0.05, d: 0.3, h: 0.06, m: 'black' }, elev: 0.78, dx: 0.53, dz: 0.03 },
      { kind: 'bin', opts: { w: 0.33, d: 0.2, h: 0.02, m: 'plywood' }, elev: 0.78, dx: 0.23, dz: 0.24 },
      { kind: 'bin', opts: { w: 0.09, d: 0.06, h: 0.02, m: 'pcb' }, elev: 0.78, dx: 0.47, dz: -0.56 },
      // both fixed cameras ride the enclosure-side posts, each Pi 5 on a plywood square at the foot of its post:
      // front cam (mpzy) looking back into the cell, back cam (eufi) looking out of the open front
      { kind: 'camera', opts: { cone: 0.6, fov: 90, tilt: -35 }, elev: 0.78 + 1.18, dx: 0.61, dz: 0.62, rot: -135, noBounds: true },
      { kind: 'camera', opts: { cone: 0.6, fov: 90, tilt: -25 }, elev: 0.78 + 1.18, dx: 0.61, dz: -0.62, rot: -45, noBounds: true },
      { kind: 'pi', elev: 0.78, dx: 0.5, dz: 0.5 }, { kind: 'pi', elev: 0.78, dx: 0.5, dz: -0.5 },
      // the yellow E-stop on the front-right leg
      { kind: 'bin', opts: { w: 0.08, d: 0.08, h: 0.08, m: 'yellow' }, elev: 0.45, dx: 0.6, dz: 0.6, noBounds: true },
    ],
    caption: '6-axis arm in a canvas cell: tends the A1 mini printer, rehearses CubXL vial loading',
    driver: 'robot-arms repo; @claude over Tailscale; prints via @claude-print' },
  { id: 'cubxl', name: 'CubXL liquid handler + EZstat Pro potentiostat', label: 'CubXL + EZstat Pro', area: 'liquid',
    x: W - 0.42, y: F(28.0), elev: DESK_H, facing: 'left',
    parts: [
      { kind: 'cubxl', opts: { ctrl: 1 } },
      { kind: 'potentiostat', dx: 0.78, dz: 0.05 },
      { kind: 'pi', dx: -0.3, dz: -0.25, elev: 0.0 },
      { kind: 'camera', opts: { cone: 0.35, fov: 100, tilt: -70 }, elev: 0.62, dx: 0.0, dz: 0.3, rot: 180, noBounds: true },
    ],
    caption: 'Open-hardware gantry: pipette, capper and stirrer, with a potentiostat for electrochemistry',
    driver: 'CubOS on the CubXL Pi; @claude in byu-vcl over Tailscale' },
  { id: 'ot2', name: 'Opentrons OT-2', label: 'Opentrons OT-2', area: 'liquid',
    kind: 'ot2', x: F(17.5), y: L - 0.33, elev: DESK_H, facing: 'up',
    caption: 'Pipetting robot for colour-mixing and precipitation plates (blacked out with cardboard)',
    driver: 'digital-wetlab protocols; @claude drives it through the CubXL Pi' },
  { id: 'pcs', name: 'Lab PCs (CAEDM workstation + EZstat PC)', label: 'Lab PCs', area: 'liquid',
    x: F(21.2), y: L - 0.45, elev: DESK_H, facing: 'up',
    // run B in front of the shutter on 9/22, from the corner outward: a small tower with a box on it, one
    // monitor facing the room with its keyboard, a mini-tower toward the OT-2 (robot-arms#2 photo B)
    parts: [{ kind: 'monitor', opts: { w: 0.6 } }, { kind: 'bin', opts: { w: 0.44, d: 0.14, h: 0.02, m: 'black' }, dz: 0.2 },
      { kind: 'pcTower', dx: -0.5, dz: -0.02 }, { kind: 'bin', opts: { w: 0.22, d: 0.3, h: 0.12, m: 'cardboard' }, dx: -0.5, elev: 0.42 },
      { kind: 'pcTower', dx: 0.55, dz: -0.02 }],
    caption: 'The CAEDM workstation and the Windows 7 PC that runs the potentiostat',
    driver: 'people; the EZstat PC is reached by RDP from the CubXL Pi' },
  { id: 'doser', name: 'Powder doser', label: 'Powder doser', area: 'powder', est: true,
    // since late October: a white table top with galvanized steel right behind it (its own camera, 10-26 to
    // 11-24). Best guess: the prep table inside the enclosure, back to the page-bottom face.
    x: F(7.6), y: F(9.55), elev: 0.76, facing: 'up',
    parts: [{ kind: 'doser' }, { kind: 'camera', opts: { cone: 0.35, fov: 70, tilt: -45 }, elev: 0.55, dz: 0.3, rot: 180, noBounds: true }],
    caption: 'Doses powder with an auger onto a 0.1 mg balance, in closed loop',
    driver: 'powder-doser repo; @claude over Tailscale to the doser Pi' },
  { id: 'sink', name: 'Sink and eye-rinse counter', label: 'Sink + eye-rinse counter', area: 'infra',
    kind: 'counter', opts: { w: F(7.6), d: 0.76, h: 0.91, sink: true, upper: true }, x: W - 0.38, y: F(6.4), facing: 'left',
    caption: 'Hand-wash after powder work, and the eye-rinse hose', driver: 'facilities' },
];

export const TOUR = {
  timing: { intro: 2.6, move: 1.25, hold: 2.05, outMove: 1.6, outHold: 2.2, lift: 0.45 },
  stops: [
    { id: 'atomizer', az: 8, el: 18, dist: 3.4, pins: ['hx', 'argon', 'desk'],
      caption: 'Turns molten alloy into metal powder on an ultrasonic plate', driver: 'digital-alloy-lab; run by hand' },
    { id: 'booth', cam: [F(19.5), 3.9, F(15.5)], target: [F(7.0), 0.9, F(5.0)], fov: 50,
      pins: ['dehum', 'airgradient', 'roomcam', 'cabinet', 'vacuum', 'prep'],
      caption: 'Steel booth with strip doors, exhaust and a roof dehumidifier', driver: 'monitored and streamed from byu-vcl' },
    { id: 'piper', az: 12, el: 42, dist: 2.7, pins: ['transformer'],
      caption: '6-axis arm in a canvas cell, tending the A1 mini printer', driver: 'robot-arms repo; @claude-print' },
    { id: 'doser', az: 25, el: 30, dist: 1.9,
      caption: 'Auger-doses powder onto a 0.1 mg balance, in closed loop', driver: 'powder-doser repo; @claude on its Pi' },
    { id: 'sink', az: 0, el: 18, dist: 3.4,
      caption: 'Hand-wash sink and eye-rinse hose for powder work', driver: 'facilities' },
    { id: 'cubxl', az: -20, el: 32, dist: 2.3, pins: ['pcs'],
      caption: 'Open-hardware pipetting gantry + EZstat potentiostat', driver: 'CubOS on its Pi; @claude in byu-vcl' },
    { id: 'ot2', az: 20, el: 26, dist: 2.3,
      caption: 'Pipetting robot for colour-mixing and precipitation plates', driver: 'digital-wetlab; driven via the CubXL Pi' },
  ],
};

export const META = {
  title: 'BYU Vertical Cloud Lab · CB154',
  subtitle: 'The lab as it is on 29 November 2026 (true scale)',
  overviewFoot: '<b>≈</b> dashed = position estimated · enclosure walls cut away at 1.1 m',
  planTitle: 'CB154 floor plan',
  planSubtitle: '25.78 × 31.38 ft interior · 29 Nov 2026',
  planFoot: 'solid = documented position · dashed = estimated',
  tourTitle: 'BYU Vertical Cloud Lab',
  tourIntro: 'A tour of CB154 · 29 November 2026',
  tourOutro: 'github.com/vertical-cloud-lab',
  overview: { target: [W / 2, 0.3, L / 2 + 0.3], az: 36, el: 47, dist: 22.5, fov: 30, xL: 600, xR: 1320 },
  plan: { cx: W / 2, cz: L / 2 - 0.25, span: 12.4,
    dims: [[0, 0, W, 0, '25.78 ft', -46, false]],
    north: { x: 1770, y: 62 }, scale: { x: 1400, y: 52 },
    texts: [
      { x: X158 / 2, y: (Y158 + L) / 2, text: 'CB158', color: '#e5e7eb' },
      { x: F(12.1), y: L + 0.42, text: 'entrance', size: 32 },
    ] },
};
