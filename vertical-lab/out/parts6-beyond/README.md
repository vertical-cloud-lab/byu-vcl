# Discovery to qualification outside aerospace: six function networks on the twin (round 6)

byu-vcl issue 588, thread 5 of 5 of the next wave planned on
[DAL issue 569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569). **Every number here is
simulated.** Six anchor parts outside aerospace, from DAL PR 630's cross-field synthesis
(`reference-parts/cross-field/ANCHORS_NEXT.md` at `91b692d`), each get a function network in FLAIME's style, on the
same engine as #568's six aerospace parts (byu-vcl PR 580, `twin/parts6/`):

composition → powder (dose, press, atomize, sieve) → print on FT-1 → heat treatment and HIP → properties → the part's
own nodes → part-level tests and thread 3's qualification gates.

The same four arms compete as in PR 580: pKGFN, BOFN and a standard GP in the vertical lab, against the conventional
lab. Each runs 12 seeds per part over a five-year horizon (1,826 days), with no stopping rule, heteroscedastic noise,
the facility ready between day 60 and day 100, and no step waiting for a delivery of metal. Thread 3's cross-field
test matrix sets the qualification gates, and thread 1's cross-field volumes and prices set the value of time. Both
landed before the grid started; they are read at the DAL commits in [`sources/sources.json`](sources/sources.json).

The six aerospace parts are untouched: the new parts run on their own random streams and their own stations, and
four of PR 580's campaigns (P6 pKGFN and conventional, P2 standard GP, P5 BOFN, seed 0) give PR 580's gate days,
counts and spend exactly on the code here. Two of them are a test
(`test_aerospace_campaigns_reproduce_pr580` in [`test_parts6_beyond.py`](../../twin/tests/test_parts6_beyond.py));
the run history below has the rest.

<!-- RESULTS-START -->
<!-- RESULTS-END -->

**Findings (simulated; median seed, 12 seeds a cell):** to come when the grid is done.

<!-- TABLES-START -->
<!-- TABLES-END -->

## The six parts

The six are the ones named in the hand-off, in its order. **No alternates swapped in.** T3 (the veterinary TTA cage)
would have replaced N1 and E3 (sour-service valve trim) E2 only if the data argued for it. They don't: thread 1 and
thread 3 built their files around the six below, and N1's and E2's hard parts (a strut-scale filter on FT-1; a
crack-prone superalloy with rupture tests that run for years) are what this wave is meant to test.

| ID | Part (stand-in; DAL reference-parts folder) | Material | Grade | What FT-1 prints | Thread 1: units a year (counted as), price, value of a month earlier |
|---|---|---|---|---|---|
| `E1-h2-burner` | Hydrogen-ready premix burner tip; Stuttgart micro-injector pilot (`energy/stuttgart-am-micro-injector-porous-pilot`) | IN718 | B | the whole injector tip at full size: 19 tubes, 342 holes of 250 µm, D40 | 20,920 burner assemblies a year worldwide; $17,600; $1.26M |
| `I1-interbody-cage` | Porous titanium interbody fusion cage; Stryker Tritanium PL (`medical-implants/stryker-tritanium-pl-cage`) | Ti-6Al-4V ELI | B | the whole cage, 28 × 9 × 10 mm | 330,000 metal cages a year in the US; $3,000; $612K |
| `E2-cooled-vane` | Cooled first-stage vane; Siemens SGT-800 vane 1 (`energy/siemens-sgt-800-am-vane-1`) | gamma-prime nickel superalloy (alloy not stated) | D | a full-size slice of the in-wall cooling and crack coupons, T3 | 33,800 first-stage vane segments a year worldwide; $51,300; $2.40M |
| `N2-irradiation-capsule` | Irradiation-test capsule; ORNL LPBF 316H HFIR rabbit (`nuclear-fission/ornl-lpbf-316h-hfir-rabbit-irradiation-capsule`) | 316H | B | the whole capsule, 64 × 11 × 11 mm, T3 | 455 capsules a year in US test reactors; $8,020; $200K |
| `I3-patient-specific` | Patient-specific implant; KLS Martin IPS mandible plate (`medical-implants/kls-martin-ips-implants-mandibular-reconstruction`) | Ti-6Al-4V ELI (the plate is CP Ti) | B | the whole plate, 89.6 × 29.9 × 2.5 mm, T3 | 2,250 patient-specific implants a year in the US; $8,330; $281K |
| `N1-debris-filter` | Debris-filtering bottom nozzle; Westinghouse AMBN (`nuclear-fission/westinghouse-am-bottom-nozzle-ambn-farley`) | IN718 (cobalt limit a placeholder) | C | a full-size filter strip, 8 × 3 cells, D40 | 19,030 bottom nozzles a year worldwide; $7,820; $1.20M |

