// CB154: the room, the atomizer enclosure, the stations and the tour, for the labelled views (main.js) and the
// room's shell for every scene (world.js). The objects themselves, and where the 30 November walk puts them, are in
// ../populate/inventory.json (written by ../populate/inventory.py).
//
// Units are metres. Positions are written in FEET with F() because the sources are in feet:
// x = feet to the right of the Facilities plan's page-left wall, y = feet down from its page-top wall
// (inside faces of the walls). The plan's north arrow points page-left, so page-top = east,
// page-right = south, page-bottom = west (corridor 101), page-left = north.
// Sources for the room are in ../README.md.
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
const ROOM_H = 4.2;                         // ceiling NOT measured: pipes on the page-top wall show at 3.3-4.1 m (t0220_B, t0221_B)

export const AREAS = {
  powder: { name: 'Powder / atomizer', color: '#2563eb' },
  robot: { name: 'Robot arm & printers', color: '#ea580c' },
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

// Every station is drawn from the walk-based model (../populate/inventory.json, built by world.js): `items` are the ids
// of the objects that make it up there, and its label, highlight and tour stop follow those objects' boxes. Where each
// object is, and the walk frames that place it, is in inventory.json ("ev") and ../populate/README.md. est: true marks a
// station whose position no frame pins down (drawn dashed, with "≈").
export const STATIONS = [
  // ---------------------------------------------------------------- atomizer enclosure
  { id: 'atomizer', name: 'Ultrasonic atomizer (AMAZEMET rePowder)', label: 'Ultrasonic atomizer', area: 'powder', planSide: 'R',
    items: ['amazemet-repowder-ultrasonic-atomizer'],
    caption: 'Melts an alloy rod and shatters the melt into metal powder on an ultrasonic plate',
    driver: 'run by hand; alloys picked by BOFN in digital-alloy-lab' },
  { id: 'booth', name: 'Atomizer enclosure (17 × 10.3 ft)', label: 'Atomizer enclosure + strip doors', area: 'powder', planSide: 'R',
    items: ['atomizer-enclosure--17---10-3-ft--at-lea'], anchorAt: [4.95, BOOTH.h + 0.05, 3.0],
    caption: 'Galvanized steel booth with exhaust and clear PVC strip doors keeps metal powder in',
    driver: 'built 2026; daily SOP in byu-vcl' },
  { id: 'hx', name: 'Heat exchanger (chiller loop)', label: 'Heat exchanger', area: 'powder',
    items: ['heat-exchanger--black-amazemet-cabinet'],
    caption: 'Closed cooling loop between building chilled water and the atomizer', driver: 'part of the rePowder' },
  { id: 'argon', name: 'Gas cylinders: two argon (5N) and a third, in a three-place rack', label: 'Gas cylinders', area: 'powder', planSide: 'R',
    items: ['argon-cylinder-1--5n---brass-regulator', 'argon-cylinder-2--5n---orange-top-regula', 'gas-cylinder-3--maroon--teal-cap', 'three-place-cylinder-wall-rack-and-chain'],
    caption: 'Process gas for the atomizer: cylinders chained in a wall rack beside it', driver: 'safety rules in byu-vcl' },
  { id: 'vacuum', name: 'Nilfisk ATEX vacuum', label: 'ATEX vacuum', area: 'powder', planSide: 'R',
    items: ['nilfisk-cfm-118exp-atex-vacuum'],
    caption: 'Explosion-proof vacuum for metal-powder clean-up', driver: 'atomizer SOP' },
  { id: 'desk', name: 'Consumables desk', label: 'Consumables desk', area: 'powder',
    items: ['consumables-desk--sit-stand--light-wood-'],
    caption: 'Plates, crucibles and tools for the atomizer', driver: 'atomizer SOP' },
  { id: 'prep', name: 'Prep table', label: 'Prep table', area: 'powder',
    items: ['prep-table--white-top'],
    caption: 'Where charges, nozzles and the ultrasonic stack are prepared, and where the doser stands', driver: 'atomizer SOP' },
  { id: 'cabinet', name: 'Powder storage cabinet', label: 'Powder storage cabinet', area: 'powder',
    items: ['powder-storage-cabinet--steel'],
    caption: 'Steel cabinet for powders, rods and cups (becoming a desiccant dry box)', driver: 'byu-vcl #288' },
  { id: 'dehum', name: 'Quest Dual 155 dehumidifier (on the roof)', label: 'Dehumidifier (on roof)', area: 'infra', est: true, planSide: 'R',
    items: ['quest-dual-155-dehumidifier--on-the-roof'],
    caption: 'Dries the enclosure air; hung on threaded rod just above the roof', driver: 'humidity logged by the AirGradient' },
  { id: 'airgradient', name: 'AirGradient ONE air monitor', label: 'AirGradient monitor', area: 'sense',
    items: ['airgradient-one-air-monitor--on-the-heat'],
    caption: 'PM2.5, CO₂, temperature and humidity inside the enclosure, from the top of the heat exchanger',
    driver: 'dashboard + weekly safety review in byu-vcl' },
  { id: 'roomcam', name: 'Enclosure livestream camera (picam-ot2)', label: 'Enclosure camera', area: 'sense', est: true, planSide: 'R',
    items: ['enclosure-camera-picam-ot2--offline-sinc'],
    caption: 'Pi Zero 2 W that streamed the enclosure to YouTube (144p, pixelated); offline since 11-09',
    driver: 'streamingLambda + byu-vcl stream cams' },
  // ---------------------------------------------------------------- outside the enclosure
  { id: 'transformer', name: 'Atomizer transformer', label: 'Atomizer transformer', area: 'infra', est: true,
    items: ['atomizer-transformer'],
    caption: 'High-voltage transformer feeding the atomizer; 7.5 in keep-clear', driver: 'facilities' },
  { id: 'piper', name: 'PiPER arm cell + A1 mini printer', label: 'PiPER arm cell + A1 mini', area: 'robot',
    items: ['pvc-and-canvas-arm-cell--50-in', 'agilex-piper-arm', 'bambu-lab-a1-mini--thumbelina', 'pine-x-leg-table-under-the-cell'],
    caption: '6-axis arm in a canvas cell: tends the A1 mini printer, rehearses CubXL vial loading',
    driver: 'robot-arms repo; @claude over Tailscale; prints via @claude-print' },
  { id: 'cubxl', name: 'CubXL liquid handler + EZstat Pro potentiostat', label: 'CubXL + EZstat Pro', area: 'liquid',
    items: ['cubxl-liquid-handler--proverxl-4030-fram', 'ezstat-pro-potentiostat'],
    caption: 'Open-hardware gantry: pipette, capper and stirrer, with a potentiostat for electrochemistry',
    driver: 'CubOS on the CubXL Pi; @claude in byu-vcl over Tailscale' },
  { id: 'ot2', name: 'Opentrons OT-2', label: 'Opentrons OT-2', area: 'liquid',
    items: ['opentrons-ot-2--blacked-out-with-cardboa'],
    caption: 'Pipetting robot for colour-mixing and precipitation plates (blacked out with cardboard)',
    driver: 'digital-wetlab protocols; @claude drives it through the CubXL Pi' },
  { id: 'pcs', name: 'Lab PCs (CAEDM workstation + EZstat PC)', label: 'Lab PCs', area: 'liquid',
    items: ['monitor--facing-the-room', 'monitor-2', 'keyboard', 'pc-tower--caedm-workstation', 'pc-tower--ezstat-windows-7-pc'],
    caption: 'The CAEDM workstation and the Windows 7 PC that runs the potentiostat',
    driver: 'people; the EZstat PC is reached by RDP from the CubXL Pi' },
  // the doser stands on the prep table inside the enclosure (17, as numbered before the walk placed it)
  { id: 'doser', name: 'Powder doser on the HR-100A balance', label: 'Powder doser', area: 'powder',
    items: ['powder-doser--auger--servos-and-mounting', 'a-d-hr-100a-balance-with-breeze-break'],
    caption: 'Doses powder with an auger onto a 0.1 mg balance, in closed loop',
    driver: 'powder-doser repo; @claude over Tailscale to the doser Pi' },
  { id: 'sink', name: 'Sink and eye-rinse counter', label: 'Sink + eye-rinse counter', area: 'infra', planSide: 'R',
    items: ['sink-and-eye-rinse-counter--upper-cabine'],
    caption: 'Hand-wash after powder work, and the eye-rinse hose', driver: 'facilities' },
  // printers the walk found in CB154 (the record had them in CB 152A)
  { id: 'h2d', name: 'Bambu Lab H2D printer ("Théoden")', label: 'H2D printer', area: 'robot',
    items: ['bambu-lab-h2d--théoden'],
    caption: 'Two-nozzle printer on a black-top bench beside the arm cell', driver: 'prints sent via @claude-print' },
  { id: 'a1mini2', name: 'Bambu Lab A1 mini (on the whiteboard bench)', label: 'A1 mini (2nd)', area: 'robot',
    items: ['bambu-lab-a1-mini--on-the-whiteboard-ben'],
    caption: 'A second A1 mini, at the far end of the benches under the whiteboard', driver: 'prints sent via @claude-print' },
];

// Tour stops: the camera stands az degrees round from the station's front (its first object's facing), el degrees up,
// dist metres from the middle of its box; or at cam, looking at target (plan metres: [x, height, y]).
export const TOUR = {
  timing: { intro: 3.0, move: 1.25, hold: 2.05, outMove: 1.6, outHold: 2.2, lift: 0.45, closetFade: 1.4 },
  stops: [
    { id: 'atomizer', az: 0, el: 20, dist: 3.0, pins: ['hx', 'argon', 'vacuum', 'airgradient'],
      caption: 'Turns molten alloy into metal powder on an ultrasonic plate', driver: 'digital-alloy-lab; run by hand' },
    { id: 'doser', az: 0, el: 32, dist: 1.5,
      caption: 'Auger-doses powder onto a 0.1 mg balance, in closed loop', driver: 'powder-doser repo; @claude on its Pi' },
    { id: 'booth', cam: [7.1, 4.3, 6.1], target: [2.55, 0.8, 1.55], fov: 48,
      pins: ['dehum', 'roomcam', 'cabinet', 'desk', 'prep'],
      caption: 'Galvanized booth with clear strip doors, exhaust and a roof dehumidifier', driver: 'monitored and streamed from byu-vcl' },
    { id: 'piper', cam: [4.7, 3.9, 4.75], target: [1.3, 1.0, 4.4], fov: 40, pins: ['h2d', 'transformer'],
      caption: '6-axis arm in a canvas cell, tending the A1 mini printer; the H2D beside it', driver: 'robot-arms repo; @claude-print' },
    { id: 'sink', cam: [5.65, 2.1, 4.5], target: [7.3, 0.95, 1.55], fov: 50,
      caption: 'Hand-wash sink and eye-rinse hose for powder work', driver: 'facilities' },
    { id: 'cubxl', az: -30, el: 40, dist: 2.6, pins: ['pcs', 'a1mini2'],
      caption: 'Open-hardware pipetting gantry + EZstat potentiostat', driver: 'CubOS on its Pi; @claude in byu-vcl' },
    { id: 'ot2', az: 20, el: 26, dist: 2.3, pins: ['pcs'],
      caption: 'Pipetting robot for colour-mixing and precipitation plates', driver: 'digital-wetlab; driven via the CubXL Pi' },
  ],
};

export const META = {
  title: 'BYU Vertical Cloud Lab · CB154',
  subtitle: 'As walked on 30 November 2026 (true scale)',
  overviewFoot: '<b>≈</b> dashed = position estimated · walls and enclosure cut away · CB158 is a closet, not the lab · red = the atomizer\'s walkway line',
  planTitle: 'CB154 floor plan',
  planSubtitle: '25.78 × 31.38 ft · walked 30 Nov 2026',
  planFoot: 'solid = position from the walk or measured · dashed = estimated · red = the atomizer\'s walkway line',
  tourTitle: 'BYU Vertical Cloud Lab',
  tourIntro: 'A tour of CB154 · as filmed on 30 November 2026',
  tourOutro: 'github.com/vertical-cloud-lab',
  overview: { target: [W / 2, 0.3, L / 2 + 0.3], az: 36, el: 47, dist: 22.5, fov: 30, xL: 600, xR: 1320 },
  plan: { cx: W / 2, cz: L / 2 - 0.25, span: 12.4,
    dims: [[0, 0, W, 0, '25.78 ft', -46, false]],
    north: { x: 1770, y: 62 }, scale: { x: 1400, y: 52 },
    texts: [
      { x: F(12.1), y: L + 0.42, text: 'entrance', size: 32 },
    ] },
  closet: { x: X158 / 2, y: (Y158 + L) / 2, text: 'CB158', sub: 'a closet, not part of the lab' },
};
