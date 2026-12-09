# Fabrication and integration gaps: what the MIT HTMAA crosswalk shows the vertical lab hasn't planned (#555)

Issue [#555](https://github.com/vertical-cloud-lab/byu-vcl/issues/555), 2026-12-09, a child of
[#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303) and
[PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318). Issue
[#554](https://github.com/vertical-cloud-lab/byu-vcl/issues/554) set MIT's *How to Make (Almost) Anything* (MAS.863)
against everything the lab's repos have used or considered. Its write-up is
[`docs/mit-htmaa/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/dac6b5f/docs/mit-htmaa/README.md) on
`claude/issue-554-20261209-1706`, with the per-repo tables in
[`docs/mit-htmaa/inventory/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/dac6b5f/docs/mit-htmaa/inventory).
Its gaps that matter here: no computer-controlled cutting, no 3D scanning yet (a Bambu Lab S1 arrives in January), one
PCB designed and none made in-house, molding only as PDMS into printed caps, no CNC milling of the lab's own parts, and
no oscilloscope. This note applies them to the vertical lab's automation. Its sibling for the desktop LPBF machine is
[DAL#344](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/344), which shares the electronics and
scanning questions.

How #554's gaps land on the vertical lab:

| #554's gap | Where it bites here | Item |
|---|---|---|
| No computer-controlled cutting | the coupling rig's plates, cut from `coupling.py`'s own geometry: the lab's first cut part (a cutting service such as SendCutSend, which DAL #266 already quoted, or BYU's waterjet in CTB 108) | 1 |
| No CNC milling of the lab's own parts | the dock's crank and rod, with reamed pin bores (the ME Prototyping Lab's mills, or a machining service) | 1 |
| No oscilloscope, no designed analog front end | timing the coupling's make and break, and bringing up the dock's controller: a Pico logger does it on the rig, and a bench scope (about $500) would help item 4 | 1, 4 |
| No 3D scanning yet (the S1 arrives in January) | the rooms, the as-built dock and the lab's own instruments | 2 |
| PCBs designed once, never made in-house | the docks and trays need no board of the lab's own, only a tray-ID chip; tray H's PCB line would make it in-house | 4 |
| Molding only as PDMS into printed caps | the grippers' pads, gaskets for printed enclosures, a dust cover for the coupling's face | 5 |
| (Not a gap in the course, but in the lab) every instrument driven by its own software | one station interface for dozens of instruments | 3 |

Everything in the vertical lab is still drawn, sourced or simulated. Nothing on a tray, a dock or a gripper has been
built or measured. For each of the five items the issue names, this note says what is already decided (with links),
what is missing, what it costs (to the nearest $500), how long it takes, and what it would prove.

**Status words.** *Decided* means a note, a script or Sterling's comment settled it. *Ours* means the lab designed it
and nobody has built it. *Snippet* means a figure came from a search result, not a page that was read.

## Contents

- [What to do first](#what-to-do-first)
- [1. A physical prototype of the tray coupling](#1-a-physical-prototype-of-the-tray-coupling)
- [2. Scanning the real rooms](#2-scanning-the-real-rooms)
- [3. Instrument integration standards](#3-instrument-integration-standards)
- [4. Custom electronics](#4-custom-electronics)
- [5. Molded and soft parts](#5-molded-and-soft-parts)
- [Sources](#sources)

## What to do first

Ranked by what each step unblocks against what it costs. Steps 1 to 4 don't depend on each other and can run in
parallel; together they cost about **$10,500**.

| Rank | Do | Cost | Time | Why in this place |
|---|---|---|---|---|
| 1 | **Send the questions and fix the budget.** Send the Stäubli e-mail in `procurement/infrastructure.md` §7, with question 7's mock-up kit; ask Kardex how repeatably a tray stops, and what its host interface is; and add the docks' own parts, about $50,000-56,000 for 14 (item 4), beside PR #410's $56,000 for the couplings | $0 | a day; answers in weeks | Every later step waits on these answers, and the budget is short by the docks' cost whatever else is decided |
| 2 | **Build the coupling rig:** one tray corner and one dock on a bench, with the first dock controller (items 1 and 4) | about **$9,500** | 8-10 weeks; 150-200 hours | Nothing on a tray works without the coupling, and nobody has built one. The rig measures the six numbers the design assumes before about $0.5M of Shuttles and $56,000 of couplings are ordered, and its controller becomes the template for 14 docks |
| 3 | **Prove the station contract on what the lab has:** CubOS's SiLA 2 server on the CubXL, a server for the doser, the OT-2 back on a network, and a scheduler (MADSci first) running a small loop across them in CB 154; and ask the twenty-odd makers in item 3's tables their questions | about **$500** | 6-8 weeks; 200-300 hours | Cheap, uses only what the lab owns, and turns the twin's scheduler into one that drives real stations. The makers' answers decide which instruments need a KVM or an arm pressing a button, while that can still change a purchase |
| 4 | **Measure CB 154 and fix `check_floor`** (item 2): a laser distance meter and a phone walk; MiR's own widths in the check | about **$500** | an afternoon, then 40-60 hours of code | Settles PR #441's "≈" positions and whether a MiR fits CB 154's doorways, and makes the floor check test the robot rather than its body |
| 5 | **Gripper pads** (item 5): printed TPU, then urethane cast on the two or three fingers that carry load, tested on a 2F-85 | about $500 | 2-3 weeks | Cheap and independent, but it needs a 2F-85 to test on, so it starts with the first gripper |
| 6 | **The rest of the controls** (item 4): the tray agent and the Shuttle controller on the rig, then the drawings for 14 docks and 12 trays | in item 4's $47,500, when trays are built | 300-400 hours | Waits for the rig's I/O list and program, which it copies |
| 7 | **Scan the building before a lease** (item 2) | about $3,000-5,000 a building | a day on site, a week to process | Only once a lease is close; until then there is nothing to measure |

Steps 2 to 5 also close #554's gaps in the order they matter here: the lab's first cut and milled parts (the rig's
plates, crank and rod), its first use of a scope on its own hardware (the make and break), its first scanned room, and
its first cast parts beyond PDMS.

## 1. A physical prototype of the tray coupling

### What is already decided

- **The coupling is Stäubli CombiTac uniq, the dock is ours.** Sterling, PR #318, 2026-11-18: "I think we need
  something more real and high-fidelity for the liquid, gas, and power transfer modules (quick disconnect, etc.) for
  the VLM". [`coupling.md`](coupling.md) and [`coupling.py`](../coupling.py) answered with two CombiTac frames
  (electrical above fluid, Stäubli's rule for fixed installations), align 4 cones and pins (4 mm radial, ±2°, 100,000
  mating cycles), and a dock of the lab's own design: a floating plate on a carriage on two HIWIN MGN12H guides, driven
  75 mm by a self-locking slider-crank (37.5 mm crank, 50 mm rod) and a 24 V worm gearmotor, with an igus E2 micro
  chain down to a valve bank. A vacuum pair (UCT08) followed on 2026-11-20.
- **The forces, make order and clearances are calculated, not measured.** `coupling.plugging()` gives 302 N to plug
  (286 N without vacuum) and about 14.7 N·m at the crank, from Stäubli's per-contact sliding forces and the rule that
  plugging is 1.5 times sliding. The pin lengths (`coupling.PROUD`) are drawn so that PE makes first (7.5 mm to go)
  and the LMFB pair last (2 mm); only the 10 Gbit module's 12 mm is Stäubli's. `coupling.md` lists what is "drawn,
  not dimensioned" and says "The sizes are chosen to fit, not sourced. The gearmotor isn't a selected part."
- **The tethered tray was dropped.** Round 4's igus e-spool from the rear wall was removed in round 7: "Let's remove
  the retractable line option for now. It overcomplicates things for now" ([`services.md`](services.md)). While its
  tray was out, its line spanned the shaft, so the extractor could fetch no other tray. So the docking coupling is the
  only way power and services reach a tray, and it is the piece to prototype.
- **The per-tray UPS is a bought unit.** [`ups.md`](ups.md): three Vertiv Liebert lithium units sized tray by tray
  (PSI5-800SRT2ULIN, GXT5LI-1500LVRT2UXLN, GXT5LI-3000LVRT2UXLN), about $29,500-31,000 for twelve. Each tray goes on
  battery once per transit, 34 to 4,546 times a year ([`upkeep.py`](../upkeep.py)).
- **The quote and the bench kit are already asked for, in a draft.** PR #331's
  [`procurement/infrastructure.md`](../procurement/infrastructure.md) section 7 has the e-mail to Stäubli, with the
  order numbers read from the configurator. Its question 7 asks for "a mock-up kit to test a dock and a plate on a
  bench". No price is published. The only figure is PR #410's estimate, 14 couplings at about $4,000 each
  ([`safety/handoffs.md`](../safety/handoffs.md), "410-6").
- **The grippers are bought, the fingers are ours.** Two Robotiq 2F-85s; `procurement/infrastructure.md` section 5
  asks Robotiq about "custom pads, ESD?" and "friction pads vs force". Item 5 below takes the pads.

The record behind these, in the threads:

- **Power by UPS, services by a disconnect in the bay.** Kardex told the lab it has no way to power a tray and offered a
  quick connect ([#53, 2026-04-02](https://github.com/vertical-cloud-lab/byu-vcl/issues/53#issuecomment-4179678435)); Sterling: "using a UPS is very feasible"
  ([04-03](https://github.com/vertical-cloud-lab/byu-vcl/issues/53#issuecomment-4184365004)). On PR #318 he asked for disconnects "only during transport, with an
  automatic connect happening in the picking bay" ([11-03](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6613794646)), then "Assume UPS for
  now" and dropped the retractable line ([11-04](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6638658450)). His "more real and
  high-fidelity" (11-18) was answered in CAD, with questions left for Stäubli and Kardex
  ([reply](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6991988622)); the vacuum pair answered his 11-20 ask
  ([comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7046840630), [reply on the 14 mbar rating](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7047025219)).
- **No bench test of anything on a tray has run.** PR #410 proposed timing a dock and putting an accelerometer on a
  tray; both were "Still open" on 12-05 ([PR #410](https://github.com/vertical-cloud-lab/byu-vcl/pull/410#issuecomment-7442379674)). #407 found "No precedent:
  nobody runs instruments inside a VLM" ([comment](https://github.com/vertical-cloud-lab/byu-vcl/issues/407#issuecomment-7212034341)). The only other bench test
  the search found is PR [#353](https://github.com/vertical-cloud-lab/byu-vcl/pull/353)'s, with spare graphite, for the crucible's nut torques.
- **The fingers.** "The 2F-85 can't load the cups as it is" ([11-04](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6622604608)); after
  Sterling's "needs it's own tool/end effector" ([11-13](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6867635611)) the arm got specimen
  fingers, caps over its own fingertips ([reply](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6867643108)). DAL PR #266 calls for "Stepped
  fingertips" to reach into the LPBF machine ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7041099336)), and Sterling wants
  "Custom end effector attachments, high-sensitivity force sensing (torque for example)" for the crucible work (the same
  11-04 comment).

### What is missing

No part of the coupling has been bought, built or measured. Six numbers the design rests on are open:

1. **The capture envelope.** Align 4 is rated for 4 mm and ±2°, and the model's tray stopped 2.9 mm off (2.5 mm across,
   1.5 mm low). How far off the real Shuttle stops is a question to Kardex (the extractor's repeatability), and how far
   off our floating dock still mates is a question for a bench.
2. **The plugging force,** and so the gearmotor. 302 N is a ceiling built from catalog figures. The real curve,
   with the couplings' springs and O-rings, sets the motor and tells whether the dead center holds with 175 N of springs
   and the fluid lines' pressure behind it.
3. **The make and break order, in millimeters.** Stäubli gives the order (the longer pin first) but not the lengths;
   `procurement/infrastructure.md` asks "how many mm apart PE, power and LMFB make". The contactor interlock depends on
   it.
4. **Contact resistance and heating** at the 30 A breaker, and the PE contact as the tray's bond path (Stäubli
   question 8, raised by the powder trays' grounding, [`../safety/powder-grounding-bonding.md`](../safety/powder-grounding-bonding.md)).
5. **Leaks and drips.** Air and N₂ at 6-8 bar, water at 3 bar and 8 L/min (does an LCT06 pair drip on a tray of
   instruments?), and the vacuum pair below Stäubli's 14 mbar, which the vacuum press needs (under 1 mbar).
6. **Life.** The bay dock of Shuttle 1 mates about 9,400 times a year, tray D's half 4,546 (`out/upkeep_model.json`).
   `upkeep.py` assumes an inspection every 10,000 mates and a dock link fault every 20,000 h. Both are guesses.

### The smallest prototype that tests it for real: one tray corner and one dock, on a bench

One real coupling (one tray half and one dock half, every module as `coupling.md` lists it), our dock exactly as
`coupling.py` draws it, and a fixture that stands in for the tray's side wall. No Shuttle, no full tray and no
instruments. Fewer modules would be cheaper, but they would not test the real thing: 175 N of the 302 N is the fluid
couplings' springs, so a frame without them would size the gearmotor wrong.

```
   bench frame (40 x 40 extrusion, 12 mm tooling plate)
   ┌──────────────────────────────────────────────────────────────────────────────┐
   │  DOCK (ours, as coupling.py)                       TRAY SIDE (fixture)       │
   │  gearmotor ─ crank ─ rod ─ carriage on 2 MGN12H                              │
   │                              └ floating plate ── pins ║ cones ── tray plate   │
   │  valve bank: contactor, LMFB relay, 4 valves,         ║  on a linear guide   │
   │  4 pressure sensors, vacuum block                     ║  along the mating    │
   │                                                       ║  axis, held only by  │
   │  sensors: crank encoder, head position, motor current ║  a 1 kN load cell;   │
   │  end sensors (M8), continuity on every pole           ║  shims set y, z, yaw │
   └──────────────────────────────────────────────────────────────────────────────┘
```

**The dock side** is built from the model. `coupling._panel()` already draws both plates with Stäubli's cut-outs
(L + 54 × 41 mm, R5 corners, Ø4.2 mm holes), so the plates can be exported from the model and cut as drawn: the
first check of the model is that the real modules drop into it. The crank and rod are the only parts that need a
mill (reamed pin bores with bronze bushings).

**The tray side** is the tray's bracket and plate on a short linear guide along the mating axis. A 1 kN S-beam load
cell is its only restraint along that axis, so the whole plugging force goes through it. Slotted holes and shims set
the offset across (y), the height (z) and the angle (printed or machined wedges for 1°, 2° and 3°), read with a dial
indicator.

**What it measures,** logged together at 1 kHz or better by a Raspberry Pi Pico (the lab's own board) under a Pi 5:
the load cell (a 24-bit bridge ADC such as an ADS1220), the crank angle (an AS5600 magnetic encoder on the crank
shaft), the head's position (a linear potentiometer on the carriage), the motor's current, both end sensors, and a
continuity line on every pole (PE, L1, L2, N, LMFB) through optocouplers at a few milliamps. The 10 Gbit link's state
comes from `ethtool` on the two hosts. That gives one force-displacement curve per stroke, with every make and break
marked on it.

**Utilities for the fluid tests:** house air through a regulator (or a small compressor); air in place of N₂ for
everything but a final check; a small recirculating water loop with a flow meter and two gauges; a two-stage
rotary-vane pump, a KF16 valve and an HVAC-style digital micron gauge (it reads from about 0.001 to 30 mbar, which
spans the 14 mbar question) for the vacuum pair. The vacuum block in the bays keeps a Pirani-piezo gauge, as
`coupling.md` asks; the cheap gauge is only for the bench.

### Parts and bill of materials

| Group | Parts | How made | Cost (to the nearest $500) |
|---|---|---|---|
| The coupling | One tray half and one dock half: CT-LMFB, CT-E3-2+PE, CT-E3-3, CT-DIP4, CT-10GBIT-RJ45; CT-E8-2 with an SCT03 pair, CT-E-UCT08-2 with an LCT06 pair, CT-E-UCT08-1 with the UCT08/10 pair; CT-HME-B/4 and CT-HME-S/4 ends; CT-SHR-HS hard stops; rails; contacts; Stäubli's crimp tool for the Ø3 mm contacts, or the contacts crimped by Stäubli | bought (order numbers in `procurement/infrastructure.md` §7) | **$4,000** (unpriced: PR #410's per-coupling estimate; the quote settles it, and could double it) |
| The dock's mechanics | two MGN12H guides and carriages; a 24 V worm gearmotor of about 20 N·m at 8-15 rpm (self-locking); crank, rod, pins and bushings; four shoulder screws and springs; an igus E2 micro chain; two M8 inductive end sensors; a motor driver with current sensing | guides, motor, chain, sensors bought; the plates (6 mm and 10 mm 6061) cut from the model's DXF by a cutting service; crank and rod milled | **$1,000** |
| The valve bank | a 3-pole contactor with a 24 V coil, the LMFB relay, two 3/2 valves (air, N₂), two 2/2 water valves, four pressure transducers, a KF16 isolation valve and an N₂ vent valve, DIN rail and terminals, push-in fittings and tube | bought | **$1,500** |
| Measurement | 1 kN load cell and ADC; encoder; linear potentiometer; current sensor; Pico and Pi 5; optocoupler board (perfboard, as the stirrer's junction board was); a 30 A DC bench supply and a meter that reads milliohms on four wires; thermocouples and a logger; two 10GBASE-T adapters and Cat 6A cords; a water loop (pump, reservoir, flow meter); a two-stage pump and a micron gauge | bought, plus one perfboard | **$2,000** |
| Frame and guard | 40 × 40 extrusion, a tooling plate, a polycarbonate guard with an interlocked door, an E-stop, wiring | bought; brackets, cable guides and sensor mounts printed on the H2D in PETG | **$1,000** |
| **Total** | | | **about $9,500** ($7,500-11,500, depending on Stäubli's price) |

Two add-ons, each worth its cost only after the dry tests pass:

- **The UPS stage (+$2,000):** one PSI5-800SRT2ULIN ($1,465-1,708, `ups.md`), the unit of six trays, behind the tray
  half, with a 500 W resistive load and NUT reading its card. It needs 120 V through the coupling, so it needs an
  enclosed rig, a GFCI and BYU EHS's sign-off first.
- **A motorized force stand (+$5,000):** a Mark-10 ESM303 ($3,595 at a dealer, snippet) with an M5-200 gauge ($1,410,
  Mark-10's 2026 price list) would measure Stäubli's plugging force apart from our dock. The inline load cell does the
  same job for less, so this is only worth it if the dock's own friction confuses the curve.

### The build

1. **Weeks 0-1: ask, and order the long-lead parts.** Send Stäubli the e-mail in `procurement/infrastructure.md` §7
   with the quantity changed to one pair for a bench test (and ask about a demonstration kit or a loan). Ask Kardex for
   the extractor's repeatability, which the capture test is judged against. Order the guides, gearmotor, valves and
   sensors.
2. **Weeks 1-3: the dock without Stäubli's parts.** Cut the plates from the model, build the dock, and run it against
   printed dummy halves (the modules' published envelopes) with springs that stand in for the couplings' 175 N. This
   proves the slider-crank, the float, the end sensors, the chain and the controller (item 4) while the coupling is in
   transit.
3. **When the coupling arrives (week 4-8, Stäubli's lead time is unknown):** crimp and fit the modules, plumb the
   fluid lines, and run the tests below.

About 150-200 hours of work: one student at about 20 hours a week, or two at 10, with someone who can sign off the
wiring checking it before the first stroke. 8-10 weeks on the calendar, most of it waiting for Stäubli.

### The test plan

| # | Test | How | Pass |
|---|---|---|---|
| T1 | Fit | the modules into the cut plates; the floating plate's travel; the springs' centering force | the modules seat; ±4 mm of float with no binding |
| T2 | Plugging force | dry, no offset, 10 strokes at Stäubli's test speed (600 mm/min, catalog p. 135) and at the dock's own speed | peak force under 302 N; the gearmotor at most two thirds of its rating; the head stays mated with the motor unpowered |
| T3 | Make and break | the continuity lines against the head's position, 10 strokes each way | PE first, LMFB last, as `coupling.PROUD` assumes; at least 1 mm between the last power pin and the LMFB pair; the break order mirrored |
| T4 | Capture | y and z offsets from 0 to ±5 mm in 0.5 mm steps; yaw and pitch 0, ±1°, ±2°, ±3°; five strokes at each | every stroke mates within ±3 mm and ±1°; the edge of the envelope found and recorded |
| T5 | Power | four-wire resistance of each pole at 10 A DC; temperature rise at 30 A DC through L1 and N for an hour; the contactor's coil wired through the LMFB pair, and its drop-out timed against the power pins' break | resistance within Stäubli's figure; no pole above the limit Stäubli gives; the contactor open before any power pin parts, at the fastest head speed |
| T6 | Signal | link-up time after the LMFB pair makes; iperf3 at 10 and 1 Gbit/s; error counters over 1,000 strokes | link up in a few seconds; no errors while mated |
| T7 | Fluids | air at 8 bar and water at 3 bar and 8 L/min: pressure decay mated, pressure drop at flow, the water left behind on each parting (an absorbent pad, weighed, 50 partings); vacuum: rate of rise between the two valves from under 1 mbar, mated | no measurable decay in 10 min; the drip per parting known; the vacuum pair's leak under the 10⁻³ mbar·l/s `coupling.vacuum_line()` assumed |
| T8 | Life | 10,000 dry strokes at about 10 s each (about 28 h), every 100th with the full sequence (pressure, vacuum, 10 A); T2-T7's numbers again at 1,000, 5,000 and 10,000; photos of the contacts and O-rings | no capture failure; force up less than 20 %; resistance less than double; leaks unchanged |
| T9 | UPS (add-on) | 1,000 transits with 120 V through the coupling: contactor open, 6-30 s on battery, mate, contactor closed; NUT logging | no UPS fault; the battery's charge recovers between transits; every transfer seen by the tray's software |

10,000 strokes is about a year of Shuttle 1's bay dock or two of tray D's half. The dock's own parts (guides, crank,
chain) can go on to 100,000 dry strokes in about 12 days, but that spends the Stäubli inserts' whole rated life, so it
is worth doing only with a second set of inserts or once the first are to be replaced.

### What it would change in the renders and the twin

- **`coupling.py`:** the measured make distances replace `PROUD`; the measured force replaces `plugging()`'s ceiling;
  the gearmotor becomes a selected part with its real size; any part that changed in the build (bushings, springs,
  sensor brackets) is redrawn. Then `services.py clearance` and `interference.py tray_dock` run again. The tight ones
  are the bay dock's 20.6 mm to the shutter and the pins' caps 18.6 mm from the tray's side.
- **A scan of the built dock** (the Bambu S1, item 2) set against `coupling.py`'s mesh checks what `coupling.md` calls
  "drawn, not dimensioned".
- **`upkeep.py`:** the measured docking cycle (contactor, valves, vent, stroke, link-up) replaces part of
  `transit_s` (6 s on the UPS per transit), and the dock inspection interval (`dock_inspect`, every 10,000 mates,
  assumed) and the dock link fault (every 20,000 h, assumed) get numbers from T8.
- **The digital twin ([PR #427](https://github.com/vertical-cloud-lab/byu-vcl/pull/427)):** `twin/facility.py`'s
  `ROBOT_H` books "about 6 min, assumed" per transfer, the tray's trip out of the Shuttle included. The measured
  docking time and a failure-to-mate rate (with a retry, and a person when the retry fails) replace part of that.
- **The renders:** the close-up `vlm_coupling` is re-rendered with the real stroke time and the real order.
- **Procurement:** Stäubli's questions 1, 3, 4 and 6 get answered by measurement, and the quote for 12 tray halves and
  14 dock halves (about $56,000 at $4,000 each) is placed knowing the part works, before about $0.5M of Shuttles.

### Summary

| | |
|---|---|
| Missing | any built or measured part; the six numbers above |
| Cost | **about $9,500** (+$2,000 with a real UPS) |
| Time | 8-10 weeks, about 150-200 hours |
| What it proves | that the dock mates a tray that stops off-center, with a known force, in the order the interlock needs, without leaking, for at least a year of cycles; or where it fails, before the couplings and Shuttles are bought |

The grippers are the other render-only piece the issue names. The 2F-85 itself is a bought, proven gripper; what is
untested is the lab's fingers and pads, which item 5 takes.

## 2. Scanning the real rooms

### What is already decided

- **The vertical lab's floor is a design floor, not a room.** `setup_lab.FLOOR_PLAN` puts every station on
  `warehouse.py`'s open hall: a 3.0 m aisle along x from -10,200 to 10,200 mm (two MiR250s passing), the north row's
  fronts at y = -1,562 and the south row's at -6,238 ([`tray_plan.md`](tray_plan.md), "The floor"). No building's
  walls, columns, doors, drains or ceiling are in it.
- **The checks a scan would have to feed** are in [`setup_lab.py`](../setup_lab.py):
  - `check_floor`: each docked MiR250 (800 × 580 mm), its approach lane and its pivot circle (494 mm radius) against
    every machine's plan rectangle and every target post's foot, with **30 mm** to spare; the aisle against all of
    them; `check_stops` does the same for the ICP-MS and BN stations' stops;
  - `check_trays`: on a tray, **10 mm** between two things solid to solid (`CLEAR_MM`), **5 mm** from the tray's lines
    and plate (`CLEAR_LINES_MM`);
  - the room: the Shuttles are 9,150 mm, so the room must be at least 9,170 mm (Kardex: the unit plus 20 mm), and
    31.5 ft to the sprinkler deflectors under NFPA 13's 18 in, or 33.0 ft under ESFR's 36 in
    ([`kardex_height.md`](kardex_height.md), `procurement/lab_answers.md`).
- **The candidate rooms are drawings and listings.** PR [#344](https://github.com/vertical-cloud-lab/byu-vcl/pull/344)
  laid out 3,000, 6,000 and 10,000 ft² high bays, and found 36 ft buildings in Springville, Bluffdale and Herriman; PR
  [#489](https://github.com/vertical-cloud-lab/byu-vcl/pull/489) looked at a small high bay and co-location. CB 154 is
  known from its annotated floor plan ([`cb154-annotated.pdf`](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/cb154-annotated.pdf)) and PR
  [#441](https://github.com/vertical-cloud-lab/byu-vcl/pull/441)'s true-scale three.js model, which draws every
  position without direct evidence dashed and marked "≈".
- **A part scanner is coming.** A Bambu Lab S1 ($1,699) has been on an ME order since 2026-11-26
  ([byu-vcl#285](https://github.com/vertical-cloud-lab/byu-vcl/issues/285#issuecomment-7201652805)); Sterling expects
  it in January ([#441](https://github.com/vertical-cloud-lab/byu-vcl/pull/441#issuecomment-7277590163)). It is a
  pre-order that ships about December 21, with a blue laser rated "0.02 mm + 0.06 mm/m volumetric", and its software
  needs a Windows PC with an Nvidia GPU of 6 GB or more; Sterling: "Approved"
  ([11-28](https://github.com/vertical-cloud-lab/byu-vcl/issues/285#issuecomment-7237151711)).
- **What photos of CB 154 gave.** The room is 25.78 × 31.38 ft inside, from the Facilities plan, which Gage's
  tape-measured sketch matches ([#434](https://github.com/vertical-cloud-lab/byu-vcl/issues/434#issuecomment-7250146562), [#31](https://github.com/vertical-cloud-lab/byu-vcl/issues/31#issuecomment-3970009050)).
  Sterling asked for a two-phone walk "to get a nice 3D reconstruction" (#441). It gave "still no single floor plan",
  with the scale drifting about 4× along the walk ([11-30](https://github.com/vertical-cloud-lab/byu-vcl/pull/441#issuecomment-7288096655)); the lenses agree
  to about 2%, but the stitched model "comes out 18–36% long and bent" ([12-01](https://github.com/vertical-cloud-lab/byu-vcl/pull/441#issuecomment-7299273592));
  and after Sterling's "positioning of things is off", "The atomizer was 1.1 m too deep"
  ([12-03](https://github.com/vertical-cloud-lab/byu-vcl/pull/441#issuecomment-7367133539)). "Two tape measurements would settle it"
  ([12-01](https://github.com/vertical-cloud-lab/byu-vcl/pull/441#issuecomment-7301998314)).
- **One clearance already waits on a measurement.** PR #441 draws a frame post in each strip doorway, leaving 0.77
  and 0.75 m; "A unit with its extinguisher is 0.79 m across", and "If the real doorways are clear, PR 441's model
  should lose the post" ([#444](https://github.com/vertical-cloud-lab/byu-vcl/issues/444#issuecomment-7279625191)).
- **The candidate buildings:** "Nothing was checked with a landlord, broker, official or either university"
  ([PR #489, 12-05](https://github.com/vertical-cloud-lab/byu-vcl/pull/489#issuecomment-7442656571)).

### What is missing

Nothing in the vertical lab has been measured in a real room, and no thread has considered phone LiDAR, a terrestrial
scanner or the slab's flatness. The floor checks pass on a hall with no columns, a
perfectly flat slab and a ceiling that is wherever it needs to be. For a lease, three things decide whether the design
fits: columns and doors against the 30 mm MiR margins and the aisle, the lowest thing overhead (joists, sprinkler
deflectors, lights, ducts) against 9,170 mm and the sprinkler rules, and the slab under the Shuttles and along the MiR
routes.

### How a scan checks `setup_lab.py`'s floor and the MiR routes

1. **Register the scan to the design's frame.** Pick the origin where the first Shuttle will stand and line x up with
   the aisle, using three or more surveyed control points (column centers or targets). The registration error goes
   straight into every margin, so it is reported with the check.
2. **Cut the cloud into the slices the checks need:**
   - **a plan slice from the floor to 1,800 mm:** the MiR's safety scanners see a plane at 200 mm and its 3D cameras
     up to 1,800 mm ([MiR250 user guide](https://jk.solemedia.de/fileadmin/daten/Bilder/Intralogistik/MiR_Transportsystem/MiR100_MiR200/mir250_user_guide_12_en.pdf),
     p. 73): walls, columns, door frames, drains' covers, anything a MiR's own map would see;
   - **a plan slice at 1.0-2.0 m:** panels, eyewash stations, extinguishers, door swings, what an arm or a person
     meets;
   - **the ceiling:** the underside of joists, deflectors, lights, ducts and cable trays over each Shuttle's
     footprint and the scissor lift's bay;
   - **the floor:** an elevation map on a 50-100 mm grid, for slope, steps at joints and trench drains, and
     flatness under each Shuttle's feet.
3. **Turn the slices into obstacles in `setup_lab.py`'s frame** (a new `ROOM` table of polygons beside
   `FLOOR_PLAN`), and add them to `machine_rects()`, so `check_floor` and `check_stops` run their 30 mm tests against
   the real room with no change to their logic. A new `check_room()` adds what the hall never needed: each footprint
   inside the walls, the panels' NEC 110.26 working space, egress widths, the Shuttles' height under the lowest
   overhead obstruction, and the slab's slope and steps along every MiR lane against MiR's published floor limits.
4. **The MiR's own map.** A MiR250 maps a room with its own scanners. Until one is in the room, the scan's low slice
   is the same picture: the routes `check_floor` draws (dock, lane, pivot) can be checked against it, and
   `audit_mir.py` re-run on the real floor.
5. **For CB 154**, the scan replaces PR #441's "≈" positions with measured ones, and gives the true room the
   vertical lab's first pieces (the coupling rig, the first tray) will be tested in.

Free tools do all of this: [CloudCompare](https://www.cloudcompare.org/doc/wiki/index.php/Align) aligns by three or
more point pairs and refines with ICP, measures signed distances to a mesh exported from `setup_lab.py`, cuts a slab
into polylines (*Cross Section*) and grids the floor (*Rasterize*); Open3D does the same from a script
(`registration_icp`, `segment_plane`,
[`RaycastingScene.compute_signed_distance`](https://www.open3d.org/docs/release/tutorial/geometry/distance_queries.html)).

### MiR's own limits, which the scan has to check

From MiR's spec sheet ([MiR250 Specifications, 2023-06-28](https://www.hartfiel.com/wp-content/uploads/2024/04/MiR250-Specs.pdf)):

- **Steps and gaps:** 0-20 mm is fine; above 20 mm "Instructions must be followed"; above 30 mm "Not recommended,
  risk of personal injury"; above 50 mm "Prohibited". Maximum incline ±5% at 0.5 m/s. The floor's elevation map
  answers these along every lane.
- **Doorways:** 1,500 mm with the default footprint and SICK safety configuration, 1,000 mm with a dynamic footprint,
  800 mm with a minimized footprint and muted protective fields. CB 154's strip doorways as PR #441 models them (0.77
  and 0.75 m with the frame posts) are narrower than even the 800 mm, so whether the posts are real decides whether a
  MiR gets in at all.
- **Corridors and pivoting:** a corridor of 1,450 mm by default (900 mm minimized and muted), two robots passing in
  3,000 mm (the design's aisle), and 1,800 mm to pivot (1,200 mm minimized and muted).
- **Positioning:** "Moving to position" is ±60 mm by ±85 mm and ±4°; docking to a VL-marker is ±3 mm. Away from its
  markers the robot's own error is two to three times the floor's margin, so a scan's few millimeters matter only at
  the docks.

**What that means for `check_floor`, before any scan.** It turns the MiR on the spot inside its own body's circle (the
494 mm half-diagonal plus the 30 mm margin, 1,048 mm across) and drives it down a 640 mm lane. I re-ran its dock logic
from `out/tray_plan.json` with MiR's pivoting widths in place of the body's (a script in this session, not committed):

| Pivot width | Docks that pass (of 13) | New failures |
|---|---|---|
| 1,048 mm (the body, as written) | 11 | none: `repowder` and `sieve_cell` fail on the rePowder's own rectangle, as since round 14 |
| 1,200 mm (minimized footprint, muted fields) | 7 | `vlm`, `vlm2` and `packaging` find no pivot spot on their dock lines within 4 m; `fumehood`'s lane meets the DED's post |
| 1,800 mm (default) | 3 | also `aconity`, `ded`, `fumehood` and `machining`; `instron_small`'s lane meets `instron_floor`'s post |

A MiR can still reach a dock along a curve from the aisle, which `check_floor` doesn't model, so this is not a finding
that the floor fails. It is a finding that the check passes the body, not the robot: it should either take MiR's
widths or model the curve, and a scanned room should be checked against MiR's widths.

**The slab.** Kardex's spec sheet makes the unit plus 20 mm "the absolute minimum measure. Possible floor / ceiling
unevenness and slope must be considered therein" ([Kardex spec sheet](https://products.storemorestore.com/hubfs/StoreMoreStore/Kardex-Vertical-Lift-Module/VLM-Option-6-120x34Medium-Specification-Sheet.pdf)),
and publishes no flatness tolerance, so that is a question for Kardex. F-numbers (ASTM E1155) come from a profiler or
a level; a scan can compute them, but laser-derived numbers have differed from a Dipstick's by up to 7.8 FF and 6.4 FL
points, and the contractors' association advises against them for compliance
([ASCC, 2019](https://ascconline.org/Home/News/articleType/ArticleView/articleId/113/Laser-Scanning-for-F-numbers-A-Caution-Specification-Compliance)).
So the scan's elevation map serves the MiR lanes, and a level (Leica rents an LS15 at $400 a week) checks the slab under
each Shuttle against Kardex's figure.

### Ways to scan, against the margins the checks use

The checks set the bar: **30 mm** on the floor (`check_floor`), **10 mm** and **5 mm** on a tray (`CLEAR_MM`,
`CLEAR_LINES_MM`), and **20 mm** between a Shuttle and the room's height (9,170 mm for a 9,150 mm unit). A method is
good enough when its error is a small part of the margin it feeds. The research behind this table was done on
2026-12-09; *snippet* marks figures from search results only.

| Method | Accuracy | Rooms / 11 m ceilings / parts | Cost to buy, rent or hire | Time on site | Good enough for the 30 mm floor / 10 mm tray gaps / 20 mm room height |
|---|---|---|---|---|---|
| **Phone LiDAR** (iPhone or iPad Pro; Polycam, SiteScape, 3D Scanner App, Scaniverse) | 1-2 cm locally (check-point RMS 1.4-1.8 cm, [Spreafico 2021](https://doi.org/10.5194/isprs-archives-XLIII-B1-2021-63-2021)); the error grows with capture time ([Teppati Losè 2022](https://doi.org/10.3390/rs14174157)); across two rooms a 10 cm wall came out about 40 cm thick, and three rooms failed ([Díaz-Vilariño 2022](https://doi.org/10.5194/isprs-archives-XLIII-B4-2022-303-2022)) | one room, roughly / no: the sensor reaches 5 m ([Apple](https://www.apple.com/newsroom/2020/03/apple-unveils-new-ipad-pro-with-lidar-scanner-and-trackpad-support-in-ipados/)) / about ±1 cm | free to $300-400 a seat a year ([Polycam](https://poly.cam/pricing)); a phone the lab has | 15-30 min a room (estimate) | no / no / no: it finds a meter-sized error like #441's atomizer, not a 30 mm one |
| **Matterport Pro3** | ±20 mm at 10 m ([Matterport](https://matterport.com/store/product/cam-mc300-x)); under 24 mm, RMS 16 mm or less, against a terrestrial scanner in four rooms including a 42 m hall ([Honti 2025](https://acta.uni-obuda.hu/Honti_Erdelyi_Funtik_160.pdf)) | yes / yes / no | $1,995 plus a plan; capture services $400-1,000 for 4,000-13,000 ft² (snippet) | 6-22 min for the 42 m hall | marginal / no / yes |
| **Terrestrial laser scanner, rented** (Leica RTC360, FARO Focus Premium, Trimble X7 or X9, Leica BLK360) | 1σ at 10 m: RTC360 1.9 mm ([datasheet](https://infrabooking.aalto.fi/kokvar/tilakuvat/aaltoinfra/210907101508_leicartc360ds.pdf)), Focus Premium 2 mm ([brochure](https://content.dicarlotech.com/hubfs/FARO/Premium/Brochure-FocusPremium-ENG-0925.pdf)), X7 2.4 mm ([datasheet](https://www.korecgroup.com/wp-content/uploads/2020/02/Trimble-X7-Datasheet.pdf)), X9 2.3 mm ([spec](https://frontierprecision.com/wp-content/uploads/2025/01/Frontier-Precision-Trimble-X9-3D-Laser-Scanning-System-Spec-Sheet.pdf)), BLK360 4 mm ([Leica chart](https://dr.leica-geosystems.com/-/media/files/leicageosystems/products/laser-scanner/tls%20comparison%20chart%201125%20en%20lr.pdf)) | yes / yes / outlines only | RTC360 $3,550 a week with shipping, software extra, insurance required ([Leica rentals](https://rentals.leica-geosystems.com/product-list.cfm)); X9 kit with tablet and software $820 a day, $3,280 a week ([Duncan-Parnell](https://duncan-parnell.com/geospatial-equipment-for-rent)); X7 $1,000 a day ([Frontier Precision](https://frontierprecision.com/support/rentals)); BLK360 $500 a day ([Kwipped](https://www.kwipped.com/rentals/product/leica-blk360-g2/30027)); [Monsen](https://monsenengineering.com/locations/salt-lake-city-ut/) in Salt Lake City lists the X7 without a rate | 1-3 min a setup | yes / borderline / yes |
| **A scanning firm** (terrestrial or SLAM) at a stated USIBD Level of Accuracy | LOA30 is 5-15 mm, LOA40 1-5 mm ([USIBD](https://usibd.org/level-of-accuracy/); snippet) | all | $0.03-0.15/ft², point cloud only, travel extra ([PMC](https://pmcorp.com/services/reality-capture-and-cad-services/laser-scanning-reality-capture/laser-scanning-process-and-pricing/)); $0.20-0.70/ft² with a $3,000 minimum for commercial work, from a firm that serves Salt Lake City ([The Future 3D](https://www.thefuture3d.com/answers/how-much-does-warehouse-scanning-cost/)) | a tripod scanner covers 20,000-40,000 ft² a day, so 10,000 ft² in 2-4 h | yes at LOA30 / no / yes |
| **Handheld SLAM** (Leica BLK2GO, NavVis VLX 3, Emesent Hovermap ST-X) | BLK2GO ±10 mm indoors in a 2-min scan ([spec](https://entertainment.leica-geosystems.com/wp-content/uploads/2024/08/BLK2GO_SpecSheet.pdf)); VLX 3 6 mm mean and 18 mm maximum without control points, 4 and 14 mm with them ([Kersten and Marsmann 2025](https://isprs-archives.copernicus.org/articles/XLVIII-1-W6-2025/107/2025/)); Hovermap ±10-15 mm ([Emesent](https://knowledge.emesent.com/articles/hovermap-specifications)) | yes / yes / no | BLK2GO $700 a day ([Kwipped](https://www.kwipped.com/rentals/product/leica-blk2go/30028)); the others by quote | 10,000 ft² in 20-40 min (estimate) | only with control points / no / yes |
| **Bambu Lab S1** (ordered) | 0.02 mm + 0.06 mm/m with the blue laser, 0.06 mm + 0.1 mm/m in infrared; Bambu's own figures ([BambuHub](https://bambuhub.net/articles/bambu-s1-scanner-launch)) | no / no / parts from 5 mm, 180-600 mm from the laser, up to 732 × 612 mm a frame | $1,699, ordered ([#285](https://github.com/vertical-cloud-lab/byu-vcl/issues/285#issuecomment-7201652805)) | minutes a part | no / yes / no |
| **Laser distance meter** (Leica DISTO X6 class) | ±1.0 mm to 250 m, ISO 16331-1 ([datasheet](https://shop.leica-geosystems.com/sites/default/files/2024-04/Leica%20DISTO%20X6%20data-sheet_2404_V1.11_EN_updated.pdf)) | single distances / yes / no | €649 (snippet) | minutes | spot checks / no / yes |

**What the margins say.** Only a terrestrial scanner (rented, or a firm's) holds the floor's 30 mm with room to spare
and reaches a high bay's ceiling. Phone LiDAR is a sketch. Handheld SLAM holds the floor only with surveyed control
points. No room scanner holds a tray's 10 mm gaps: that is the S1's job, part by part, and an S1 mesh in millimeters can
stand in for an instrument's model in the tray plan's FCL check.

### What we recommend

1. **CB 154, now:** a laser distance meter for the two measurements #441 asked for, the doorways (against MiR's 800 mm)
   and the ceiling, and a phone LiDAR walk for the furniture. That settles PR #441's "≈" positions and the doorway
   question in an afternoon. When the coupling rig and the first tray go in there, a day of a rented terrestrial
   scanner (or a borrowed one: ask BYU's civil engineering and construction management programs first) gives the room
   at 2-3 mm.
2. **Before any lease:** a terrestrial scan of the building by a firm at LOA30 or better, with 4-6 surveyed control
   points (one at the design's origin), E57 files, target residuals, a floor elevation map and plan slices; or a week's
   rental, if someone in the lab will register it.
3. **The S1, for parts:** the as-built dock and plate (item 1), the doser and the CubXL into the tray plan, and each
   instrument as it arrives, in place of the makers' envelopes.
4. **The code:** a `ROOM` table and `check_room()` in `setup_lab.py`, and `check_floor` at MiR's widths.

### Summary

| | |
|---|---|
| Missing | any measured room; MiR's own widths in `check_floor`; Kardex's floor tolerance |
| Cost | CB 154: about **$500** for a laser distance meter (the phone scan is free), about **$1,000** more for a day of a rented scanner; a candidate building: about **$3,000-5,000** each through a firm; the S1 is bought |
| Time | an afternoon for CB 154's measurements; a day on site and a week to process a building; 40-60 hours for `check_room()` and MiR's widths |
| What it proves | that the design's floor fits a real room at MiR's own widths, that the Shuttles clear the lowest thing overhead and the sprinkler rules, that the slab under them is flat enough, and, for CB 154, the true room where the rig and the first tray will stand |

## 3. Instrument integration standards

### What is already decided

- **Python, not ROS.** To the VLM dealers: "Ultimately, we just want to control the machine with Python … we can write
  our own Python wrapper for it" ([#53, 2026-03-31](https://github.com/vertical-cloud-lab/byu-vcl/issues/53#issuecomment-4165082130)). Sterling, for the arms:
  "we will probably end up using the python package directly rather than ROS or ROS2"
  ([robot-arms#5](https://github.com/vertical-cloud-lab/robot-arms/issues/5#issuecomment-6089392760)).
- **What the lab asks of every instrument** is written once, in
  [`procurement/lab_answers.md`](../procurement/lab_answers.md), "Automation: what we need from an instrument",
  ranked: (1) "Remote start and stop, and a status read-back, over Ethernet or RS-232 (an API, SDK, OPC UA, Modbus or a
  documented command set), or at least digital I/O. A workflow scheduler drives everything"; (2) a sample position a
  robot can reach; (3) doors and lids that open on command; (4) data export in an open format; (5) unattended
  operation with readable error states and no pop-ups. Each vendor's section in `procurement/` records what it
  publishes ("Interfaces:"), and most say "not published".
- **One workaround is already in the design:** the Keyence VHX-7000's controller has no documented API or remote
  desktop, so a PiKVM V4 Mini (HDMI capture and USB keyboard and mouse) sits on it ([`instruments_r7.md`](instruments_r7.md)),
  after Sterling's "Probably has to be a windows x86 SBC" ([PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6638658450)). The CubXL's
  EZstat Pro has no clean API either: Remote Desktop, ActiveX, LabVIEW, or NI-DAQmx on x86
  ([DAL#221](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/221#issuecomment-6644794557)).
- **CubOS already speaks SiLA 2.** Upstream CubOS added an optional SiLA 2 server on 2026-10-20 (`33af837`), now in
  the lab's fork ([`docs/sila.md`](https://github.com/vertical-cloud-lab/CubOS/blob/0f58bbe/docs/sila.md) at
  `0f58bbe`): a status feature, an observable `ExecuteProtocol(ProtocolName, RunId)` with `CancelRun`, and run results
  and artifacts, in front of CubOS's own HTTP API. Clients choose a preset; they can't send arbitrary motion. It is
  "validated offline; physical validation is pending". The CubXL's Pi ran `496819c` (2026-09-14) on 11-26
  ([PR #348](https://github.com/vertical-cloud-lab/byu-vcl/pull/348#issuecomment-7184009601)), which predates it.
- **The robots' interfaces are known:** the UR's RTDE, Modbus, Dashboard and ROS drivers, the MiR's REST API and I/O
  module (`procurement/infrastructure.md` §4); the 2F-85 over Modbus RTU through the wrist (§5). The Kardex's host
  interface is not published; the dealers in [#53](https://github.com/vertical-cloud-lab/byu-vcl/issues/53) said
  software integration is possible (§1). Modula, the alternative, sells "OPC-UA Telemetry" (§2).
- **The atomizer:** [DAL#151](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/151) asked AMAZEMET how a
  PC talks to the rePowder ("Any API (REST, OPC UA, Modbus)? Does our unit have the Advanced Control Cabinet?").
  Sterling, 2026-10-07, while AMAZEMET's answer on data export was awaited: "a camera positioned above the HMI is
  probably the quickest way to get settings and readings into the run log". The Advanced Control Cabinet (an industrial
  GPU and a high-speed PLC) was announced in November 2025 and the lab's manual is the 04/2023 revision, so "Assume our
  unit is the pre-ACC generation and that the API does not apply to it" ([DAL#151](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/151#issuecomment-6353384327)).
  The HMI has Ethernet, USB and serial; the ultrasonic generator 0-10 V outputs and RS-485 (Modbus RTU); the furnace's
  controller RS-232 and Ethernet ([Sterling, 10-07](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/151#issuecomment-6353384452)). The capture plan's last
  two steps wait for AMAZEMET's OK ([11-28](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/151#issuecomment-7237066318)): VNC in view-only monitor mode
  and EasyWeb or FTP for the logs, and an isolated tap on the generator's 0-10 V power output, since AMAZEMET's
  controls already hold the generator's one Modbus link ([10-07](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/151#issuecomment-6353384551)). The lab computers it would hang off are
  [#114](https://github.com/vertical-cloud-lab/byu-vcl/issues/114), [#122](https://github.com/vertical-cloud-lab/byu-vcl/issues/122)
  and [#154](https://github.com/vertical-cloud-lab/byu-vcl/issues/154), all open.
- **What the lab runs today:** MQTT on HiveMQ between the color sensor, the OT-2 and the Hugging Face Space
  ([#194](https://github.com/vertical-cloud-lab/byu-vcl/pull/194)); the OT-2's HTTP API; the CubXL and the doser over
  SSH from GitHub comments; the Bambu printers over LAN MQTT and FTPS, under the cloud lock CLAUDE.md describes.
- **No scheduler has been chosen.** The digital twin (PR #427) schedules simulated stations; nothing drives a real
  one. PR #377 has "The scheduler" drive the stack lights "directly over HTTP or Modbus/TCP"
  ([comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/377#issuecomment-7074809137)), and PR #474 names one too; neither says what it is.

### What is missing

A table of every instrument's interface, a decision on the layer they all plug into, and a driver or workaround for
each one that has no published interface. The tables below are the first; the next two sections are the second and what
the lab's own devices should do.

### Every instrument and its control interface

*Ready* means a documented interface a driver can use now. *Driver to write* means a documented protocol and no
driver. *Workaround* means no remote interface: GUI automation on the instrument's PC, a KVM, a contact input, or the
arm pressing a button. *Ask vendor* means the answer decides between those. *Ours* means the lab designs it. Checked
on 2026-12-09; *snippet* marks a figure from a search result only.

**Characterization, preparation and test**

| Instrument (tray) | What the maker documents | Standard | Open driver | Verdict |
|---|---|---|---|---|
| Hitachi TM4000PlusII SEM, Oxford AZtecOne EDS (D) | PC software; nothing remote published for the II. The current PlusIII adds recipes and "writing Python programs to control the TM4000PlusIII" ([Hitachi, 2026-02-24](https://hte.hitachi-hightech.com/blog/introducing-the-tm4000plusiii-tabletop-microscope)). AZtec queues unattended runs inside itself, with no external API; its H5OINA files are HDF5 | none published | none (h5py reads H5OINA) | **ask vendor:** the PlusIII's scripting, a network trigger, AZtec remote |
| Rigaku MiniFlex 6G XRD (D) | The Rigaku Automation Interface (RAI): "You can run experiments directly from your own Python code", and the host "requests bulk results over Ethernet using TCP/IP"; the MiniFlex is listed; no price ([RAI](https://rigaku.com/products/lablinc-studio/rai)). LabLinc Studio also offers robot-compatible enclosure doors ([LabLinc Studio](https://rigaku.com/products/lablinc-studio)) | Rigaku's own, over TCP/IP | Rigaku's | **ready:** buy RAI |
| Plastometrex PLX-Benchtop (E) | PLX software; AutoStage (Q4 2026) queues tests from the GUI; no API ([TCT](https://www.tctmagazine.com/plastometrex-to-roll-out-plx-autostage-for-automated-pip-testing-later-this-year/), snippet) | none | none | **ask vendor** |
| KLA iMicro nanoindenter (E) | InView, with in-app "experiment scripting"; no external API ([brochure](https://www.kla.com/wp-content/uploads/iMicro.pdf)) | none | none | **workaround:** GUI automation of InView on its PC; ask KLA |
| Malvern Mastersizer 3000 + Aero S (E) | SOPs and SOP playlists, export to a LIMS; the Auto-Lab autosampler is for wet dispersion only; no API (snippets) | none | none | **workaround:** GUI automation of an SOP; ask Malvern |
| Keyence VHX-7000 (K) | LAN, USB, DisplayPort and an "External remote input: Pause/recording non-voltage input"; no API or remote desktop ([datasheet](https://boisestate.edu/coen-imfl/wp-content/uploads/sites/690/2023/12/VHX-7000_Datasheet.pdf)) | a contact input | PiKVM (the lab's plan) | **workaround:** PiKVM and the contact input |
| ZwickRoell zwickiLine Z5.0 + testXpert III (L) | No remote API for testXpert. autoEdition3 "is used in all our automated testing systems": "ASCII or ODBC as standard... OPC, REST, or Oracle can also be implemented upon request" ([autoEdition3](https://www.zwickroell.com/en/testing-software/autoedition3)) | OPC or REST, made to order | none | **workaround:** ZwickRoell's autoEdition3, price not published |
| Mitutoyo HM-220 Type D + AVPAK (L) | AVPAK on a PC; RS-232, Digimatic and USB as data outputs; a "Form EIO" robot interface through a PLC is described for the HR-600 and HR-620, not the HM-200 (snippets) | RS-232, data out | none | **ask vendor:** a start and a done signal for the HM-220 |
| Bruker S2 PUMA Series 2 XRF (M) | SPECTRA.ELEMENTS can be "controlled remotely or via an external PC"; AXSCOM talks "with process control units"; an Automation version takes samples from a conveyor or a robot at the back ([Bruker](https://www.bruker.com/en/products-and-solutions/elemental-analyzers/xrf-spectrometers/s2-puma-series2.html)). AXSCOM's protocol isn't published | AXSCOM, Bruker's own | none | **ask vendor:** AXSCOM's spec and the Automation version's handshake |
| Instron 68SC-2 and 68FM-100 + Bluehill Universal (floor) | "The Bluehill API is included with the standard purchase of Bluehill Universal": Visual Studio .NET, for "exporting, importing, starting, etc." ([API sheet](https://www.instron.com/wp-content/uploads/2024/07/bluehill-universal-application-programming-interface-2.pdf)) | .NET | none | **ready:** a thin .NET bridge to Python |
| A&D HR-202i balance (B, under the multi-doser) | RS-232C commands Q, S, SI, SIR, R (re-zero), TR (tare) and CAL ([manual](https://www.aandd.jp/products/manual/balances/hr-i.pdf), pp. 32, 45, 50) | RS-232C | the lab's own [`chain_rig.py`](https://github.com/vertical-cloud-lab/powder-doser/blob/831f0cb/cad/chain-carousel-v12/test/chain_rig.py) | **ready** |
| NuVant EZstat Pro (A, with the CubXL) | EZware (LabVIEW) only; inside is an NI USB-6221 OEM ([`ezware-map.md`](../../potentiostat/ezstat-pro/ezware-map.md), §5) | NI-DAQmx over USB | [nidaqmx-python](https://github.com/ni/nidaqmx-python) | **driver to write,** on an x86 host (NI has no ARM build); Remote Desktop works today |
| Opentrons OT-2 (A) | an HTTP API on port 31950 with an OpenAPI schema; the Python Protocol API ([docs](https://docs.opentrons.com/http/api_reference.html)) | HTTP; a community SiLA 2 server | [PyLabRobot](https://github.com/PyLabRobot/pylabrobot/tree/bc808f7/pylabrobot/opentrons/ot2), [ot2-controller](https://github.com/FlorianBauer/ot2-controller) (SiLA 2, last pushed 2023), [AD-SDL ot2_module](https://github.com/AD-SDL/ot2_module) | **ready,** once it has a network link again (none since 2026-11-10, CLAUDE.md) |
| LECO PX500 polisher, MX400 mounting press (F) | touchscreens with stored methods; the PX500 has a "two-point start"; no remote, network or I/O published ([PX series](https://www.leco.com/instrument/px-series-grinder-polishers/), [presses](https://www.leco.com/instrument/mounting-presses/)) | none | none | **workaround:** the arm presses Start (check what the two-point start allows); ask LECO |
| Nabertherm NAT 15/65 furnace, B510 or C550 controller (F) | USB for NTLog; an optional Ethernet module gives "Modbus TCP" to a superordinate system, with the register map from Nabertherm Service ([manual M03.0022](https://nabertherm.com/sites/default/files/noindex/2024-05/M03.0022_Englisch_2024-04.pdf), §15) | Modbus TCP | [nabertherm](https://github.com/srinath-chakravarthy/nabertherm) (pymodbus, for the older Series 400 map) | **driver to write:** buy the module, ask for the map |
| Retsch AS 200 control sieve shaker (sieving cell, floor) | USB to EasySieve, which runs "the necessary measurement and weighing procedures"; protocol unpublished ([Retsch](https://www.retsch.com/products/sieving/sieve-shakers/as-200-control/)) | USB, unpublished | none | **workaround:** EasySieve GUI automation, or the arm presses Start; ask Retsch |
| Inert PureLab HE glovebox (floor) | a PLC and color HMI, an automatic antechamber option; the manual names no network ([manual](https://www.nist.gov/document/innovative-technology-inert-purelab-glove-boxmanual)); a 2018 article: a Siemens S7-1200, and "Remote access is available" ([3DPrint](https://3dprint.com/202115/inert-siemens-glovebox/amp/)) | none published | none | **ask vendor:** remote access, the tag map, Modbus TCP or OPC UA |
| The tray glovebox (K) | our PLC | our choice | n/a | **ours:** specify Modbus TCP or OPC UA in its design |
| Agilent 7850 ICP-MS + SPS 4 (ICP-MS station) | MassHunter runs the SPS 4's queues; no API; a remote start signal only for laser ablation or "Other" sample introduction ([help](https://icp-ms.help.agilent.com/en/HowTo/Help/IC_Dialog-Box/Settings_dialog_box_IC.htm)); ICP Go, a paid option, runs predefined batches from a browser ([ICP Go](https://www.agilent.com/en/p/spectroscopy/atomic/icp-ms/software/go), snippet) | none published | none | **workaround:** browser automation of ICP Go; ask Agilent |
| SCP DigiPREP hot block (ICP-MS station) | Go2Temp over RS-485 to USB, up to 8 blocks (snippet) | RS-485, unpublished | none | **workaround:** Go2Temp's GUI; ask SCP |
| HORIBA QPrep acid dilutor (ICP-MS station) | Windows software over USB builds batch files (snippet) | USB, unpublished | none | **workaround:** GUI automation; ask HORIBA |
| Specac Atlas Autotouch 15T press + Edwards RV3 pump (B) | a touchscreen with six stored programs; no PC or remote listed ([Specac](https://specac.com/product/autotouch-press-high-throughput-xrf-press/)); the pump has an on/off switch | none | none | **workaround:** the arm presses Start; the pump on a switched outlet that stays off after an outage |

**Fabrication, PCB assembly and the floor's machines**

| Equipment (tray or station) | What the maker documents | Standard | Open driver | Verdict |
|---|---|---|---|---|
| Bambu Lab H2D, A1 mini (C) | LAN mode: MQTT over TLS on 8883, FTPS on 990, a camera stream. Since Authorization Control (January 2025), a printer bound to Bambu's cloud rejects unsigned start, pause and stop; third-party control needs LAN-only mode with Developer Mode, which gives up the cloud and Bambu's support ([Bambu](https://blog.bambulab.com/updates-and-third-party-integration-with-bambu-connect); CLAUDE.md, "Printing") | MQTT, FTPS | [bambulabs_api](https://github.com/BambuTools/bambulabs_api) (H2D untested), [ha-bambulab](https://github.com/greghesp/ha-bambulab), [OpenBambuAPI](https://github.com/Doridian/OpenBambuAPI) (protocol notes) | **workaround:** Bambu Studio driven as the lab's account, today's `@claude-print` route. A driver over MQTT and FTPS only if the lab accepts Developer Mode |
| Formlabs Form 4, two (G) | the Local API: PreFormServer over HTTP, on Windows or macOS; `POST /scene/print/` with `print_now` starts a print or queues it; a Web API for printers, queues and history ([Local API](https://formlabs-dashboard-api-resources.s3.us-east-1.amazonaws.com/formlabs-local-api-v0.8.8.html)) | HTTP | Formlabs' Python SDK ([developer.formlabs.com](https://developer.formlabs.com/)) | **ready,** on a Windows or macOS host; the arm swaps the build platform (Form Auto fits only the Form 3 and 3+, [Formlabs](https://formlabs.com/3d-printers/form-auto/)) |
| Form Wash, Form Cure (G) | a knob and buttons; the Wash's USB port is "for firmware updates" only ([manual](https://blueskybio.com/caffeine/uploads/files/documents/DOWNLOAD%202%20-%20FORM%20WASH%20%282nd%20Gen%29%20Manual.pdf)) | none | none | **workaround:** the arm presses the buttons |
| SnowX SnowPod, two (I) | not published: the SnowPath slicer runs offline; a camera and sensors pause a print; on Kickstarter since 2026-12-08 ([3DPrinting.com](https://3dprinting.com/news/snowx-launches-a-desktop-metal-3d-printer-on-kickstarter/)) | not published | none | **ask vendor** |
| Makera Carvera CNC (M) | Wi-Fi or USB, firmware based on Smoothieware; a text protocol on TCP 2222 (upload, `play`, `suspend`, `resume`, `?`); a manual door | text over TCP or USB | [Carvera_Controller](https://github.com/Carvera-Community/Carvera_Controller) (community), [Makera's](https://github.com/MakeraInc/CarveraController) | **driver to write** (TCP 2222); the arm opens the door |
| Sentry Air ductless hood (M) | a blower switch; filter saturation shown by a color-change strip and a gauge; no outputs (manual, snippet) | none | none | **workaround:** a relay on the blower, and the lab's own airflow or VOC sensor |
| DDM Novastar SPR-45VA stencil printer (H) | a pneumatic squeegee and frame lift, manual X, Y, θ and Z, optional vision on its own PC; no remote interface ([sheet](https://pentalogix.com/pdf/SPR_45VA_Stencil_Printers.pdf)) | none | none | **ask vendor;** else the arm presses its buttons |
| Opulo LumenPnP v4.2 (H) | OpenPnP on a PC sends G-code over USB; its event scripts (Startup, Job.Finished) get full access to the program; no network API ([OpenPnP scripting](https://github.com/openpnp/openpnp/wiki/Scripting)) | serial over USB | [OpenPnP](https://github.com/openpnp/openpnp) | **driver to write:** a Startup script that opens a local socket to load and run jobs |
| Puhui T-962A reflow oven (H) | a keypad only; open firmware adds serial commands at 115200 8N1 (`reflow`, `bake`, `select profile`, `stop`, `values`) | serial, open firmware only | [T-962-improvements](https://github.com/UnifiedEngineering/T-962-improvements) (last release 2018) | **driver to write,** after reflashing |
| AconityMIDI+ LPBF (floor) | AconitySTUDIO's REST and WebSocket API, with a Python client: `start_job`, pause, resume, stop, change parameters ([client documents](https://aconity-control.readthedocs.io/en/latest/aconityapi.html)); OPC UA not claimed | REST, WebSocket | Aconity's client (an old copy in [machine-control](https://github.com/rdolmedo/machine-control)) | **driver to write;** ask Aconity for the current client |
| EOS M 400-4 (the scale-up option) | EOSCONNECT Core, an OPC UA server under a paid license: status, pause and resume; a remote job start isn't published (snippets) | OPC UA (EOS's own model) | [opcua-asyncio](https://github.com/FreeOpcUa/opcua-asyncio) | **workaround:** EOS's paid option for status; ask EOS about starting jobs |
| FANUC ROBOCUT α-C400iC wire EDM (floor) | a 31i-WB control on Ethernet; FOCAS2; FANUC's MTConnect Server and FASOPC (OPC UA) are paid PC software; options for a robot interface, a workpiece stocker and a scheduler ([MTConnect Server](https://www.fanucamerica.com/products/software/cnc/mt-connect-server), [FIELD](https://www.fanuc.co.jp/en/product/new_product/2025/202507_fsbp.html)) | FOCAS2; OPC UA (umati) and MTConnect through paid software | [fanuc-driver](https://github.com/Ladder99/fanuc-driver), [cppagent](https://github.com/mtconnect/cppagent) | **driver to write:** FOCAS2 or MTConnect for status; start and door through the robot interface's I/O |
| Haas ST-10 lathe with bar feeder (machining station) | the NGC control serves MTConnect (port 8082) and a data-collection protocol over TCP (`?Q100`, `?Q500`, `?Q600`; `?E` writes macro variables); VersaBuilt's URCap runs Haas programs from the UR's pendant (snippets; [UR](https://www.universal-robots.com/news-and-media/news-center/direct-interface-for-cobots-and-cnc-machines-at-atx-west-in-california/)) | MTConnect | MTConnect is plain HTTP and XML | **driver to write:** MTConnect and data collection for status; start through robot-interface I/O, the URCap, or a program that waits on a macro variable |
| Meltio Robot Cell (DED, floor) | an ABB arm and positioner behind one panel, with LAN "for PC interconnectivity"; the deposition head talks to the robot over digital I/O, OPC DA or a socket ([datasheet](https://meltio3d.com/wp-content/uploads/2026/08/Technical-datasheet_-Meltio_Robot_Cell_USA_Europe_26_08.pdf)) | OPC DA or a socket, inside the cell | none | **ask vendor** |
| InssTek MX-Lab (the DED alternative) | MX-Lab OS and slicer; interface not published (snippet) | not published | none | **ask vendor** |
| Solukon SFM-AT200 depowdering station (floor) | not published; `procurement/production.md` asks for "Remote start, door actuation and status over PLC (digital I/O, fieldbus)" | not published | none | **ask vendor** |
| Ultrasonic bath for the sieves (Elma or Branson) | a digital timer; `procurement/production.md` asks whether there is "an external start/stop or a relay for a robot cell" | not published | none | **ask vendor;** else the arm presses Start |
| EXAIR air knife | compressed air through "a solenoid valve for PLC control" (`procurement/production.md`) | the lab's own I/O | n/a | **ours:** a valve on the lab's I/O |
| QATM QPOL 250 BOT polishing cell (the comparison to the PX500) | "Robot-ready by design"; its software interface is one of the open questions (`procurement/production.md`) | not published | none | **ask vendor** |
| Buehler VibroMet 2 (now the VibroMet 3) | "mains only; no remote interface" (`procurement/production.md`) | none | none | **workaround:** a switched outlet if it runs on power-up, else the arm presses Start |

**Utilities, safety and packaging**

| Equipment | What the maker documents | Standard | Open driver | Verdict |
|---|---|---|---|---|
| Pfeiffer HiScroll 12 vacuum pump | a "Remote" M12 connector: digital I/O and RS-485 with the Pfeiffer Vacuum Protocol; a PROFINET version (brochure, snippet) | RS-485 | [an unofficial package](https://pypi.org/project/pypfeiffervacuumhighscrollprotocol/) (tested on a HiScroll 6) | **driver to write** |
| Pirani-piezo gauges in the docks' vacuum blocks | transmitters with RS-485 and 0-10 V (Thyracont VSR53D; Pfeiffer RPT 200) (snippets) | RS-485 | [py-pfeiffer-vacuum-protocol](https://github.com/electronsandstuff/py-pfeiffer-vacuum-protocol) (PPT 100 only so far) | **driver to write,** in the dock controller (item 4) |
| Parker UHPN2-1100 nitrogen generator | LEDs and gauges only; no remote output (snippet) | none | none | **workaround:** the lab's own pressure or purity sensor on its outlet; ask Parker for an alarm contact |
| Thermo ThermoFlex 900 chiller | a serial protocol (RS-232 or RS-485, 9600 8N1: setpoint, on and off, readings) and a 15-pin connector with remote start and stop and alarm relays ([manual](https://documents.thermofisher.com/TFS-Assets/LPD/Product-Information/U00939-INST-MAN-THERMOFLEX-DELUXE.pdf)) | serial | [python-dvg-devices](https://github.com/Dennis-van-Gils/python-dvg-devices) | **ready** |
| AirGradient ONE monitors | HTTP `/measures/current` and `/config` (no authentication), and MQTT to the lab's broker ([firmware documents](https://github.com/airgradienthq/arduino/blob/master/docs/local-server.md)) | HTTP, MQTT | none needed | **ready** |
| PureAire oxygen monitor (99028) | two alarm relays, a fault relay and 4-20 mA; an RS-485 model whose protocol isn't published (snippet) | none published | none | **workaround:** the relays and the 4-20 mA into the lab's I/O |
| Labconco Protector XStream fume hood | the optional Guardian airflow monitor: alarm relays and a 0-10 V signal proportional to face velocity (snippets) | relays, 0-10 V | none | **workaround:** wire them into the lab's I/O |
| HEMCO UniFlow trace-metals hood (ICP-MS station) | an airflow monitor exists; its outputs aren't published (snippet) | not published | none | **ask vendor,** or fit a monitor with BACnet or Modbus |
| Primera AP380 label applicator | a foot switch applies the label (a 12 V input); no data port ([manual](https://argo.webstaurantstore.com/documents/pdf/ap380_manual.pdf)) | none | none | **workaround:** a relay on the foot-switch input |
| Primera LX500c label printer | USB, with Windows and macOS drivers only | none | none | **workaround:** a Windows print queue |
| Zebra ZD621t label printer | Ethernet, USB and serial; ZPL II over raw TCP on 9100 (specs, snippet) | ZPL over TCP | none needed | **ready** |
| Uline H-190 impulse sealer | no electrical interface | none | none | **workaround:** the arm presses its bar |
| The docks' sensors and valves (SMC, Festo) | IO-Link sensors and valve terminals; an IO-Link master (ifm AL1350) serves JSON over HTTP, and the AL1340 adds Modbus TCP (snippets) | IO-Link | none | **driver to write,** in the dock controller (item 4) |

**Robots, storage and the building's systems**

| Equipment | What the maker documents | Standard | Open driver | Verdict |
|---|---|---|---|---|
| Kardex Shuttle XP 500, two (floor) | Since 2025 the TIC control, with an "Intralogistics Application Programming Interface (ILA)" that has no public documents, and the JMIF Java middleware ([Kardex](https://kardex.com/en/company/news/kardex-introduces-the-upgraded-vertical-lift-module), [JMIF](https://kardex.com/en/kardex-jmif)); no published robot interface; the dealers said software integration is possible ([#53](https://github.com/vertical-cloud-lab/byu-vcl/issues/53)) | not published | none | **ask vendor:** ILA's documents, and a shutter and tray-state signal the robot can read (in the drafted questions, `procurement/infrastructure.md` §1) |
| Modula Lift (the alternative) | "OPC-UA Telemetry": cycles, picks, trays and errors; robot and AMR integration through its WMS Premium ([Modula](https://modula.us/solutions/modula-opc-ua-telemetry/), snippet; [MiR and Modula](https://mobile-industrial-robots.com/products/mir-go/modula-vlm-amr-integration)) | OPC UA, telemetry only | none | status **ready** over OPC UA; **ask vendor** for commands |
| UR12e arms, on the MiR250s | RTDE, the primary and real-time interfaces, XML-RPC, Modbus TCP, EtherNet/IP, PROFINET, ROS 2 ([UR](https://universal-robots.com/developer/communication-protocol)). On PolyScope X, release 10.11 replaced the Dashboard server with a REST Robot API (release notes, snippet), and ur_rtde isn't officially tested there | Modbus TCP; UR's RTDE | [UR's ROS 2 driver](https://github.com/UniversalRobots/Universal_Robots_ROS2_Driver), [ur_rtde](https://gitlab.com/sdurobotics/ur_rtde) | **ready;** check which PolyScope the arms ship with |
| MiR250s | a REST API (documents behind a login), Modbus TCP mission triggers, an I/O module, MiR Fleet; to a top module only REST and Modbus (§4; PR [#374](https://github.com/vertical-cloud-lab/byu-vcl/pull/374)) | REST, Modbus TCP | [mir_robot](https://github.com/DFKI-NI/mir_robot) (ROS) | **ready** |
| Robotiq 2F-85 grippers | Modbus RTU over RS-485 through the UR's wrist; a URCap (§5) | Modbus RTU | [pyRobotiqGripper](https://github.com/castetsb/pyRobotiqGripper) | **ready** |
| RealSense D405 cameras, on the wrists | USB 3; librealsense, pyrealsense2 and a ROS 2 wrapper | n/a | [librealsense](https://github.com/realsenseai/librealsense) | **ready** |
| Stack lights (Patlite LA6, PoE) | "directly over HTTP or Modbus/TCP" (PR [#377](https://github.com/vertical-cloud-lab/byu-vcl/pull/377#issuecomment-7074809137)) | Modbus TCP | none needed | **ready** |
| Tray UPSs (Vertiv GXT5 and PSI5, RDU120 card) | the card: web, SNMP v3, Modbus, BACnet and a "Standard RESTful API" ([datasheet](https://www.vertiv.com/4913ae/globalassets/shared/vertiv-liebert-intellislot-rdu120-communications-card-data-sheet-av-49574.pdf)) | SNMP, Modbus | NUT (it lists the PSI5 over USB, [NUT](https://networkupstools.org/ddl/Liebert/PSI5.html); the GXT5 through the card's SNMP) | **ready** |
| Docks and Shuttle controllers (item 4) | our PLC and controller | Modbus TCP; OPC UA from the Shuttle controller | n/a | **ours** |

**The lab's own devices** (the next section says what each should expose)

| Device (tray) | Today | Standard | Driver | Verdict |
|---|---|---|---|---|
| CubXL (A) | CubOS's HTTP API on `127.0.0.1:8742`; its SiLA 2 server exists upstream, not yet on the Pi | SiLA 2 | CubOS's | **ready, once installed** |
| Multi-doser (B) | its Pico over USB serial behind a Pi, driven over SSH ([powder-doser#132](https://github.com/vertical-cloud-lab/powder-doser/issues/132#issuecomment-5063728957)) | none yet | ours | **ours:** a SiLA 2 server modeled on CubOS's |
| rePowder atomizer (floor) | the HMI, by hand. The Weintek HMI has a view-only VNC "monitor mode" and exports its logs over EasyWeb 2.0 or FTP, with a password AMAZEMET holds; it has no OPC UA, and MQTT needs AMAZEMET to edit its project. The STG1 generator speaks Modbus RTU (address 170) to AMAZEMET's controls, so the lab can't also poll it ([DAL#151, 10-07](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/151#issuecomment-6353384551)). The API cabinet is for new builds | none published | none | **workaround:** read-only first (VNC, the logs, an isolated tap on the generator's 0-10 V power output, as DAL#151's capture plan has it); ask AMAZEMET |

**What the tables say:**

- **Of the 55 entries in the three tables of bought equipment** (characterization, fabrication, utilities), **8 are
  ready, 11 need a driver written, 21 need a workaround and 13 wait on the maker's answer;** two (the tray glovebox and
  the air knife's valve) are the lab's own. Characterization alone: 4, 2, 10 and 5. The last five fabrication rows are
  from `procurement/production.md`, not re-checked against the makers. Of the robots and building systems, only the
  Kardex's interface is unknown.
- **The Bambu printers are the one case where the maker blocks automation outright.** Bound to Bambu's cloud they
  refuse an unsigned start; the open route, LAN-only with Developer Mode, gives up the cloud and Bambu's support. The
  lab has to choose. The Form 4s' API runs only on Windows or macOS, so they need a host that isn't a Pi.
- **The machine tools speak MTConnect or OPC UA, through software sold separately** (FANUC's MTConnect Server and FASOPC,
  EOS's EOSCONNECT Core; Haas builds MTConnect in), with the start and the door through a robot interface's I/O. None
  claims LADS or the additive-manufacturing companion specification (OPC 40540).
- **No SiLA 2 or LADS for any of the bought equipment.** UniteLabs' [catalog](https://unitelabs.io/hub/) of SiLA 2 connectors
  lists none of them (searched 2026-12-09), and no maker here announces LADS. The only SiLA 2 servers in reach are CubOS's and a
  community one for the OT-2. [PyLabRobot](https://github.com/PyLabRobot/pylabrobot) (main at `bc808f7`) covers the OT-2
  and no other instrument here. So every driver is the lab's to write or buy, and the station contract is what makes
  them interchangeable.
- **Published APIs are few.** Rigaku is the only characterization maker with a Python API; among the fabrication
  tools, Formlabs has an SDK and Aconity a client. Instron's .NET API comes with Bluehill. Nabertherm's furnace speaks
  Modbus TCP with a module.
- **Paid automation layers to quote with the equipment,** none priced: Rigaku's RAI, ZwickRoell's autoEdition3,
  Bruker's AXSCOM with the S2 PUMA's Automation version, Mitutoyo's Form EIO (if it fits the HM-220) and Agilent's ICP
  Go (whether it runs on OpenLab ICP-MS isn't stated, and it is sold in North America and Western Europe only,
  snippet); and for the machines, EOS's EOSCONNECT Core, FANUC's FOCAS2, MTConnect Server or FASOPC, and VersaBuilt's
  URCap for the Haas. They belong in the same requests for quotation as the equipment.
- **Where a person's button is the interface** (the LECO pair, the Specac press, the Retsch shaker, the Form Wash and
  Cure, the stencil printer, the impulse sealer), the arm presses it
  and a camera or a contact input confirms the start. That is a workaround to test on one instrument before it is
  assumed for all of them.
- **`procurement/characterization.md` was out of date in five places** (Rigaku, Instron, Nabertherm, Hitachi and
  ZwickRoell); this pull request updates them.

### The integration layer we recommend

**One station contract, whatever each instrument speaks underneath.** Every station (an instrument with its driver,
one of the lab's own devices, a dock, a Shuttle) offers the scheduler the same few calls:

| Call | What it does |
|---|---|
| `Status` | a state (offline, idle, busy, error, maintenance) with an error code and message, observable |
| `ReadyToLoad`, `ReadyToUnload` | whether an arm may reach in: doors open, motion stopped, interlocks made |
| `Start(protocol, parameters) → run` | starts a run; the same `run` id twice does nothing the second time |
| `Progress(run)`, `Abort(run)` | an observable run, and a safe stop |
| `Results(run)` | files (by URI) and their metadata, with timestamps |
| `Door(open/close)`, `Lid(...)` | where the station has one, or where the lab adds one |
| `Identity` | maker, model, serial, firmware, calibration dates |

Two rules come from the vertical lab itself:

- **A run survives the tray's transit.** A tray loses its network for about 12 s each way (item 4). Calls are
  idempotent and runs resumable, so a dropped connection is a retry, not a failure. The tray agent buffers what the
  instruments write while the tray is unplugged.
- **Simulated and real stations answer the same calls.** The digital twin (PR
  [#427](https://github.com/vertical-cloud-lab/byu-vcl/pull/427)) already models each station (`twin/facility.py`,
  `twin/instruments/`). If the twin's stations and the real drivers share the contract, the scheduler that the twin
  runs is the one the lab runs, and real stations can replace simulated ones one at a time.

**The transport: SiLA 2 for the instruments, OPC UA for the machinery, one gateway between them.**

- **SiLA 2** for lab instruments and the lab's own devices. It was made for this: commands, observable commands for
  long runs, properties, errors and discovery over gRPC, with a maintained Python implementation
  ([`sila2`](https://pypi.org/project/sila2/), sila_python) that generates server and client code from a feature
  definition. It is free, and CubOS's own server (above) is a worked example for a device like the lab's.
- **OPC UA** for the Shuttles, PLCs and machine tools, which speak it (or MTConnect, read-only) already. LADS, the OPC
  UA companion specification for laboratory and analytical devices (OPC 30500-1), has been usable since December 2023
  ([SPECTARIS](https://analytik.news/en/press/2023/255.html)), but few instruments ship it yet. Where one does, the
  gateway maps it onto the same contract.
- **MQTT stays for telemetry,** as the lab already uses it (HiveMQ): states, sensor readings and camera events to
  dashboards and logs. Commands don't go over MQTT, because it has no request-and-reply or errors of its own.
- **The orchestrator:** before writing one, try [MADSci](https://github.com/AD-SDL/MADSci) (Argonne's modular
  framework for autonomous labs: workcell, experiment, resource, data and event managers; JOSS 2026), with a thin
  bridge from its device nodes to SiLA 2. Its resource manager is the kind of thing the vertical lab's 1,506 jars and
  eighteen trays need. It is still a pre-release, so the trial is part of the work.

**Networking.** The tailnet grants devices only `tcp:22`, and new services on a Pi should listen on `127.0.0.1`
(CLAUDE.md, "Tailscale"). So a SiLA 2 server on a lab Pi is reached over an SSH tunnel, or its port is added to that
tag's grant in `vertical-cloud-lab/tailscale-policy` by pull request.

### What the lab's own devices should expose

| Device | Today | What it should expose |
|---|---|---|
| **CubXL** (CubOS on its Pi) | CubOS listens on `127.0.0.1:8742`. A run is `cubos/tools/cubxl_run.py` over SSH: checks, gates (`validate_setup`, `run_protocol --mock`, `passive_shadow`), the run, post-run, and `summary.json`, with exit codes 0-3. CubOS's own SiLA 2 server exists upstream but isn't on the Pi | **Install CubOS's SiLA 2 server; don't write one.** It already has the contract's shape: status, an observable run keyed by a run id that resumes rather than repeats, cancel, results. What the lab adds: update the Pi's CubOS; make `cubxl_run.py`'s gates the admission check for a hardware preset (exit code 2, a check refused and nothing moved, as its own error); a `ReadyToLoad` from the gantry's park and the capper, offered upstream through the fork (CLAUDE.md, "Contributing to CubOS"); and the operator-led physical validation `docs/sila.md` asks for. It listens on `127.0.0.1:50051`, so the scheduler reaches it over SSH |
| **Powder doser** (Pico firmware, a Pi runner, an A&D balance on RS-232) | Claude doses from pull-request comments over SSH ([powder-doser#166](https://github.com/vertical-cloud-lab/powder-doser/pull/166)) | `Dose(powder, target_mg, tolerance_mg, vessel)` as an observable command with its phases (bulk, trickle, tap) and the mass trace as progress; `Tare`; `Balance` (stable, drift, last check weight); for the multi-doser, `SelectModule` and each module's powder level, which the orchestrator's resource manager tracks |
| **Atomizer** (AMAZEMET rePowder; Weintek cMT2166X HMI) | A person presses the HMI's keys (DAL's SOP, steps 1-35). AMAZEMET's newer units have an "Advanced Control Cabinet" with a PLC and an API ([DAL#151](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/151)) | Read-only first: chamber pressure, temperatures, the generator's power, the lid's and door's locks. DAL#151's capture plan gets them without touching AMAZEMET's controls: the HMI's view-only VNC and its log export (a History-level password from AMAZEMET), and an isolated tap on the generator's 0-10 V power output; a camera on the HMI is the fallback. They feed `Status` and `ReadyToUnload` (atmosphere reached). `Start` only through AMAZEMET's API, with a person's acknowledgment, and the main isolator stays manual ([`atomizer_automation.md`](atomizer_automation.md)) |

The three, with the OT-2 (whose HTTP API is documented), are the place to prove the contract: a scheduler running a
small corrosion-and-dosing loop across them in CB 154, before any vertical-lab instrument is bought. CubOS's server is
also the template for the doser's: the same three features, with `Dose` in place of `ExecuteProtocol`.

### Summary

| | |
|---|---|
| Missing | a scheduler; a driver or workaround for every bought instrument (no maker here ships SiLA 2 or LADS; Rigaku, Formlabs and Aconity publish APIs a Python driver can use); answers from about twenty makers; SiLA 2 servers for the doser and the atomizer; CubOS's server on the CubXL's Pi |
| Cost | about **$500** now (an x86 mini PC for the EZstat's NI-DAQmx route; the software is free). The paid automation layers (RAI, autoEdition3, AXSCOM, Form EIO, ICP Go) go into the instruments' quotes, unpriced |
| Time | 200-300 hours to prove the contract on the CubXL, the doser and the OT-2 under one scheduler (6-8 weeks for one student); then about 40-80 hours per instrument driver or GUI workaround as each arrives, 600-1,000 hours in all |
| What it proves | that one scheduler runs the lab's own devices through one contract, survives a dropped link and can swap a simulated station for a real one; and, from the makers' answers, which instruments will need a KVM or an arm pressing a button before they are bought |

## 4. Custom electronics

### What is already decided

- **What each dock switches** ([`services.md`](services.md), "The dock's valves"; [`coupling.md`](coupling.md)): a
  24 V worm gearmotor, two M8 end sensors, the mains contactor and "the relay on the LMFB loop that allows it to
  close", a solenoid valve and a pressure sensor on each of air, N₂ and chilled water in and out, an RJ45 coupler, and
  on the bays and the slots of trays B, K and M a vacuum block (an isolation valve, an N₂ vent valve, a Pirani-piezo
  gauge). The sequence is written down: valves shut and vent and read 0 bar, the contactor opens, then the head pulls
  back; mating is the reverse, with the contactor closing only once the LMFB pair has made.
- **What each tray carries** ([`ups.md`](ups.md), [`tray_plan.md`](tray_plan.md)): a distribution box at the back
  right with a backed branch (through the UPS) and an unbacked one (straight from the dock), a network switch of the
  Ubiquiti USW-Lite-8-PoE class, two or three Pi 5 stream cameras, an AirGradient ONE on the UPS, and on trays B, K
  and M a normally closed vacuum valve with its own gauge. `ups.md` adds that "the unbacked branch should come back
  through a contactor once the dock has seated, with the heavy loads staggered".
- **The exhausted trays' duct dock** (#480,
  [`../safety/exhausted-enclosures-combitac-exhaust.md`](../safety/exhausted-enclosures-combitac-exhaust.md)) runs in
  the same docking cycle: "the tray's exhaust class comes over the coupling's Ethernet, its interlock is local to the
  tray, its cylinders use the dock's own air".
- **Cabling** (`services.md`, "Cabling"; [`out/cabling.json`](../out/cabling.json)): an overhead ladder tray, two
  service risers per Shuttle in the side cavity, a PoE+ switch on the Shuttle's side, and an igus E2 micro chain under
  each dock. The tether was dropped (item 1).
- **The UPS is bought** and monitored through Vertiv's IntelliSlot RDU120 card, "SNMP, or NUT for the lab's own
  monitoring" (`ups.md`). It "runs at least 10 minutes at the branch's typical draw", which is for a tray stranded off
  its dock, "so the network card can tell the PCs to shut down cleanly" ([PR #318, 11-18](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6992025321));
  Sterling pointed out that the models with the card built in end in N ([12-01](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7319480667)).
  Not every tray fits one 120 V branch: "Tray D overloads one leg" ([11-20](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7047025219)).
- **The dock brings power and one network line; PoE is made on the tray.** "Every powered tray already has a PoE switch
  on its UPS-backed branch", and "The dock still brings only 120 V and one Ethernet line" (PR [#370](https://github.com/vertical-cloud-lab/byu-vcl/pull/370)).
- **The computer on a tray is an industrial Pi 5.** Asked about industrial Linux PCs, #363 answered "For any computer
  that rides inside a Shuttle, I'd buy an industrial-grade Pi 5": an EDATEC ED-IPC3020 class on PoE, about $264, and
  on a tray whose computer runs an instrument, a CM5 controller (a Kunbus RevPi Connect 5, from €536, or a Seeed
  R20xx) ([12-05](https://github.com/vertical-cloud-lab/byu-vcl/issues/363#issuecomment-7447740558)).
- **Lockout and the emergency power-off already name the dock's controls.** PR [#474](https://github.com/vertical-cloud-lab/byu-vcl/pull/474) gives each tray's UPS
  a lockable cut-off and lists the remote routes a lockout must block, among them the "dock controller" and the "UPS
  card". PR [#481](https://github.com/vertical-cloud-lab/byu-vcl/pull/481) labels every powered tray "two sources" and wires the emergency power-off to "the UPSs'
  remote-off inputs".
- **PCB assembly is on a tray.** Sterling asked for "an automatic pick-and-place machine (i.e., for PCBs ...)"
  ([PR #318, 11-03](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6613889845)), and tray H carries a DDM Novastar SPR-45VA stencil printer,
  an Opulo LumenPnP v4.2 and a Puhui T-962A reflow oven ([`fab_pcb.py`](../fab_pcb.py), [`tray_plan.md`](tray_plan.md)).
  The lab's own boards so far are the doser's, in KiCad (powder-doser PR [#61](https://github.com/vertical-cloud-lab/powder-doser/pull/61));
  DAL#151's isolated tap on the atomizer's signals was designed, not built.

### What is missing

- **Nothing controls the dock yet.** The sequence exists as prose and in a clip (`services.py hookups`), but there is
  no controller, no wiring diagram, no I/O list and no program. The LMFB interlock is described as a relay, not drawn
  as a circuit.
- **Nothing on a tray runs the tray.** Each tray has cameras, a switch and a UPS, but no device that owns the tray's
  own valves, damper, switched outlets and staggered restart, or that keeps instruments' data while the tray is
  unplugged in transit.
- **The docks are in no budget.** PR #410's hand-off counts the CombiTac parts, "14 × $4k (estimate)". The dock's
  mechanics, its valve bank and its controls are priced nowhere: item 1's prototype puts them at about $3,500-4,000 a
  dock, so about **$50,000-56,000 for the 14**, on top of the couplings.
- **The two spare poles** of each CT-E3-2+PE are blind-plugged. Stäubli question 8 asks whether they can carry a
  bond loop; nothing uses them for a tray's identity, so a dock can't tell which tray it has mated before it opens the
  vacuum or closes the contactor.

### Bought or custom, part by part

| Part | Decision | What | Why | Cost (nearest $500) |
|---|---|---|---|---|
| **Dock controller** (14) | **Bought** | A small PLC in each valve bank's DIN rail (an AutomationDirect CLICK PLUS class CPU, about $255-277, with I/O and analog modules), a motor driver, and a safety relay. The LMFB pair, the E-stop chain and the guard are wired in series with the contactor's coil and the motor's enable, so no program can close the contactor without the LMFB pair. The PLC runs the sequence on its own and talks Modbus TCP to the Shuttle's controller | A dock is a machine with a 300 N head, mains and pressurized lines. Listed parts, ladder logic an electrician can read, and a hardwired interlock pass inspection; a board of our own would not. At 14 units a custom board would save about $500-800 a dock in parts against 150-250 hours of design and bring-up | **$1,500 a dock**, $21,000 for 14 (valves, sensors and contactor are the valve bank's, item 1) |
| **Shuttle controller** (2) | **Bought** | A Linux industrial controller (the CM5 class #363 names: a Kunbus RevPi Connect 5, from €536, or a Connect 4, $610-690) per Shuttle that sequences its seven docks, reads Kardex's interface, and serves the Shuttle to the scheduler (item 3) | One place per Shuttle that knows which tray is where and which dock is mated | **$1,500**, both |
| **Tray agent** (12) | **Bought** | #363's tray computer, given I/O: where a tray has valves, contactors or an instrument to run, the CM5 controller #363 proposes (a RevPi Connect 5 with a DIO module, 14 in and 14 out, about $220-250); elsewhere #363's industrial Pi 5; a switched outlet strip with a REST API for the 120 V loads (a Digital Loggers Web Power Switch Pro, 8 switched outlets, about $200); contactors for the 208 V loads of trays C, F, G, H and I. It owns the tray's vacuum valve and gauge, the exhaust damper and interlock, the doors and lids the lab adds (item 3), the staggered restart of the unbacked branch, NUT for the UPS, and a buffer for data while the tray is unplugged | The tray loses its network at every transit: about 6 s of travel plus each dock's own cycle, about 3 s at each end by `services.md`'s estimate. Something on the tray has to keep working through that, and it should not be a vendor's Windows PC | **$1,500 a tray**, $18,000 for 12 |
| **Tray identity and bond check** | **Custom, small** | A 1-Wire ID chip (a DS28E07 class EEPROM) on the tray's side of one spare pole, read by the dock before it closes the contactor; the other spare pole as Stäubli question 8's bond loop | Lets the dock refuse a tray in the wrong slot, open vacuum only to B, K and M, and count mates per tray for `upkeep.py`. A few dollars a tray; about a week of design; boards from a PCB assembly service, or from tray H's line once it runs. Mixing low-voltage signals into a mains module needs Stäubli's agreement: otherwise a small signal module (CombiTac's signal contacts run from Ø0.6 to Ø1.5 mm, catalog pp. 32-38) | under $500 for all |
| **Power and signal through the coupling** | **Bought** | Stäubli's modules (item 1), their crimp contacts and tool, Cat 6A | Nothing to design but the harness | in the couplings' $4,000 each |
| **Per-tray UPS** (12) | **Bought** | Vertiv, as `ups.md` picked them, with the RDU120 card. The tray agent runs NUT, tells the scheduler when a tray is on battery, and starts the shutdowns `ups.md` describes for a stranded tray | Already chosen. The only new work is software, tested in item 1's UPS stage | in `ups.md`'s $29,500-31,000 |
| **Cable management** | **Bought, drawn by us** | igus readychain (the E2 micro chain delivered with chainflex cables, per dock); cable ladder in the risers (as designed); raceway, strain reliefs and glands on each tray | The custom part is paperwork: a wire-level cable schedule (every conductor, gauge, color and terminal) grown from `out/cabling.json`, harness drawings and labels | **$500 a dock** for the chains, $7,000 for 14 |

So the electronics for the 14 docks and 12 trays come to about **$47,500** in bought parts (docks $21,000, Shuttles
$1,500, trays $18,000, chains $7,000), plus the valve banks' parts (item 1: about $1,500 a dock, $21,000). None of it
is a printed circuit board of the lab's own except the tray's ID chip.

### The design path

1. **On item 1's rig first.** The rig's controller is one dock's controller: the same PLC, safety relay, motor driver
   and valve bank. Its I/O list, wiring diagram and program are written for the rig and copied 14 times.
2. **Schematics** in KiCad (the lab's tool since the doser's board) or QElectroTech, one sheet per dock, per tray and
   per Shuttle panel; the safety chain drawn and reviewed on its own.
3. **Review.** The docks, trays and Shuttle panels are industrial machinery under NFPA 79, and a panel built in the lab
   may need a UL 508A shop's label for the building's inspector. Ask BYU's electrical shop first; a 508A shop can
   build the 14 dock panels from the lab's drawings.
4. **Software:** the PLC's sequence (ladder or structured text), the tray agent's service (item 3's station
   interface, NUT, the outlet strip's REST calls), and the Shuttle controller's.

**Effort:** about 300-400 hours: 40-80 for the I/O lists and schematics, 80-120 for the PLC program and its tests on
the rig, 80-120 for the tray agent and Shuttle controller software, 40-80 for the cable schedule and harness drawings.
One electrical engineering student for a semester, with someone who signs off mains wiring.

### Summary

| | |
|---|---|
| Missing | the controllers, the interlock circuit, the I/O lists, a wire-level cable schedule, and any budget for the docks' own parts |
| Cost | about **$47,500** for 14 docks and 12 trays (with $21,000 of valve-bank parts on top); for the prototype, inside item 1's $9,500 |
| Time | 300-400 hours; the first dock in the 8-10 weeks of item 1 |
| What it proves | that the docking sequence runs on its own, safely, with an interlock no program can bypass, and that a tray keeps working while it is unplugged |

## 5. Molded and soft parts

### What is already decided

- **PDMS is the only casting so far:** Sylgard 184 into 3D-printed vial caps
  ([byu-vcl#174](https://github.com/vertical-cloud-lab/byu-vcl/pull/174#issuecomment-5273961075)). The H2D co-prints
  PLA with TPU ([tensegrity-optimization#39](https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/39)).
- **The fingers are ours, the pads are open.** The 2F-85's pads are 38 mm long ([`alloy_charge.md`](alloy_charge.md));
  the sieve tab "has to be stiff and the pads must not slip" ([`alloy_print.md`](alloy_print.md)); the design friction
  figure is 141 N against a 200 N load ([`alloy_atomize.md`](alloy_atomize.md)). Robotiq is to be asked about "custom
  pads, ESD?" (`procurement/infrastructure.md` §5).
- **The arm's covers are bought.** For the ICP-MS work, "a PTFE-laminate robot suit for the UR12e (Roboworld Robosuit
  class)", quote only ([`icpms.md`](icpms.md)). For the atomizer's powder, a sleeve cut from a bought anti-static jacket
  (Robo-Gear, Botprotek, Roboworld) with the lab's own cuff and hand end ([`atom_sleeve.md`](atom_sleeve.md), #353).
  No boot for the 2F-85 is sold, "only Robotiq's pinch-point finger protectors".
- **The coupling's seals are Stäubli's:** NBR O-rings in the UCT08 pair, flat-face couplings that close on both sides
  ([`coupling.md`](coupling.md)). The vacuum line uses KF16 and DN25 parts.
- **The threads behind these.** The PDMS recipe: Sylgard 184 at 10:1 by weight, 2.6 mL a cap
  ([PR #174](https://github.com/vertical-cloud-lab/byu-vcl/pull/174#issuecomment-5259880972)), after "You pour PDMS directly inside the cap and wait for it to
  solidify" ([#147](https://github.com/vertical-cloud-lab/byu-vcl/issues/147#issuecomment-4995152281)). The arm's sleeve was Sterling's idea, "a whole sleeve that the arm fits into", like "a
  shoulder length glove?" ([PR #353, 11-19](https://github.com/vertical-cloud-lab/byu-vcl/pull/353#issuecomment-7018521266)), answered with a static-dissipative fabric
  ([reply](https://github.com/vertical-cloud-lab/byu-vcl/pull/353#issuecomment-7018532610)); for the ICP-MS, a PTFE-laminate cover
  ([PR #318, 11-20](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7047027133)); for the anti-static brush, "one disposable head per run"
  ([reply](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7047027146)). The lab's own seals so far: an O-ring on the vacuum die's punch
  ([11-04](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6623038129)) and a "Face seal on a flat tray port" at the exhaust dock (PR
  [#480](https://github.com/vertical-cloud-lab/byu-vcl/pull/480)). robot-arms PR #77 models "a 3.5 mm TPU pad on each gripping face" of the PiPER's finger sleeves
  ([comment](https://github.com/vertical-cloud-lab/robot-arms/pull/77#issuecomment-6872965077)).
- **Nothing in any thread** on casting urethane or silicone beyond the PDMS caps, on vacuum forming, on molded pads for
  the 2F-85, or on a dust cover for the coupling's face.

### Where molding pays off, and where buying is simpler

| Part | Decision | Why |
|---|---|---|
| **Gripper pads for the lab's fingers** (jars, cups and plugs, tensile bars, sieve tabs, stubs) | **Print first, then cast urethane** on the two or three finger designs that carry real load | Printed TPU (85-95A) pads are a day's iteration on the H2D, so they settle each finger's shape. For the fingers that grip glass jars and tensile bars, a cast urethane (Shore 40-60A) overmolded onto the finger, in a mold printed on a Formlabs printer, grips better and wears longer than printed TPU, and can be textured. Silicone grips well but leaves siloxane on what it touches, which shows up in SEM, XRF and ICP-MS, so it stays off sample-contacting pads |
| **Pads on the powder trays** | **Bought or printed in a static-dissipative material** (conductive TPU filament, or a carbon-filled urethane) | Fine aluminum's minimum ignition energy is 3-5 mJ (GESTIS-DUST-EX, as [`atom_sleeve.md`](atom_sleeve.md) quotes it): a pad that can't hold a charge matters more there than its friction |
| **O-rings, KF seals, glovebox gloves and port seals** | **Buy** | Catalog parts in every size the design uses, and the spares Stäubli and the glovebox maker sell. Molding a standard seal never pays |
| **Gaskets for the lab's own enclosures** (the tray glovebox's lid, the camera boxes, the doser's draft shield, printed covers over powder) | **Buy extruded cord or foam; cast only an odd shape** | Cord and foam tape cover straight runs. A printed enclosure with a curved or stepped joint takes a silicone or urethane gasket cast in place in a printed mold, as the PDMS caps already are |
| **A dust cover for the tray half's face** on the powder trays (B, and D's prep station) | **Design, then print or vacuum-form** | The sockets are touch-safe and the fluid couplings close flat, but nothing keeps aluminum fines out of a socket between dockings. A sprung flap or a brush strip in front of the plate, which the dock's pins push aside, is a printed part; a cover the arm takes off is vacuum-formed if there are many |
| **Nests and trays for the stores** (1,506 jars; cups, plugs, vials, tubes, stubs, coupons and bars) | **Rout from sheet; vacuum-form only for many identical nests** | Pockets routed in HDPE or acetal sheet (the Carvera, or a shop) are tough, cleanable and chemically resistant. Vacuum-forming pays off only for dozens of identical, disposable inserts |
| **Covers for the arms** | **Buy** (sewn by the maker, cut and cuffed by us) | Already the plan (`icpms.md`, `atom_sleeve.md`). Fabric, not molding |
| **Anything injection-molded** | **No** | MAS.863's 2002 advice stands: avoid it unless you need many parts. Nothing here comes in thousands |

### What it takes

- **Casting urethane pads:** a urethane rubber in two hardnesses (Smooth-On VytaFlex 40 and 60 class), mold release,
  and a vacuum chamber to degas (if the lab doesn't have one). Molds printed in a rigid resin on a Formlabs printer, as the BYU
  Prototyping Lab printed the 384-well plate ([byu-vcl#98](https://github.com/vertical-cloud-lab/byu-vcl/pull/98)). About **$500** in materials and a chamber; two to three weeks of iteration for the first two finger
  designs, a day per batch after that.
- **Static-dissipative pads:** conductive TPU filament for the H2D, about **$100**.
- **A vacuum former** (a desktop unit), only if the dust covers or the store nests multiply: about **$1,000**. Not
  needed now.
- **The test:** each pad design on a Robotiq 2F-85 (borrowed, or the lab's own once bought), pulling the real objects
  out of the grip on a force gauge, dry and with aluminum fines on them, before and after 10,000 grasps. That gives
  the friction figure the design assumes (141 N) a measured value.

### Summary

| | |
|---|---|
| Missing | pads designed for each finger, a pad material for the powder trays, a dust cover for the coupling's face, and any test of grip |
| Cost | about **$500** to cast urethane pads (+$100 for static-dissipative filament; +$1,000 for a vacuum former, not yet) |
| Time | two to three weeks for the first finger designs |
| What it proves | that the fingers hold the jars, bars and cups with the friction the design assumes, clean and dusty, for a year of grasps |

## Sources

Items 2 and 3 link their sources in their tables, read on 2026-12-09 unless marked *snippet*. The rest:

- Stäubli, *CombiTac uniq* main catalog CT-Main-11014009-en, 08.2026, as [`coupling.md`](coupling.md) read it
  (pages cited there).
- Mark-10, [2026 price list](https://mark-10.com/downloads/catalogs-brochures-pricelists/Price_List_2026.pdf) (M5-200,
  $1,410; snippet); ScalesGalore, [ESM303](https://www.scalesgalore.com/Mark10-ESM303-Motorized-Test-Stand.cfm) ($3,595;
  snippet, undated).
- Stäubli, [CombiTac uniq signal modules](https://www.staubli.com/en/electrical-connectors/modular-connector-combitac/combitac-uniq/products/signal-modules/)
  (Ø0.6-1.5 mm signal contacts; snippet, 2026-12-09).
- AutomationDirect, [CLICK PLUS features](https://automationdirect.com/clickplcs/clickplus/features) (C2-03CPU-2,
  $255-277, Modbus TCP on every CPU; snippet, undated); Kunbus RevPi Connect 4 at
  [TME](https://www.tme.eu/gb/katalog/p,kunbus_1494/) ($610-690) and RevPi DIO PR100197 at
  [DigiKey](https://www.digikey.com.br/en/products/detail/kunbus-gmbh/PR100197/10388704) ($251) (snippets,
  2026-12-09); Digital Loggers, [Web Power Switch Pro](https://digital-loggers.com/pro.html) (8 switched outlets, REST
  API) and [REST API](https://digital-loggers.com/rest.html), about $200 at resellers (snippets, 2026-12-09).