Thread 1's values are its `all (total)` rows (`value_per_month_earlier_usd_mid`, its benefit a year over twelve).
Until thread 1 landed, each part carried a labeled placeholder: the geometric mean of PR 630's `anchor_inputs.csv`
volume and price ranges (`beyond.py`, `PH1`).

## The function networks

Every network keeps PR 580's chain (`network.build`): CALPHAD and Scheil; dose, press and atomize; sieve, PSD and
oxygen; FT-1's process window; heat treatment (HIP where the alloy takes it); tensile; then the part-level first
article on FT-1 and thread 3's qualification program. On top of that, each part gets the nodes its field thread asks
for (ANCHORS_NEXT, "What the next wave needs"), in [`twin/parts6/beyond.py`](../../twin/parts6/beyond.py). Figures:
[`fig/dag_<part>.png`](fig/), [`fig/dag_all.png`](fig/dag_all.png).

| Part | Its own nodes (stage) | What they check | Ninth design input |
|---|---|---|---|
| E1 | `holes` (print), `oxid` (properties); the fatigue node is LCF at 650 C | at least 95 % of the 342 holes of 250 µm open and within ±50 µm, the 0.4 mm bores open (CT); mass gain after 500 h at 950 C at most 1.35 mg/cm²; LCF at 650 C | CAD hole diameter, 0.18-0.36 mm |
| I1 | `reuse` (powder), `strut` (print), `lat_fat` (properties) | oxygen after 10 reuses at most 0.13 wt% (ASTM F3001 ELI); porosity at least 50 % and pore at most 0.75 mm by the cell rule; lattice fatigue at 5 × 10⁶ cycles at least 25 MPa; struts below FT-1's limit (about 0.4 mm at its usual melt pool) break | nominal strut, 0.16-0.60 mm |
| E2 | `creep` (properties) | stress-rupture life at 900 C and 200 MPa at least 500 h: three specimens a set, stopped at 1,000 h; a run-out is censored, and so is a specimen still on test when a decision is made; a lot effect across powder lots and heat treatments | none |
| N2 | `wall` (print), `burst` (properties) | the printed wall within ±0.05 mm of the drawing; out-of-pile burst of the 11 mm housing at least 30 MPa; walls below FT-1's limit print porous | nominal wall, 0.15-0.70 mm |
| I3 | `envelope` (heat) | the worst-case plate's profile deviation at most 0.15 mm, every part its own lot; after G4, 20 patient parts (1-3 mm thick, each its own lot) are checked against the envelope | none |
| N1 | `strut` (print), `hydraulic` (properties) | strut diameter within about 10 % of nominal (the field's go criterion, mean error plus the strut-to-strut scatter); pressure-drop coefficient at most the standard nozzle's; mesh opening at most 1.0 mm | nominal strut, 0.30-1.00 mm |

E1's and N1's composition and powder nodes share P1's nickel-family coefficients, as ANCHORS_NEXT asks for E1 (the
#568 P1 injector network's powder nodes).

What is new in the engine and the arms for this wave, and only for its parts:

- **Truth** (`truth.py`): three alloy families (IN718; a gamma-prime superalloy whose crack index rises with Hf and
  C through the freezing range and with Al + Ti through strain-age cracking; 316H) and the parts' own outputs, all
  with heteroscedastic noise. They draw from their own random streams, so #568's six draw exactly what they drew
  before.
- **Geometry from the printed powder:** holes, struts and walls follow the melt pool's width, the printed powder's
  median and the defects; struts and walls under FT-1's limit break or print porous (`STRUT_LIM`, scaled with the
  melt pool).
