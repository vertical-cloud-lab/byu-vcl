# Fixed shelves in the campaign queue model (issue #505)

Sterling asked for "the full benchmark comparison for the multi-year simulated campaigns that take into consideration
real workflow constraints". This folder adds the fixed-shelf layouts of [`fixed-shelf-lab/`](https://github.com/vertical-cloud-lab/byu-vcl/blob/e1c29d5/fixed-shelf-lab/README.md)
to the queue model of [PR 410](https://github.com/vertical-cloud-lab/byu-vcl/blob/54f49f8/vertical-lab/notes/vertical_lab_worth_it.md#6-outside-users-the-queue-model)
(`twin/worth_it.py` at [54f49f8](https://github.com/vertical-cloud-lab/byu-vcl/blob/54f49f8/vertical-lab/twin/worth_it.py)),
and replays round 5's two-year campaigns (PR 405, [4bb91b1](https://github.com/vertical-cloud-lab/byu-vcl/tree/4bb91b1/vertical-lab/out/twin5/events))
through every layout, with the same outside users, the same decisions and the same upkeep visits.

## The short answer

Round 5's two-year campaigns at 60 % outside load, with PR 318's upkeep visits in every layout (medians over the logs;
[`tables_r5.md`](tables_r5.md) has everything, with 10th-90th percentiles):

- **With the twin's timing, transport does not bind in any fixed layout.** A, A3 and B serve 99.9 % of outside
  requests and return samples in 2.3-2.5 h on average, as two mobile units on benches do (flat, 2.4 h). Two units at
  the VLM take 8.3 h and turn 6 % away. The pallets never move, which removes the tray lock that PR 410 found was the
  VLM's whole disadvantage. The busiest gantry is 22 % busy in A (one gantry a system), 37-38 % in B and A3 (one for
  96 pallets) and 79 % in B3, where one travelling portal serves two labs and outside users wait 4.0 h.
- **With PR 332's attended time, a single gantry binds.** At the pallets the gantry's arm is the one that attends,
  so attended time lands on it. A has two gantries plus two floor units a lab, so four arms: it serves 95 % in
  10.4 h, with its busier gantry 86 % busy. B and A3 serve 72-73 % in 23-24 h, their gantry 85-87 % busy (its
  ceiling). B3 serves 48 % in 40 h. The VLM and flat layouts with two units serve 60-61 % in 34 h, units at their
  72 % ceiling. A is the only layout here that comes close to carrying 60 % with attended time, and only because it
  has more arms.
- **Gantry lockout.** The truck keeps the busiest gantry out for about 160-195 h a year in A, 275-305 h in B and A3,
  and 560-620 h in B3, all on weekday day shifts (2,080 h a year). That is 8-15 % of the day shift for one lab and
  about 30 % in B3. It costs the atomizer a few starts. Of each log's 805 atomizer runs, 14-40 start more than 30 min
  late on average in the fixed layouts (sums over four logs: A 70, A3 55, B 160). That compares with 2 on benches (7)
  and 16 at the VLM (62), where a visit holds the opening that the doser's tray shares.
- **The truck** is busy 3 % of the time, or 6 % in B3 (two labs, one truck).
- **Technician at height: about 25 h a year per lab** (50-55 visits a year with the platform above 4 ft), because the 16
  bay levels the lab uses sit on levels 0-2, with the most visited lowest. About 106 h a year with the platform
  raised at all. **With the racks full** (all 48 bay levels a lab carrying a modelled tray's upkeep, log s0, 60 %,
  `full_rack`), it is **about 590 h a year per lab**, in about 1,020 visits above 4 ft. The truck is then 9 % busy. A's
  busier gantry is locked out 500 h a year and B's portal 920 h (44 % of the day shift). B then slips: internal steps
  end 1.5 h late on average and 241 atomizer runs start late, while A holds (0.15 h, 96).
- **Internal work keeps the twin's pace.** With the twin's timing, internal steps end 0.01-0.07 h later than the
  twin's on average in A, A3 and B, against 0.2 h in B3 and at the VLM. With attended time it is about 0.4 h in the
  fixed layouts and on benches, and 0.65 h at the VLM.
- **At 30 % outside load every layout carries the work, except B3 with attended time.** With the twin's timing,
  everything is served in 1.5-1.6 h (VLM: 2.1 h). With attended time, A takes 1.7 h, B and A3 2.1 h, flat 2.3 h and
  the VLM 4.4 h. B3's one portal is already 87 % busy there: it serves 76 %, in 38 h.

Scope. The CPU was shared with a video render, so the grid was cut short in priority order (`priority_specs`). In
each timing and load every layout uses the same logs. At 60 % that is round 5's s0-s3, and s0-s2 for the one-unit
layouts. At 30 % and 0 % it is s0-s2. B3 has one pair for each load (s0 with s4). PR 410 ran all 16 logs and its spreads were narrow (VLM + 2 at 60 %: 8.0 h, 7.9-8.1). Days to targets are
not computed for round 5, as in PR 410, because round 5's targets are its own.

<!-- headline: written by report.py (headline_r5.md) -->
**The twin's timing, 60 % outside load:**

| Layout | Logs | Outside jobs served | Request to sample back (h): mean, 95th pct | Busiest gantry or opening busy | Units busy | Atomizer runs late (sum) | Gantry lockout (h a year) | Truck busy | Technician at height (h a year, a lab) |
|---|---|---|---|---|---|---|---|---|---|
| VLM + 1 unit | 3 | 87.6 % | 14.2 (13.9-14.2), 33.0 | 26 % (opening) | 59 % (58-60 %) | 847 | - | - | - |
| VLM + 2 units | 4 | 93.8 % | 8.3 (8.2-8.3), 25.5 | 26 % (opening) | 29 % | 62 | - | - | - |
| flat + 1 unit | 3 | 91.0 % | 14.5 (14.4-14.6), 22.5 | - | 68 % (67-69 %) | 1457 | - | - | - |
| flat + 2 units | 4 | 99.9 % | 2.4, 5.9 | - | 34 % (34-35 %) | 7 | - | - | - |
| A + 1 floor unit | 3 | 99.9 % | 2.3, 5.9 | 22 % (gantry) | 14 % | 82 | 194 (190-195) | 3 % | 25 |
| A + 2 floor units | 4 | 99.9 % | 2.3 (2.2-2.3), 5.9 | 22 % (gantry) | 7 % | 70 | 192 (189-195) | 3 % | 25 |
| A3 + 2 floor units | 4 | 99.9 % | 2.4 (2.3-2.4), 6.1 | 38 % (37-38 %) (gantry) | 7 % | 55 | 305 (304-307) | 3 % | 25 |
| B + 2 floor units | 4 | 99.9 % | 2.5 (2.4-2.5), 6.2 | 37 % (36-37 %) (gantry) | 7 % | 160 | 304 (303-307) | 3 % | 26 |
| B3 (two labs) + 2 units a lab | 1 | 99.7 % | 4.0, 10.5 | 79 % (gantry) | 8 % | 101 | 618 | 6 % | 26 |

**PR 332's attended time, 60 % outside load:**

| Layout | Logs | Outside jobs served | Request to sample back (h): mean, 95th pct | Busiest gantry or opening busy | Units busy | Atomizer runs late (sum) | Gantry lockout (h a year) | Truck busy | Technician at height (h a year, a lab) |
|---|---|---|---|---|---|---|---|---|---|
| VLM + 1 unit | 3 | 29.7 % | 82.0 (81.8-82.0), 98.7 | 38 % (38-39 %) (opening) | 73 % (71-73 %) | 505 | - | - | - |
| VLM + 2 units | 4 | 61.3 % | 33.6 (33.4-33.7), 56.4 | 59 % (58-60 %) (opening) | 72 % (71-73 %) | 171 | - | - | - |
| flat + 1 unit | 3 | 28.8 % | 84.8 (84.6-84.8), 105.3 | - | 72 % (71-73 %) | 384 | - | - | - |
| flat + 2 units | 4 | 60.4 % | 34.3 (34.2-34.4), 40.7 | - | 72 % (71-73 %) | 137 | - | - | - |
| A + 1 floor unit | 3 | 94.7 % | 10.8 (10.8-11.1), 25.6 | 86 % (84-87 %) (gantry) | 61 % (60-62 %) | 253 | 164 (160-164) | 3 % | 25 |
| A + 2 floor units | 4 | 94.8 % | 10.4 (10.3-10.5), 25.4 | 86 % (85-87 %) (gantry) | 33 % (32-33 %) | 49 | 161 (158-164) | 3 % | 25 |
| A3 + 2 floor units | 4 | 72.7 % | 23.3 (23.2-23.3), 35.7 | 87 % (85-88 %) (gantry) | 41 % (40-41 %) | 74 | 274 (273-276) | 3 % | 25 |
| B + 2 floor units | 4 | 72.1 % | 23.5 (23.5-23.6), 36.3 | 85 % (83-86 %) (gantry) | 41 % (40-41 %) | 57 | 273 (272-276) | 3 % | 26 |
| B3 (two labs) + 2 units a lab | 1 | 48.3 % | 39.8, 83.0 | 87 % (gantry) | 41 % | 101 | 557 | 6 % | 26 |
<!-- /headline -->

![Outside turnaround at 60 % outside load, by layout](turnaround_r5.png)

![Busiest gantry's busy share and lockout hours at 60 % outside load](gantry_r5.png)

**Compared with PR 410's runs without upkeep** (its [`tables_r5.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/54f49f8/vertical-lab/out/worth_it/tables_r5.md), 16 logs):
two units at the VLM, 60 %, twin's timing, went from 94.3 % served in 8.0 h to 93.8 % in 8.3 h. The atomizer runs
that start late went from 4 to 62, because a visit holds the Shuttle's opening and tray B (the doser) shares it. On
benches nothing moved (99.9 %, 2.4 h).

**What the fixed layouts change, and what they don't.** They remove the tray lock: instruments that shared a tray
share a level but never wait for each other. They replace the opening with a gantry that needs no docking. And they
take the mobile units off the instruments in the racks, so with the twin's timing the floor units are 7 % busy
against 29-35 %. What they add is the lockout, a second hand-off at the shelf for every pallet-to-floor move (1.2-1.6
a day each way per lab), and, in B, A3 and B3, one arm for 96 or 192 pallets. That arm is what binds when the arm has to
attend.

**Limits.** The gantry, truck and shelf timings are stand-ins (table below). No gantry has been built or timed, and
the 12 m climbing beam is beyond a standard gantry's 2 m Z stroke. The lockout rule (whole zone for A and B) follows
the concept. A rule that lets a fixed beam work away from the truck would shorten A's and B's lockouts. The visits
are PR 318's, and most of its intervals are "assumed" there. The replay keeps the twin's decisions fixed, so a lost
slot moves later work instead of being re-planned, as in PR 410. One more simplification: B3's four mobile units
share PR 410's one-charging-at-a-time rule across both labs.


## Method

**The model is PR 410's, unchanged.** It keeps the twin's decisions, decision windows, start slots, instrument hours
and unit counts from a committed event log (those are the workflow constraints), and replaces the twin's 6 min robot
booking with a transport layer. Outside jobs arrive at random at the instruments in `twin/cloud.py`'s catalogue, at 0,
30 or 60 % of each instrument's clock, and take only the gaps the twin's plan leaves. Two timings: the twin's (a load
and an unload a step) and PR 332's attended time (the arm stays at the instrument for its share of each step; the
powder line has a cell with its own arm). Read PR 410's module docstring and note for the rest: nothing there is
changed. [`fixed_queue.py`](fixed_queue.py) imports `worth_it` from a pinned extract and subclasses its `Sim`. With
upkeep visits off, the VLM and flat layouts reproduce `worth_it.Sim` number for number (a test checks it).

**What is added:**

1. **Four fixed layouts**, as in [`layouts.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/e1c29d5/fixed-shelf-lab/layouts.py):

   | Layout | Gantries in the model | Zone of one gantry | Lockout while the truck is in the zone |
   |---|---|---|---|
   | A | one fixed gantry per system (two) | one system, 48 pallets | the whole gantry parks at the top |
   | B | one portal for both faces | two facing systems, 96 pallets | the whole portal parks at the top |
   | A3 | one travelling frame for the row | both systems, 96 pallets | the truck's bay and one either side; the frame can't pass |
   | B3 | one travelling portal for two labs (two logs merged) | four systems, 192 pallets | the truck's bay and one either side, both faces; can't pass |

   **A2 and B2 are not simulated: they are four copies of A and of B**, each lab with its own gantries and aisle, so
   their per-lab numbers are A's and B's. One caveat: B2 puts two labs' faces in each aisle, so if it has one truck per
   aisle, two labs share it; B3's truck numbers (two labs, one truck) bound that.
2. **Trays become pallet levels.** Each of worth_it's Kardex trays (and PR 318's other trays, which only matter for
   upkeep) is one bay level: two 48 x 48 in pallets, 2438 mm side by side against the tray's 2450 mm (the bay's
   120 in beams leave 6 in between them).
   Shuttle 1's trays go in system 0 and Shuttle 2's in system 1, so each of A's gantries does what one opening did.
   In each system the trays people visit most take the lowest levels, three to a level, and within a level the
   tray robots visit most takes the bay nearest the handoff shelf. The reason for that order: a gantry climbs a level
   in about 3 s, while a technician lifted above 4 ft needs fall protection. The plan (system, bay, level 0 = bottom
   beam at 0.33 m):

   | Tray | On it (twin's stations) | Upkeep h a year (PR 318) | A, A3: system, bay, level | B, B3: face, bay, level |
   |---|---|---|---|---|
   | B | doser | 29 | 0, 0, 0 | north, 2, 0 |
   | F | furnace, prep | 45 | 0, 1, 0 | north, 1, 0 |
   | A | immersion, cubxl | 32 | 0, 2, 0 | north, 0, 0 |
   | J | store: cups, vials, stubs | 26 | 0, 0, 1 | north, 2, 1 |
   | C | printers (off the route) | 14 | 0, 1, 1 | north, 1, 1 |
   | D | byu_sem, xrd | 15 | 0, 2, 1 | north, 0, 1 |
   | H | stencil printer, LumenPnP (off the route) | 8 | 0, 1, 2 | north, 1, 2 |
   | E | psd, nanoindent, pip | 8 | 0, 2, 2 | north, 0, 2 |
   | G | Form 4 (off the route) | 14 | 1, 0, 0 | south, 2, 0 |
   | N | store: feedstock jars | 26 | 1, 1, 0 | south, 1, 0 |
   | O | store: atomized lots | 26 | 1, 2, 0 | south, 0, 0 |
   | L | tensile, hardness | 9 | 1, 0, 1 | south, 2, 1 |
   | I | SnowPods (off the route) | 14 | 1, 1, 1 | south, 1, 1 |
   | S | spares (proposed) | 7 | 1, 2, 1 | south, 0, 1 |
   | M | xrf | 3 | 1, 0, 2 | south, 2, 2 |
   | K | density | 1 | 1, 1, 2 | south, 1, 2 |

   Bays are numbered along each system's own x; A's shelf is next to bay 2 of system 0 and bay 0 of system 1, B's next to bay 0 of the north face and bay 2 of the south face. Only 16 of each lab's 48 bay levels are used, all on levels 0-2 (decks at 0.47, 1.87 and 3.27 m).

   Instruments that shared a tray share a level, but **pallets never move, so they no longer wait for each other**:
   there is no tray lock. PR 410 found that tray sharing caused the VLM's outside-user queues.
3. **The gantry** is one server for its zone. A move runs X, Y (the B portals, between the faces) and Z at once,
   each a trapezoid. There is no docking or localizing at a pallet, only a camera look (5 s). Loading and unloading
   take worth_it's `t_arm` (60 s) and `t_rack` (20 s), as a mobile unit's arm does. With attended time the gantry's
   arm stays at the pallet for PR 332's share of the step, as the mobile unit's arm stays at a presented tray in
   the VLM.
4. **The handoff shelf.** A sample moving between a pallet instrument and a floor machine goes through a floor-level
   shelf at the rack's end: the gantry carries it to the shelf, and a mobile unit carries it from there (or the
   reverse). In A and A3 the shelf sits in the 1 m gap between the two systems, where both of A's gantries reach it,
   so a move between A's systems is gantry, shelf, gantry. On the floor plan it is midway between PR 318's two
   openings, so the mobile units drive what they drove in the VLM layout. The floor machines keep worth_it's VLM
   floor plan, docks and MiR250 + UR12e units.
5. **Upkeep visits, in every layout.** From PR 318's upkeep model ([`upkeep.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/upkeep.py),
   [`upkeep_model.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/out/upkeep_model.json)):
   every task done at an opening, with a tray pulled out, or by a vendor at a tray instrument (26 tasks), and every
   failure repaired there (27 modes), at PR 318's intervals, durations and failure rates. Calendar tasks repeat at
   their interval; usage-driven ones run at the count PR 318's year booked; failures at PR 318's MTBF on PR 318's
   station hours. All of them are on weekday day shifts (08:00-16:00), as PR 318 books a person's time. A visit waits
   until its instrument is idle (no new outside work is started on it meanwhile), then:
   - **fixed:** the order picker drives from the aisle's end, turns into the bay, the technician checks the tie-off,
     the platform lifts to put the pallet's deck at waist height, the work takes PR 318's hours, then it lowers and
     leaves. While the truck is in the gantry's zone the gantry is locked out (table above), and no other truck work
     happens in that aisle (one truck an aisle).
   - **VLM:** the tray comes to the opening and holds that Shuttle for the visit. Its tray-mates must be idle too,
     since the tray moves.
   - **flat:** the bench is blocked for the visit.

   Each layout also gets its own handling equipment's upkeep. The VLM gets the Kardex's from PR 318: service twice a
   year (8 h), a yearly safety inspection, the opening's monthly clean, the bay dock's quarterly check, and the
   Shuttle's two failure modes. Each gantry gets a stand-in that mirrors those, and each system a yearly rack
   inspection from the truck (EN 15635 asks for one by a competent person at least every 12 months; 2 h at level 4
   is a stand-in). The mobile units' and the floor machines' upkeep is the same in every layout and is left out.
6. **B3 merges two labs.** Log *i* (lab 1) and log *i* + 8 (lab 2) run in one facility. Each lab keeps its own
   instruments, floor machines, mobile units, outside users and upkeep (each drawn as in its own run). They share the
   travelling portal and the truck.

## Assumptions and stand-ins

| What | Value | Source |
|---|---|---|
| Gantry X carriage (fixed span) | 1.0 m/s, 1.0 m/s² | stand-in; Güdel's [FP-5-HP factsheet](https://gudel.cdn.kontainer.com/cdn-static/127d7796/IEiKdKzwksa0/260128-factsheet-fp-5-hp-en.pdf) gives X up to 3 m/s and 3.5 m/s² |
| Gantry Z (the 9.4 m beam and arm climbing two rails) | 0.5 m/s, 0.5 m/s² | stand-in; the FP-5-HP's Z is 3 m/s and 6 m/s², but with a 2 m standard stroke, not a 12 m climbing beam |
| B portal across the aisle | 1.0 m/s, 1.0 m/s² | stand-in |
| A3/B3 travelling frame along the row | 0.5 m/s, 0.3 m/s² | stand-in (a 13 m frame on floor and ceiling rails) |
| Camera look at a pallet or the shelf | 5 s | stand-in (worth_it: 10 s at a presented tray, 60 s to dock a mobile unit) |
| Arm at the instrument | 60 s to load or unload, 20 s at a rack | worth_it's stand-ins, unchanged |
| Truck travel, platform low | 12 km/h | Crown [SP 1500 spec sheet](https://www.crown.com/content/dam/crown/pdfs/en-us/specifications/SP-1500-Spec-Sheet-EN-US.pdf), table 4 (platform under 610 mm) |
| Truck acceleration | 0.5 m/s² | stand-in (not on the sheet) |
| Platform lift, lower | 0.43 m/s, 0.41 m/s | SP 1500 rows 5.2 (36 V with load) and 5.3 (standard lowering) |
| Turn into a bay and square up; tie-off check | 30 s each way; 60 s each way | stand-ins |
| Deck at the technician's waist | platform 1.0 m below the deck | stand-in |
| "At height" | platform floor above 1.22 m (4 ft) | OSHA 29 CFR 1910.28(b)(1), general industry |
| Lockout | whole zone for A and B; the truck's bay ±1 for A3 and B3 | concept: "locked out while the truck is in the zone" (a full-span beam can't pass a raised truck); bays ±1 is a stand-in |
| Upkeep visits | PR 318's tasks, counts, durations and failure rates | PR 318 at cf85d25; 72 of its 121 tasks and all failure rates are "assumed" there |
| Gantry upkeep | mirrors the Kardex's (8 h twice a year, 0.5 h monthly, PR 318's two Shuttle failure modes) | stand-in |
| Weekday 0 | Monday | twin/facility.py's `weekdays` |

## Re-running

```bash
cd fixed-shelf-lab/bench/campaign
bash fetch.sh                          # pinned model and logs from this repo's history into /tmp/fsb
python3 fixed_queue.py stream --workers 2      # round 5's grid in priority order -> runs_r5.jsonl (resumable)
python3 fixed_queue.py collect         # runs_r5.jsonl -> results_r5.json.xz
python3 report.py                      # tables_r5.md, turnaround_r5.png, gantry_r5.png
python3 -m unittest discover -s tests  # or python3 -m pytest tests -q (about 2 min)
python3 fixed_queue.py one r5_vertical_parallel_fast_reorder_s0.json.xz A 2 0.6 '{"attend": "cells"}'
python3 fixed_queue.py one r5_vertical_parallel_fast_reorder_s0.json.xz B 2 0.6 '{}' '{"full_rack": true}'   # racks full
```

`fetch.sh` takes PR 410's model at 54f49f8, round 5's logs at 4bb91b1, round 3b's at a2dec04 and PR 318's upkeep
model at cf85d25. `--model-dir` (or `WORTH_IT_MODEL`), `--events5` and `--events3b` point elsewhere. Seeds are the
log's index in `worth_it.R5_LOGS`, as PR 410's grid uses, so outside arrivals match PR 410's runs; upkeep visits use
their own stream (`7919 * seed + 505`), the same for every layout.

## Files

| File | What it is |
|---|---|
| [`fixed_queue.py`](fixed_queue.py) | The model: `FSim` (worth_it's `Sim` plus gantries, the shelf, the truck and visits), the tray plan, the visit tables, the runner |
| [`report.py`](report.py) | Tables and figures from the results |
| [`fetch.sh`](fetch.sh) | Recreates the pinned inputs in `/tmp/fsb` |
| [`tests/test_fixed_queue.py`](tests/test_fixed_queue.py) | Reproduces worth_it without visits; conservation; the lockout; zero handling keeps the twin's pace; determinism; the upkeep table against PR 318's JSON |
| [`results_r5.json.xz`](results_r5.json.xz) | Every run's summary, 130 runs (`stream` writes the same rows to `runs_r5.jsonl`, a working file that isn't committed) |
| [`film.json`](film.json) | The numbers the film's campaign chart shows, written by `python3 charts_campaign.py summarize` in `fixed-shelf-lab/` |
| [`tables_r5.md`](tables_r5.md), [`headline_r5.md`](headline_r5.md) | The full tables; the table above |
| [`turnaround_r5.png`](turnaround_r5.png), [`gantry_r5.png`](gantry_r5.png) | The figures |
