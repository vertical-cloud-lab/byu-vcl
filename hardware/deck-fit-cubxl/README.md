# Deck fit on the CubXL: stopping the wobble of the tip rack and 9-vial holder

**Status, 2026-12-16: designed, modeled, FEA-checked and sliced; nothing printed.** Ben or Sterling
will start the print. Issue [#354](https://github.com/vertical-cloud-lab/byu-vcl/issues/354).

The original Cubware tip rack and 9-vial holder still wobble on the CubXL deck with the clip-in
deck keys printed on 2026-11-23 (the "3-dot" keys with the T and V nubs), as Ben's short
[`5DS1MFxwwFU`](https://youtube.com/shorts/5DS1MFxwwFU) shows. A viewer suggested a thin layer of
rubber or foam under the parts, so there's no air gap left to wiggle in. Ben suggested wider bases
held at three points, with keys in both x and y. This folder works out where the play is and which
way each part rocks, compares those fixes, and has the best two as printable parts.

**In short:**

- **The gap is in the latch, not under the part.** The deck's slots are 10.5 mm wide, not the
  10.0 mm of Cubware's CAD, so the keys' barb ramps meet the slot's bottom edge 9.49 mm down, below
  the 9.0 mm deck. Each key can lift 0.49 mm before its latch does anything, and its pill has
  0.05 mm of play a side.
- **Both parts roll about one line.** Each has its two keys in one slot column, so a 0.1-0.25 N
  touch rolls either empty part about 1 degree, until the pill jams in its slot: ±1.3 mm at the tip
  rack's top, ±1.5 mm at a vial cap in the holder.
- **A compliant layer under the part fights the clip-in keys.** Foam pushes the part up, and the
  barbs only catch once it's crushed to 0.49 mm thick; a thin rubber or TPU layer is nearly rigid
  in compression, so it acts as a shim, and the parts still move under a 0.25-0.5 N push.
- **What works is a latch that pulls down.** **A, the v3 key**, is a drop-in replacement whose
  barbs bear on the deck's bottom edge when seated (about 3 N a key), with a side spring for the
  pill's play. In the model both parts stay within 0.2 mm up to a 1.5 N push at the top and give at
  2 N. **B, a stance ear** glued to the part's side with a v3 key in the next slot column, gives
  Ben's three-point stance: it holds to 3 N and gives at 4 N.
- **Ready to print:** two A1 mini plates in PLA, sliced and checked from the G-code. Nothing has
  been staged or sent.

![Today's key and the v3 key, cut across the slot](img/key_section.png)

## 1. Where the wobble comes from

**The parts and keys.** Both parts are Cubware's originals
([Ursa-Laboratories/Cubware](https://github.com/Ursa-Laboratories/Cubware) at `0d9e2db`, files
checked by sha256): the tip rack (21 × 138 mm, 66 mm tall) and the 9-vial holder (33.1 × 297 mm,
35 mm tall). Each has two triangular key pockets on one line, 90 mm (two slot rows) and 225 mm (five
rows) apart. The keys are the 3-dot keys of 2026-11-23
(`deck_clip_key_v2_1_tri_w10.4_{tiprack,vialholder}`, from the capper v2 work on
`claude/issue-354-20261123-2355`): a 10.4 × 24.8 mm pill, two latch arms below it with barbs, and a
T or V nub sized to each part's pocket.

**The deck.** Ben gives the polycarbonate deck as 9 mm thick
([PR #348](https://github.com/vertical-cloud-lab/byu-vcl/pull/348), 2026-11-19; Cubware's CAD: 10.0),
and measured the slots at 10.5 mm wide (CAD: 10.0) on #354 in November. Nobody has put calipers on
the deck's thickness or the slots' length yet (the CAD says 25.0 mm long), which is why the test plan
starts there. Slot columns are 25 mm apart (x) and rows 45 mm apart (y), all with their long axis
along y.

**The gap** (figure above). As built, the 3-dot key's ramp runs from 8.9 mm down at the arm to the
barb's tip at 10.32 mm, 30.9° from vertical. It meets a 10.0 mm slot's edge 9.07 mm down, and a
10.5 mm slot's edge 0.42 mm lower, 9.49 mm down. So on a 9.0 mm deck each key lifts 0.49 mm freely
before the barb touches the deck's bottom edge. On the deck as drawn (10.0 mm thick, 10.0 mm slots)
the same barb would be pressed in, with about 4.9 N of preload a key.

**Which way they rock.**

![Both parts on the deck's slot grid](img/plan_stance.png)

Across the key line (roll), the only things resisting a push are the part's weight on a lever of
half its width (10.5 mm for the tip rack, 16.5 mm for the holder) and, once a key has lifted
0.49 mm, its latch. The pill (10.4 mm wide in the 10.5 mm slot, full width for 5.7 mm down) jams
diagonally at about 1 degree, which is what stops the roll: ±1.3 mm at the tip rack's top plate,
±1.5 mm at a 20 mL vial's cap. Along the key line (pitch) the part only slides by the slot length's
play: 0.2 mm peak to peak if the slots are 25.0 mm long, 0.7 mm if they're as oversize in length as
in width. Ben, in the short (machine transcript): *"when anything is on one axis like this it's
going to have give ... the best course of action would probably be to widen these bases and have
them connected with three different points so we have a secure base ... if that wouldn't take too
much space on the deck"*.

**The weight matters below a threshold.** A part doesn't move at all until the push at its top
passes its weight times its half-width over its height. The model takes the parts empty, with
estimated weights of 0.45 N for the tip rack and 1.2 N for the holder (its solid volume is 163 cm³,
so about 120 g printed), so the empty holder tips at about 0.25 N. With nine capped 20 mL vials in
it (about 23 g each), it holds still up to about 0.7 N, and then rolls just as far: in the model it
moves at 1 N today, at 3 N with A and at 5 N with B.

**The model.** [`analysis/rocking.py`](analysis/rocking.py) is a quasi-static model of one rigid
part on the deck, in a vertical section across or along the key line: stiff one-sided contacts for
the deck and the slot walls (pill corners, and the slot's top edges against the pill's faces), a
latch spring per key with its free lift or preload and its release force, an optional pad under
the part, and an optional side spring. [`analysis/wobble_model.py`](analysis/wobble_model.py)
reads the parts' footprints, key pockets and heights and the deck's slot grid from Cubware's files,
works out each latch from its barb geometry, and pushes each part sideways at its top for today's
keys and each fix ([output](analysis/wobble_model_output.txt)). Assumptions: the keys are glued or
pressed firmly into the part (the 11-23 T nub presses in by 0.05 mm a side, the V nub is line to
line, so glue the V ones); parts and deck are rigid; friction is left out except in the latch's
release force. Each key's latch acts at its middle; the two barbs, 10.5 mm apart, also resist the
key tilting, so A and B are if anything a little stiffer than shown. An independent review
(2026-12-16) re-derived the latch numbers and found the model's contacts sound.

![Push at the top against movement at the top, across the key line](img/wobble_model.png)

## 2. The fixes compared

Tip rack / 9-vial holder, both empty. **Light touch**: movement at the top, peak to peak, as a
0.25 N touch goes from one side to the other. **Moves at**: the smallest push at the top, either way,
that moves it more than 0.2 mm (a firm fingertip is about 2 N). From
[`analysis/wobble_model_output.txt`](analysis/wobble_model_output.txt). Forces at μ 0 to 0.3 (PLA on
polycarbonate).

| Fix | Light touch (mm) | Moves at (N) | Seat and lift out | Wear | Flat for the pipette's Z | Cost |
|---|---|---|---|---|---|---|
| **Today**: 3-dot key, 9.0 mm deck | 2.50 / 3.04 | 0.1 / 0.25 | 4.3-7.9 N a key to seat, 4.4-8.1 N to release | none to speak of | on the deck, but each key lifts 0.49 mm | - |
| **Foam tape under the part** (3M 4016, 1.6 mm urethane foam; Zoro, 3/4 in × 15 yd, $33.59; Uline S-10063, 3/4 in × 36 yd, $115) | can't latch | - | The barbs only catch with the foam crushed to 0.49 mm (70 %): roughly 630 N under the tip rack (from an assumed foam stiffness), against 8.8 N that its two keys hold. The keys pop out | foam takes a set and creeps | no: sits 1+ mm up, and moves with the foam | $34 a roll |
| **Rubber sheet under the part** (neoprene 40A, 1/32 in, adhesive back; Zoro G2449458, 36 × 36 in, $55.75; McMaster-Carr 8445K11, 12 × 12 in) | can't latch | - | 0.8 mm is thicker than the 0.49 mm of free lift, and a thin bonded rubber layer barely compresses (shape factor about 10), so the barbs never catch | - | no: 0.8 mm up | $56 a sheet |
| **Printed TPU pad or 0.5 mm shim** (the A1 mini has a TPU profile, Bambu TPU 95A HF @BBL A1M: 230 °C, 12 mm³/s; TPU 95A's modulus is about 10 MPa, so a thin pad barely compresses) | 1.32 / 0.11 | 0.25 / 0.5 | as today | TPU creeps a little | 0.5 mm up: re-teach Z | pennies |
| **Crush ribs or press fit** on today's key, as crushed | 0.03 / 0.01 | 3 / 3 | zero clearance, so each key is a hard push in and out | each insertion shaves the ribs | as today | a reprint |
| ... the same, worn 0.02 mm a side | 1.01 / 1.18 | 0.1 / 0.25 | | | | |
| **Keys in x and y with today's latch** (a stance ear, today's keys) | 2.19 / 1.04 | 0.1 / 0.25 | as today, 3 keys | none | as today | an ear, 3-6 g PLA |
| v3 latch alone, no side spring | 0.10 / 0.10 | 1.5 / 2 | as A | as A | as A | as A |
| **A. v3 key**: latch that pulls down + side spring | **0.00 / 0.00** | **2 / 2** | 4.8-12 N a key to seat, 7.2-16 N to release (including the side spring's friction); lift one end first | elastic: 0.39 % strain in the arms when seated, 0.64 % in the spring; PLA relaxes some over months | better than today: held down on the deck | 22 g PLA for 8 keys |
| **B. A + a stance ear** (3 keys, Ben's three points) | **0.00 / 0.00** | **4 / 4** | as A, with a third key | as A, and a glue joint | as A | + an ear (3-6 g PLA) and CA glue |
| A + an ear on each side (4 keys) | 0.00 / 0.00 | > 5 / > 5 | 4 keys | as A | as A | + one more ear |

**Seating and lifting out, by people and the robot.** CubOS (upstream `ef4eeeb`, 2026-12-11) has no
gripper and no command that moves labware, so people seat and lift these parts; the robot loads them
as it works: `pick_up_tip` presses down on the tip rack, and `decap` lifts a cap off a vial, which can
pull up on the holder. Lifting a part straight up releases both its keys at once: 14-33 N with A
(9-16 N today) and 22-49 N with B. Lifting one end first takes one key at a time (7-16 N), which is
how to do it by hand. Pressing a part in straight takes 10-24 N with A (9-16 N today), or one end at
a time. The side spring adds to both: its 5.7 N presses the bump on one wall and the pill on the
other, so at μ 0.3 its friction is 3.4 N a key. For the robot, A is the better latch: a pull on
today's keys, such as a cap that sticks, lifts them 0.49 mm with nothing but the part's weight
resisting; with A nothing lifts until the pull passes 3.2 N at a key.

Prices as seen on the vendors' sites on 2026-12-16. McMaster-Carr's pages wouldn't load from here,
so its part has no price. Other thin foams, such as Poron microcellular urethane (Zoro G4034484,
1/32 in × 12 × 12 in, no adhesive, $8.75), behave like the foam tape: anything that pushes the whole
footprint up has to be crushed past the latch's free lift before the keys catch. The 630 N is only
an order of magnitude (real foam stiffens steeply near full compression), but the conclusion
doesn't depend on it: for the keys' 8.8 N to hold the foam at 0.49 mm, it would have to need under
3 kPa at 70 % compression, softer than any tape foam.

**Ranking:**

1. **B: v3 keys plus a stance ear**, wherever the slot an ear needs is free (one column over, at
   the tip rack's middle row or beside the holder's vial 5). It holds twice the push that A does (3 N against 1.5 N at the top), and it is
   Ben's three-point base without redesigning the parts.
2. **A: v3 keys alone.** A drop-in: same pill, same nubs, no deck space, no change in Z. Takes out
   the light-touch wobble completely and holds to 1.5 N at the top.
3. Crush ribs or a press fit: as good as A at first, but they get their fit by being crushed, so
   the wobble comes back as they wear, and a zero-clearance pill is hard to push in.
4. A 0.5 mm shim or TPU sheet: about halves the tip rack's wobble, and Z moves up by its
   thickness.
5. Foam or rubber under the part: doesn't work with clip-in keys. It would need a hook that can't
   let go, which then can't be lifted out either.

**Keys in x and y need the new latch.** An ear on today's keys barely changes the tip rack
(2.19 mm under a light touch, against 2.50) and leaves both parts moving at 0.1-0.25 N, because each
key, the ear's included, can still lift 0.49 mm before it holds anything. With the v3 latch every
key is preloaded, so it holds from the start, and the third key doubles the push it takes to move
the part (4 N against 2 N in the model).

**The viewer's idea, kept where it works.** The point of the suggestion, something springy that
takes up the gap, is right; it just has to sit where it pulls the part down rather than up. In the
v3 key the springs are the latch arms, which press on the deck's underside, and the side spring,
which presses on the slot's wall. A whole key printed in TPU, slightly oversize, would put the
compliant layer in the slot itself, held by friction; but TPU 95A is about 250 times less stiff than
PLA, so how far a part would lean on it needs a test, and it isn't designed here.

## 3. The designs

Both are built by [`cad/build_v3.py`](cad/build_v3.py) (CadQuery), with
[`cad/params_v3.json`](cad/params_v3.json); STEP files in [`step/`](step/), STLs as drawn in
[`stl/`](stl/) and on the bed in [`stl/print/`](stl/print/).

![The v3 key from two sides, and the stance ears on their keys against Cubware's parts](img/parts_3d.png)

### A. The v3 key (`deck_key_v3_T_tiprack`, `deck_key_v3_V_vialholder`)

The 3-dot key, changed only below the pill and on one face:

| | 3-dot key (11-23) | v3 |
|---|---|---|
| Barb ramp, from vertical | 30.9° as built (30° drawn) | 35° |
| Ramp meets a 10.5 mm slot's edge | 9.49 mm down (below a 9.0 mm deck) | 8.65 mm down (inside it) |
| On the 9.0 mm deck | 0.49 mm free lift | barbs pressed in 0.245 mm (0.231 as sliced): 3.2 N a key pulling down (3.0 as sliced) |
| Decks with no free lift | 9.49-10.32 mm | 8.65-9.45 mm |
| Latch arms | 1.3 mm thick, top at -8.9 | 1.4 mm thick, top at -8.15, outer face 0.21 mm further out |
| Arm stiffness at the barb (FEA) | 7.4 N/mm | 9.18 N/mm |
| Releases (no friction / μ 0.3) | 4.4 / 8.1 N a key | 7.2 / 16.4 N a key (13.0 from the barbs, 3.4 from the side spring's friction) |
| Seats (no friction / μ 0.3) | 4.3 / 7.9 N a key (30° lead-in) | 4.8 / 11.8 N a key: the barbs' 25° lead-in, then the bump's lead-in while the barb tips rub the walls |
| Side play | 0.05 mm a side | none: a 0.65 mm beam in the pill's +x face, with a 0.22 mm bump, pushes the pill onto the far wall with 5.7 N (3.3-8.0 N in a 10.45-10.55 mm slot) |
| Pill's straight sides | to 5.7 mm down | to 5.4 mm down, so the arms clear the chamfer at full travel (0.46 mm, FEA) |
| Nub, marks | T or V; 3 dimples | the same T or V nub and letter; a "3" at the -y end |

The preload depends on the deck: 1.4 N a key at 8.8 mm, 5.0 N at 9.2 mm, and none below 8.65 mm.
That is why measuring the deck comes first in the test plan.

**FEA** ([`fea/run_fea_v3.py`](fea/run_fea_v3.py), gmsh tet10 + CalculiX, PLA at E = 2600 MPa, the
same load case as the capper v2 run of the 3-dot key's arm; [results](fea/fea_v3_results.json)):
the arm takes 9.18 N/mm at the barb, with 0.89 % peak strain at its root at the full 0.56 mm of
travel going in (the 3-dot key's: 1.35 % at 0.75 mm), and 0.39 % when seated; its free end moves in
0.81 mm and stays 0.46 mm below the chamfer. The side spring takes 47 N/mm, 5.7 N when seated, with
0.64 % peak strain.

**Fit** ([`cad/check_fit_v3.py`](cad/check_fit_v3.py), [output](cad/fit_check_v3.txt)): seated in a
10.5 × 25.0 mm slot of a 9.0 mm deck, only the barbs (0.245 mm at the deck's bottom edge) and the
bump overlap the deck; the rest of the key is at most 10.400 mm wide and 24.8 mm long at every
height, so it goes in.

### B. Stance ears (`ear_tiprack_px`, `ear_tiprack_nx`, `ear_vialholder_px`, `ear_vialholder_nx`)

A plate 4 mm thick that stands on the deck beside the part, with Cubware's triangular pocket for one
more v3 key (V nub) in the next slot column, 25 mm across, on a row between the part's two keys (the
middle row for the tip rack, the row beside vial 5 for the holder), and a 3 mm wall that is glued to
the part's side, with two gussets.

- **Tip rack:** `ear_tiprack_px` for its +x side and `ear_tiprack_nx` for its -x side (the rack's
  key line is 0.37 mm off its middle, so the two differ). 34 mm long, the wall 28 mm tall against
  the rack's solid 2 mm side wall.
- **9-vial holder:** `ear_vialholder_px` for its +x side and `ear_vialholder_nx` for its -x side,
  at vial 5, the middle one. Its wall wraps vial 5's round side ±50° below the 18 mm seat. Its key
  sits on the slot row three rows from the holder's key under vial 1. That row is 3 mm off vial 5's
  center, so the two ears are mirror images: one ear turned round would put its key 6 mm off the
  row.
- **Fit:** glue face 0.10 mm off the tip rack's side and 0.10-0.15 mm off the holder's, no overlap
  with either part, and each ear's key exactly 25 mm across and a whole number of rows along
  ([`cad/check_fit_v3.py`](cad/check_fit_v3.py), [output](cad/fit_check_v3.txt)). Glued on the
  deck, an ear lines up with its slot by itself.
- **Deck space:** one slot in the next column, and 21 × 34 mm (tip rack) or 24 × 30 mm (holder) of
  deck beside the part.

## 4. Parts ready to print

Sliced with Bambu Studio 02.09.02.65's command line for the **A1 mini, 0.4 mm nozzle, Bambu PLA
Basic, textured PEI plate (65 °C), 220 °C**, as the 11-23 keys were: 3 walls, 20 % grid infill, no
brim, no supports. **Nothing has been staged or sent.**

| Plate | File | Layers | Time | PLA | On it |
|---|---|---|---|---|---|
| v3 keys | [`slice/v3_keys_3T_5V_A1mini_PLA_0.12mm.3mf`](slice/v3_keys_3T_5V_A1mini_PLA_0.12mm.3mf) | 0.12 mm (141) | 1 h 23 min | 21.9 g | 3 T keys (2 for the tip rack + 1 spare), 5 V keys (2 for the holder, 1 per ear, 1 spare) |
| Stance ears | [`slice/stance_ears_A1mini_PLA_0.20mm.3mf`](slice/stance_ears_A1mini_PLA_0.20mm.3mf) | 0.20 mm (140) | 35 min | 18.5 g | one ear for each side of each part (+x and -x): use the one whose side has a free slot |

The keys print at 0.12 mm because the barb's ramp steps out 0.084 mm per layer at that height,
against 0.14 mm at 0.20 mm, and the whole preload comes from 0.245 mm of it.

**Checked from the G-code** ([`slice/check_gcode.py`](slice/check_gcode.py),
[output](slice/gcode_check.txt)): on all 8 keys the pill is 10.399 × 24.791 mm, 10.619 mm across the
spring's bump (CAD 10.620), 11.620 mm across the barbs (CAD 11.620), T nubs 6.80 × 7.52, V nubs
6.85 × 7.57; the ears' footprints and pockets (6.85 × 7.57) match the CAD; everything is inside the
180 × 180 mm bed. In the layer that holds the deck's bottom edge the barb reaches x = 5.481 mm
(CAD 5.495 at the edge), so the edge holds it 0.231 mm in, against 0.245 mm in the CAD: about 3.0 N
a key instead of 3.2.

![The v3 barb as sliced](img/barb_as_sliced.png)

<img src="img/plate_keys.png" width="45%"> <img src="img/plate_ears.png" width="45%">

The 3MFs came from the command line, so they have no plate thumbnails; open them in Bambu Studio,
look the plate over, and print. Before sending, read the installed nozzle off the printer: these are
sliced for 0.4 mm. To slice again: [`slice/slice.sh`](slice/slice.sh).

## 5. Test plan (for Ben)

**0. Measure first (5 min).** With calipers, the deck's thickness at the edges of three or four of
the slots the tip rack and holder use, and those slots' width and length. Post the numbers on #354.
The 9.0 mm is Ben's figure, not yet a caliper reading, and the v3 latch is drawn for it: if the deck
isn't 8.8-9.3 mm, or the slots aren't 10.45-10.55 mm wide, it needs rebuilding for them (`deck_t`,
`slot_w` in `cad/build_v3.py`), so stop there.

**1. Before: film today's wobble.** Phone on a stand, side-on, level with the part's top, with a
ruler (mm) standing next to the part's top. Test the holder with the vials it normally holds, and
keep them the same for every test. Two tests, with today's keys:
- *Wiggle:* the same finger wiggle as in the short, across the key line, then along it.
- *Push test:* tie a thread to the part's top (the tip rack's top plate; for the holder, the cap of
  the vial in position 5) and run it level, square to the key line, over a free-turning pulley at
  the same height (a thread spool on a pencil, taped to a stack of books), then down to a paper cup.
  A fixed pen won't do: the thread's friction on it loses about a third of the weight. Add weight:
  10, 25, 50, 100, 150, 200, 300 and 400 g (0.1 to 4 N; coins, or water weighed on a kitchen scale).
  Film the ruler at each weight, both directions across the key line. Expect the tip rack to move
  about 1 mm by 10 g, and the holder by 30 g with one vial in it, or 70-100 g with all nine.

**2. Print** the two plates (A1 mini, 0.4 nozzle, PLA). Check each key: the pill should measure
10.40 mm across its flats away from the bump, about 10.62 mm across the bump, and the arms should
flex in by hand. A key on its own in a slot isn't a test: nothing on top stops it at flush, so it
can sink up to 0.35 mm below and be pushed through. In a part, the part stops it.

**3. Fit A.** Glue each key's nub into its pocket with gel CA, off the deck, T keys in the tip rack
and V keys in the holder, as with the 11-23 keys, and let it cure. Press each part in, one end at a
time: each key should click as it seats, with a firm press (about 1 kg at that end). Then pull up
gently at each end: the part shouldn't lift until you pull hard (1-1.7 kg at that end). If a key
won't click with the part flat on the deck, the deck is thicker than 9.45 mm there; if an end
still lifts under a light pull, it's thinner than 8.65 mm (step 0). To lift a part out, lift one end
first.

**4. After A: the same two tests,** same weights, same camera spot. Expect no visible movement up to
150 g at the top (200 g for the holder with all nine vials), the tip rack to give about 1 mm at
200 g, and both parts to stay down when you wiggle them.

**5. Fit B** (if the slot an ear needs is free: one column over, at the tip rack's middle row, or
beside the holder's vial 5). Pick the ear for that side (`px` for +x, `nx` for -x). Glue a V key
into the ear's pocket with gel CA, off the deck, and let it cure. Put the part in, keyed, then the
ear's key into its slot, and push it home; the ear's wall should sit about 0.1 mm off the part's
side. Glue the wall to the part with gel CA or 5-minute epoxy on the wall's upper part only, not
the bottom 5 mm, so nothing runs onto the deck or into a slot, and let it set before lifting.
Optional: while the glue sets, push the part toward -y and the ear toward +y, which takes up the
slot length's play too.

**6. After B: the same two tests.** Expect no visible movement up to 300 g (400 g for the holder
with all nine vials).

**Post on #354:** the measurements from step 0, the before and after videos, the weight at which
each part first visibly moves, and anything that was too hard to seat or lift out, or cracked.

## 6. Done and not done

**Done:**
- Model of the wobble from Cubware's own files and Ben's numbers: where the gap is (the latch's
  0.49 mm free lift, from the 10.5 mm slots), which way the parts rock, how far, and at what push,
  empty and with the holder's vials in.
- Comparison of compliant layers (foam tape, rubber sheet, printed TPU, shim), crush ribs, keys in
  x and y, and combinations, with vendor part numbers and prices and the A1 mini's TPU profile.
- Two designs, built, FEA-checked and fit-checked: the v3 key (T and V) and the stance ears, one for
  each side of each part.
- Both plates sliced for the A1 mini and checked from the G-code; 3D views; a test plan.
- An independent review of the latch math, the model and this README (2026-12-16). It found no
  error in the formulas or the contacts, and its corrections are in: today's barb as built (0.49 mm
  of free lift, not 0.46), the side spring's friction in the seat and release forces, the sliced
  barb's layer, the parts' weights, and safer bench steps.

**Not done:**
- Nothing printed or tested: every number here comes from the model and the FEA.
- The deck's thickness and the slots' length haven't been measured with calipers. The length play
  (0.2-0.7 mm along the key line) isn't fixed by A or B, except by the optional glue-time push in
  step 5.
- The parts' weights are estimates; they only set the push below which a part doesn't move at all.
- Sliced for the A1 mini in PLA only. The STLs print on any printer, but PETG is less stiff than
  PLA, so in PETG the preload and the seat and release forces would all drop.
- The robot's own loads on the parts (pressing tips on, pulling caps off) weren't measured, so
  it isn't known how close they come to the 3.2 N a key at which A starts to lift.
- PLA's creep under the seated strain (0.39 %) will relax some of the preload over months; how much
  is for the test over time.

## Files

| Path | What |
|---|---|
| [`analysis/rocking.py`](analysis/rocking.py) | Quasi-static rocking model of a keyed part |
| [`analysis/wobble_model.py`](analysis/wobble_model.py), [output](analysis/wobble_model_output.txt) | The model for both parts, today and every fix |
| [`analysis/figures.py`](analysis/figures.py) | `img/key_section.png`, `img/plan_stance.png` |
| [`analysis/render_parts.py`](analysis/render_parts.py) | `img/parts_3d.png` (3D views, no OpenGL needed) |
| [`cad/build_v3.py`](cad/build_v3.py), [`params_v3.json`](cad/params_v3.json) | The v3 key and stance ears |
| [`cad/check_fit_v3.py`](cad/check_fit_v3.py), [output](cad/fit_check_v3.txt) | Fit in the slot and against the parts |
| [`fea/run_fea_v3.py`](fea/run_fea_v3.py), [results](fea/fea_v3_results.json), [`ccxrun.py`](fea/ccxrun.py) | FEA of the arm and the side spring |
| [`step/`](step/), [`stl/`](stl/), [`stl/print/`](stl/print/) | The parts as drawn, and on the bed |
| [`slice/`](slice/) | Sliced 3MFs, the slicing script and the G-code check |

Run from this folder, in order: `python cad/build_v3.py`; `python fea/run_fea_v3.py`;
`python analysis/wobble_model.py /tmp/cubware-0d9e2db` (downloads Cubware's files at `0d9e2db` to
that folder and checks their sha256); `python analysis/figures.py`;
`python analysis/render_parts.py /tmp/cubware-0d9e2db`;
`python cad/check_fit_v3.py /tmp/cubware-0d9e2db`; `bash slice/slice.sh`. Needs cadquery, trimesh,
shapely, scipy, matplotlib, gmsh and CalculiX (`ccx`).