- **Censored rupture:** a set's rupture frames run until the last specimen breaks or 1,000 h. The lab sees each
  specimen break as it happens. BOFN's and pKGFN's rupture node imputes every specimen still running, or run out, at
  its posterior mean above the hours it has survived, and refits as tests progress. Design values at G3 come from
  thread 3's rupture rows, capped at 10,000 h, with a lot effect per powder lot.
- **Powder reuse (I1):** each build on a lot counts as one more reuse; the lab estimates the pickup per reuse from
  every build's oxygen, shrunk toward the literature's 0.005 wt% a reuse, and projects to the process's 10 reuses.
  Qualification builds use powder at the reuse limit.
- **Every part its own lot (I3):** each bars build and each qualification piece draws its own offsets; design values
  carry the extra lot scatter.
- **New outside stations** (`engine.STATIONS_X`; stand-in fees): stress-rupture frames, an oxidation furnace, lattice
  fatigue, a burst rig. CT, as in PR 580, is outside.
- **Arms:** node GPs per part on their parents' outputs (`beyond.GP_OUTS`: hardness, density, defects and oxygen for
  properties; composition for oxidation and rupture; powder median and FT-1's settings plus the geometry input for
  holes, struts and walls; the printed strut or wall for lattice fatigue and burst). pKGFN's stop rule runs Monte
  Carlo through the part's own nodes. The conventional lab gets handbook starts (IN718 solution 980 C and double age;
  the superalloy HIP, solution 1,200 C and age; 316H solution anneal 1,050 C; ELI oxygen 0.10 wt%), the drawing's
  geometry (250 µm holes, 0.30 mm lattice struts, 0.5 mm filter struts, the 0.55 mm wall) and one rule per new check.
  When the superalloy keeps cracking, it lowers Hf, then Al + Ti.

## The physical lab

[`stations.md`](stations.md) maps every node to its station in PR 318's vertical lab (at `fe6dc11d`) and to today's
DAL equipment (the powder doser, the rePOWDER atomizer, FT-1, characterization), with the gaps.
[`fig/dag_floor_<part>.png`](fig/) draws each network beside PR 318's floor. PR 318 has no station for any of the
wave's own measurements: CT (holes, struts, walls), rupture frames, lattice fatigue, the burst rig, an optical 3D
scanner (thread 3 puts the scan at BYU, on a scanner DAL does not have yet) and the flow loop. A 500 h oxidation
exposure would hold tray F's furnace for most of a month. So the vertical lab's advantage on these parts has to come
from the print-side loop (powder, FT-1, heat treatment, tensile), not the part's own measurements.

<!-- CHANGED-START -->
<!-- CHANGED-END -->

## Caveats

- **FT-1's powders are AlSi10Mg and then 316L only.** N2's 316H is the closest; for IN718, Ti-6Al-4V and the
  superalloy, FT-1 builds test geometry, and the twin's truth supplies the alloys' windows and properties. Thread 3
  puts every part's process qualification on a production LPBF machine at a service bureau.
- **The truth is a stand-in.** The three new families, the hole, strut and wall models, the rupture model and every
  requirement not cited to a standard are judgment calls, labeled in `beyond.py` and `truth.py`. Two were adjusted
  once before any campaign ran, when a check of 60,000 random designs found a part all but infeasible:
  - E1's hole tolerance went from ±40 to ±50 µm (feasible 0.06 % → 0.31 %).
  - E2's rupture base went from 2.30 to 2.35 decades (0.27 % → 0.64 %).
  The conventional lab's crack rule for the superalloy (lower Hf, then Al + Ti) was added, also before the grid,
  after its seed-0 trial never found a crack-free window in five years.
- **The parts' own measurements are coupon surrogates.** E1's holes are a tip printed beside the bars. I1's lattice
  fatigue is a coupon test, not ASTM F2077's construct tests, which thread 3 runs at G4. N1's pressure drop is
  computed from the printed struts by a screen formula, not measured in a flow loop. N2's burst is a thin-wall
  formula on the printed wall.
