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
no oscilloscope. This note applies them to the vertical lab's automation.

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

(Being written: the ranked list goes here once all five items are in.)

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

(Links from the issues and pull requests are being added: see the checklist on #555.)

### What is missing

No part of the coupling has been bought, built or measured. Six numbers the design rests on are open:

1. **The capture envelope.** Align 4 is rated for 4 mm and ±2°, and the model's tray stopped 2.9 mm off (2.5 mm across,
   1.5 mm low). How far off the real Shuttle stops is a question to Kardex (the extractor's repeatability), and how far
   off our floating dock still mates is a question for a bench.
2. **The plugging force,** and so the gearmotor. 302 N is a ceiling built from catalogue figures. The real curve,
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

One student at about 10 hours a week builds it; someone who can sign off the wiring checks it before the first stroke.
About 150-200 hours of work, 8-10 weeks on the calendar, most of it waiting for Stäubli.

### The test plan

| # | Test | How | Pass |
|---|---|---|---|
| T1 | Fit | the modules into the cut plates; the floating plate's travel; the springs' centering force | the modules seat; ±4 mm of float with no binding |
| T2 | Plugging force | dry, no offset, 10 strokes at Stäubli's test speed (600 mm/min, catalogue p. 135) and at the dock's own speed | peak force under 302 N; the gearmotor at most two thirds of its rating; the head stays mated with the motor unpowered |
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

(Being written.)

## 3. Instrument integration standards

(Being written.)

## 4. Custom electronics

(Being written.)

## 5. Molded and soft parts

(Being written.)

## Sources

- Stäubli, *CombiTac uniq* main catalogue CT-Main-11014009-en, 08.2026, as [`coupling.md`](coupling.md) read it
  (pages cited there).
- Mark-10, [2026 price list](https://mark-10.com/downloads/catalogs-brochures-pricelists/Price_List_2026.pdf) (M5-200,
  $1,410; snippet); ScalesGalore, [ESM303](https://www.scalesgalore.com/Mark10-ESM303-Motorized-Test-Stand.cfm) ($3,595;
  snippet, undated).