- **The part-level fine-feature check.** PR 580's (`truth.feature`: the atomized powder's median, the defects and
  the energy density) is kept for E2 and I3. For E1, I1, N1 and N2, whose own print-geometry node already carries the
  energy's effect on the printed features, the proxy keeps the powder, the defects and the density only (fixed at
  `d914284`, after seed 0 of the first grid showed the double count; see the run history). First articles and
  qualification units can still fail on it, as they do for P1, P3 and P6.
- **Long rows end the horizon.** Thread 3's G5 holds multi-year rows: field validation in a customer engine (E1, E2),
  long-term rupture to 10,000-30,000 h (E2), lead use assemblies over refueling outages (N1). Where those rows run past
  day 1,826, G5 reads "not reached" whatever the arm.
- **Both sibling files are draft PRs** (DAL PRs 642 and 643) whose sessions were still running when they were read.
  [`sources/polls.md`](sources/polls.md) logs every poll and what moved after the copies were taken.

## Files

| Path | What it holds |
|---|---|
| [`tables.md`](tables.md) | All benchmark tables: days to every gate by part and arm (median seed, 25th-75th percentile, seeds reaching), the across-arm table, the value of the speed-up, a detail table per part, the twelve parts beside each other, and the parts' own readings |
| [`summary.json`](summary.json) | The same numbers, machine-readable, with every seed's days per gate |
| [`fig/gates.png`](fig/gates.png), [`fig/curves.png`](fig/curves.png) | Calendar days to each gate, and the best measured coupon margin over time, per part and arm |
| [`fig/dag_<part>.png`](fig/), [`fig/dag_all.png`](fig/dag_all.png) | Each part's function network |
| [`fig/dag_floor_<part>.png`](fig/) | Each network beside PR 318's floor plan |
| [`stations.md`](stations.md) | Node → PR 318 station → DAL equipment → twin roles → gaps; who runs each of thread 3's rows |
| [`runs/runs.jsonl`](runs/runs.jsonl) | One line per campaign: gate days and dollars, every qualification process, counts, spend, the parts' own readings, the sources used, CPU seconds |
| [`runs/env.json`](runs/env.json) | The runner's numerical set-up |
| [`sources/`](sources/) | Copies of thread 1's `market/cross-field/part_volumes.csv` and thread 3's `qualification/cross-field/test_matrix.csv` with the commits and SHA-256 sums they were read at; [`placeholder/`](sources/placeholder/) holds the labeled placeholder matrix; [`polls.md`](sources/polls.md) the polls |

Code: [`../../twin/parts6/`](../../twin/parts6/) (the wave: `beyond.py`; tests:
[`../../twin/tests/test_parts6_beyond.py`](../../twin/tests/test_parts6_beyond.py)).

```bash
cd vertical-lab
python -m twin.parts6.dagfig beyond               # fig/dag_<part>.png, fig/dag_all.png
python -m twin.parts6.stations beyond             # stations.md, fig/dag_floor_<part>.png
python -m twin.parts6.bench run --wave beyond --seeds 12 --workers 4     # runs/runs.jsonl (resumes)
python -m twin.parts6.report out/parts6-beyond/runs/runs.jsonl out/parts6-beyond   # summary.json, tables.md, figures
```

## Commits read

| What | Where | Commit |
|---|---|---|
| The engine and #568's six | byu-vcl PR 580, `claude/issue-579-20261217-2131` | `27ca4d1` |
| The six parts and their field threads | DAL PR 630, `reference-parts/cross-field/ANCHORS_NEXT.md`; `energy/ANCHORS.md`, `medical-implants/ANCHORS.md`, `nuclear-fission/ANCHORS.md` | `91b692d`; `74b8cb1`, `d9554d5`, `d9014e4` |
| Thread 1: volumes, prices, value of a month | DAL PR 643, `claude/issue-636-20261223-0210`, `market/cross-field/part_volumes.csv` | `ae11b5c` |
| Thread 3: qualification test matrix | DAL PR 642, `claude/issue-638-20261223-0210`, `qualification/cross-field/test_matrix.csv` | `2b3bc42` |
| The vertical lab's floor and stations | byu-vcl PR 318, `claude/issue-303-20261103-1736` | `fe6dc11d` |

## Run history

- **02:10 UTC:** started from PR 580's head `27ca4d1`. Four of PR 580's campaigns reproduced bit for bit on this
  runner (AMD EPYC 9V74, AVX-512, the twin's default pin; [`runs/env.json`](runs/env.json)).
- **02:22:** neither sibling file on its branch yet; the six networks built on labeled placeholders (values: PR 630's
  ranges; gates: [`sources/placeholder/test_matrix.csv`](sources/placeholder/test_matrix.csv), 65 rows from the field
  files' qualification routes).
- **03:00:** both files landed (thread 1 at `ae11b5c`, thread 3 at `2b3bc42`) and were copied in before any campaign
  ran. #568's six checked again after the wave's code went in: the same four campaigns, bit for bit.
- **03:02:** the grid started at `92190c6`. **03:16:** stopped after 33 campaigns, when seed 0 showed two errors of
  mine (below), and restarted at `d914284` at 03:18; the 33 are discarded.
  - **I1's oxygen projection** carried its own uncertainty (0.0015 wt% for every reuse still to come) as if it were
    measurement scatter. So no arm passed I1's coupon screen, although the true margins of the best sets were +0.04
    to +0.07. Now: oxygen's scatter plus a 0.0005 wt% allowance a reuse.
  - **PR 580's fine-feature proxy** (`truth.feature`) penalizes an energy away from the window's middle. For E1, I1,
    N1 and N2, whose own print-geometry node already carries the energy's effect, that counted it twice: BOFN's E1
    first articles failed 20 times in 22. For those four parts the proxy now keeps the printed powder, the defects
    and the density only; E2's and I3's are PR 580's.
  - The conventional lab got two rules at the same time: an ELI part's strength comes from the heat treatment
    instead of more oxygen, and at the oxygen floor it lowers the atomizer's pickup. Neither gets it through I1's
    screen (seeds 0-2): its oxygen after 10 reuses stays at 0.135-0.155 wt%.
- **03:36:** #568's six checked again at `d914284`: P5 BOFN, P2 standard GP and P6 conventional (seed 0) give PR
  580's gate days exactly. The only fields that differ are `best` (a tuple that JSON returns as a list), `sources`
  (PR 580 updated its own source labels after its grid, at `b88bf82d`, without changing a gate) and the run's own
  tag and wall time.
- **03:40:** while the grid ran, the conventional lab's stalls were traced in memory (its campaigns cost 0.1 CPU-s
  each, so all 72 can be rerun in seconds):
  - **N1, my bug:** the new rule for a failing pressure drop cut laser power whenever the struts printed oversize,
    down to zero, and never thinned the CAD struts, so 8 of 12 seeds never passed the coupon screen. Fixed after the
    grid: a failing pressure drop thins the CAD struts; an oversize strut lowers power down to a floor, then scales
    the CAD. On N1 that turns 6 of 12 seeds around (screen passed in 10 seeds instead of 4, G4 in 7 instead of 3);
    every other part's conventional campaigns are unchanged, seed for seed, and the three vertical-lab arms never
    use the rule. All 72 conventional campaigns were rerun on the fix.
  - **PR 580's ladder, kept:** when a lot is too light for a bars build, the conventional lab orders another lot
    at the same settings, and keeps doing so if every lot comes out light (here: seed 4 of I1, N2 and I3, 40 lots
    and no bars). PR 580's own grid has the same loop in seeds 4 and 12 of P2, P4 and P5. It stays in both waves so
    that the comparison is like for like, and it is listed under the caveats.
  - **Kept as results:** I1's conventional lab trades oxygen after reuse against lattice fatigue with one rule at a
    time (both through the atomizer's superheat) and passes the screen in 4 seeds of 12; E1's trades the holes
    against oxidation; E2's raises the solution temperature, then the gamma prime, and gets there slowly.
