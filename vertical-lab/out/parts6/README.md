# Discovery to qualification, one part at a time: six function networks on the twin (round 6)

byu-vcl issue 579, thread 5 of 5 of [DAL issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568).
**Every number here is simulated.** For each of six metal AM anchor parts there is a function network in FLAIME's
style:

composition → powder → print on FT-1 → heat treatment → properties → part-level tests and qualification gates.

Simulated campaigns run each network on the twin's round 6 engine (PR 427). Four arms compete: pKGFN, BOFN and a
standard GP in the vertical lab, against the conventional lab. Each arm runs 24 seeds per part over a five-year
horizon, with no stopping rule. Thread 3's test matrix sets the qualification gates and thread 1's volumes and
prices set the value of time. Both are read from DAL at the commits in [`sources/sources.json`](sources/sources.json).

**This is the rerun with thread 3's property checks and lot counts** (DAL PR 629, `CONSISTENCY.md` C5 and C6): P6 is
checked on tensile alone, P5 against the aluminum part it replaces, P1's hot yield at 538 C, and P3's hot yield at
650 and 870 C with fatigue at temperature and 10 powder lots. [What changed and why](#the-rerun-with-thread-3s-property-checks);
the run reported at `4cd5c94` is in [`before-4cd5c94/`](before-4cd5c94/), and [`compare.md`](compare.md) sets the two
side by side.

<!-- RESULTS-START -->
## Results

576 campaigns at commits d5df270 (seeds 0-11) and 6538869 (seeds 12-23), which share the same simulation code: four arms × 24 seeds × six parts, 1,826 days each. A cell is the median seed in bold, then the 25th-75th percentile across seeds and how many seeds reached the gate. Full tables, including every gate for every part: [`tables.md`](tables.md).

**Findings (simulated; median seed, 24 seeds a cell):**

- **The vertical lab qualifies every part; the conventional lab often does not.** pKGFN reached G4 (part qualified)
  in all 144 part-seeds within five years, BOFN in 136 and the standard GP in 138. The conventional lab managed 102 of
  144. Its median seed misses G4 for the P3 fuel nozzle and the P6 horn, and reaches P1 only on day 1,502.
- **P1, P3 and P6 are where the network pays.** On these parts, candidates that pass the coupon screen often fail
  later. In the vertical lab a campaign averages 0.8 to 4.3 failed first articles (pKGFN 1.4 to 1.8), and in the
  conventional lab P6's candidates fail the design values about twice per campaign. pKGFN is the fastest arm on P1
  (797 days) and P6 (505), the standard GP on P3 (949). The conventional lab qualifies these parts in only 14, 11
  and 11 of 24 seeds.
- **On the three Ti-6Al-4V parts the conventional lab is close.** Its handbook start passes the coupon screen first
  (day 227, against 271-290 for the vertical lab's arms). Its qualification then runs slower, with sign-offs at
  Friday meetings and a manually run atomizer for the qualification lots, so it qualifies 3-6 months after the best
  arm (P2 716 against 538, P4 582 against 497, P5 562 against 472).
- **Thread 3's program is most of the calendar.** In the vertical lab, discovery to the coupon screen takes about
  255-340 days. The first article and thread 3's rows then take another 200-790 days to G4, longest for P3, whose
  program costs $2.9M-$24M.
- **What it is worth.** Reaching G4 sooner than the conventional lab is worth at least $29M in total, summed over
  the six parts for each vertical-lab arm at thread 1's value of a month earlier. Most of it is P1 and P3. It is a
  lower bound, because the conventional lab misses the horizon on P3 and P6.
- **No single optimizer wins every part.** pKGFN is fastest on P1 and P6, BOFN on P2, P4 and P5, and the standard GP
  on P3. On P1, P3, P4 and P5 the three medians sit inside each other's 25th-75th percentile bands. The clear gaps
  are P6, where pKGFN leads (505 days against 579-627), and P2, where BOFN does (538 against 592-608). pKGFN is the
  only arm that qualified every part in every seed. The pKGFN here is a cost-aware stand-in, not the full partial knowledge gradient (see
  Caveats).
- **P5's approval (G5) is often out of reach.** Thread 3 ends the bracket's program with an in-service evaluation,
  so only 16 to 20 of 24 seeds per arm are approved within five years. Read P5 at G4.

### Benchmark: days to G4 (part qualified) by part and arm

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| P1-injector | **797** (696-1,104; 24/24) | **833** (713-1,185; 22/24) | **870** (717-1,223; 21/24) | **1,502** (1,148-not reached; 14/24) |
| P2-tank | **608** (517-738; 24/24) | **538** (496-588; 24/24) | **592** (512-639; 24/24) | **716** (623-960; 22/24) |
| P3-fuelnozzle | **1,070** (808-1,400; 24/24) | **1,070** (720-not reached; 18/24) | **949** (766-1,225; 21/24) | **not reached** (1,594-not reached; 11/24) |
| P4-pylonbracket | **520** (482-600; 24/24) | **497** (445-608; 24/24) | **560** (492-632; 24/24) | **582** (537-642; 22/24) |
| P5-kickbracket | **520** (440-610; 24/24) | **472** (435-551; 24/24) | **511** (441-554; 24/24) | **562** (522-669; 22/24) |
| P6-horn | **505** (474-571; 24/24) | **627** (517-725; 24/24) | **579** (511-702; 24/24) | **not reached** (1,522-not reached; 11/24) |

### Benchmark: days to G5 (approved for flight or service) by part and arm

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| P1-injector | **866** (734-1,145; 24/24) | **894** (751-1,231; 22/24) | **915** (757-1,272; 21/24) | **1,543** (1,190-not reached; 14/24) |
| P2-tank | **667** (557-783; 24/24) | **577** (541-647; 24/24) | **642** (560-703; 24/24) | **792** (656-1,030; 22/24) |
| P3-fuelnozzle | **1,172** (893-1,470; 22/24) | **1,168** (791-not reached; 18/24) | **1,056** (840-1,356; 20/24) | **not reached** (1,663-not reached; 9/24) |
| P4-pylonbracket | **563** (519-652; 24/24) | **541** (485-653; 24/24) | **614** (526-673; 24/24) | **634** (572-715; 22/24) |
| P5-kickbracket | **1,310** (992-not reached; 18/24) | **1,247** (1,000-1,570; 20/24) | **1,249** (985-1,755; 19/24) | **1,417** (1,057-not reached; 16/24) |
| P6-horn | **527** (491-603; 24/24) | **656** (535-741; 24/24) | **594** (524-717; 24/24) | **not reached** (1,542-not reached; 10/24) |

### Benchmark across arms: the median part at every gate

Each cell is the median over the six parts of each part's median-seed days, with a part whose median seed misses the horizon counted as later than every other (so a row never goes backward), then how many parts' median seeds reached the gate.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 119 (6/6) | 272 (6/6) | 368 (6/6) | 386 (6/6) | 487 (6/6) | 538 (6/6) | 564 (6/6) | 766 (6/6) |
| BOFN (vertical lab) | 135 (6/6) | 271 (6/6) | 368 (6/6) | 396 (6/6) | 496 (6/6) | 513 (6/6) | 583 (6/6) | 775 (6/6) |
| standard GP (vertical lab) | 153 (6/6) | 290 (6/6) | 369 (6/6) | 394 (6/6) | 502 (6/6) | 529 (6/6) | 586 (6/6) | 779 (6/6) |
| conventional lab | 184 (6/6) | 300 (6/6) | 517 (6/6) | 676 (6/6) | 821 (6/6) | 864 (5/6) | 1,109 (4/6) | 1,480 (4/6) |

### What the speed is worth

Speed-up: the conventional lab's median days over the arm's, geometric mean over the parts where both reached the gate. Value: months earlier than the conventional lab at the median seed times the part's value per month, summed over parts; where the conventional lab's median seed misses the horizon the months are counted to day 1,826 only (a lower bound, marked >=).

| Arm | seeds reaching G4 | seeds reaching G5 | speed-up to G4 | speed-up to G5 | value of reaching G4 sooner | value of reaching G5 sooner | spend to G5 (median part) | qualification programs, all five years (median part) |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 144/144 | 136/144 | 1.28x (n=4) | 1.27x (n=4) | >= $29.0M | >= $28.2M | $1,118k | $542k |
| BOFN (vertical lab) | 136/144 | 132/144 | 1.35x (n=4) | 1.33x (n=4) | >= $29.3M | >= $29.1M | $900k | $465k |
| standard GP (vertical lab) | 138/144 | 132/144 | 1.24x (n=4) | 1.25x (n=4) | >= $29.2M | >= $29.8M | $1,034k | $483k |
| conventional lab | 102/144 | 93/144 | - | - | - | - | $539k | $477k |

![Calendar days to each gate](fig/gates.png)

![Best measured coupon margin over time](fig/curves.png)

**Animation:** one campaign moving through the stations (the P6 horn under pKGFN at seed 5, one of the two middle seeds at G5 (day 528 against a 24-seed median of 527), 26 s, in a [draft release](https://github.com/vertical-cloud-lab/byu-vcl/releases/tag/untagged-7d24e830b4c7d5d1f62e), visible to people with write access). Frames are not kept in git.

<!-- RESULTS-END -->

## The rerun with thread 3's property checks

DAL PR 629's consistency check (`market/synthesis/CONSISTENCY.md`, C5 and C6) found that for P1, P3, P5 and P6 the
twin checked properties that thread 3's matrix does not test, or at other temperatures or against another baseline,
and that it made 5 powder lots for P3 where thread 3 asks for 10. This rerun changes only those inputs. Everything
else is as in the run at `4cd5c94`: thread 1 at `8d87766`, thread 3 at `a92010e`, the round 6 engine, the 1,826-day
horizon, no stopping rule, heteroscedastic noise and common random numbers across arms. The run at `4cd5c94` is kept
in [`before-4cd5c94/`](before-4cd5c94/), and [`compare.md`](compare.md) sets the two side by side.

| Part | Thread 3's rows | Checked before (`4cd5c94`) | Checked now |
|---|---|---|---|
| P6-horn | P6-M02 tensile against ASTM F3318 (12 specimens), M03 density, M04 chemistry; vibration is the part-level P6-T06 | yield, elongation, fatigue 70 MPa, thermal conductivity 130 W/m-K | yield 180 MPa and elongation 6 % (F3318 stand-ins, as before), density and defects. No fatigue lab or laser flash is booked for a bars set any more |
| P5-kickbracket | P5-M02 tensile "against the aluminum part's design values" (30), P5-M03 fatigue equivalence: mean and R90 life above 80 % of the baseline's (30) | Ti-6Al-4V's ASTM F2924 minima: yield 825 MPa, elongation 10 %; fatigue 500 MPa | a wrought 7075-T6 bracket as the baseline (**a labeled stand-in: the original bracket's alloy is not public**). Yield 476 MPa and elongation 8 % (the 7075-T6 sheet minima usually quoted for AMS-QQ-A-250/12 at 0.040-0.125 in; not checked against the specification's table). Fatigue: life above 80 % of the baseline's at the same stress is strength above 0.8^0.09 = 0.980 of the baseline's at the same life, for a Basquin slope of 0.09 shared by both (stand-in). With the baseline's 10^7-cycle strength at 160 MPa (stand-in, about the R.R. Moore value usually quoted for 7075-T6) and a 5 % scatter, the bracket passes when its mean is at or above 156.8 MPa **and** its 10th percentile (mean less 1.2816 sd, the R90 strength) is at or above 146.8 MPa. Every other check keeps the twin's rule, mean less one sd |
| P1-injector | P1-M04 hot tensile at 538 C (20) | yield at 650 C, 240 MPa | yield at 538 C, 240 MPa. The truth's hot yield is 0.645 of room temperature's, about 4 % above the 0.62 it used at 650 C (IN625's yield changes little between the two; a stand-in) |
| P3-fuelnozzle | P3-M01 10 powder heats; P3-M03 hot tensile at about 650 and 870 C (40); P3-M05 high-cycle fatigue at temperature (48) | 5 lots (capped); yield at 760 C, 300 MPa; fatigue at room temperature, 300 MPa | 10 lots for G1 (the cap in `sources_map.apply_gates` goes from 5 to 10). Yield at 870 C and at 650 C, each against the same 300 MPa (the tip's design stress, kept), with the truth at 0.36 and 0.42 of room temperature's yield where it used 0.40 at 760 C (the trend of wrought cobalt alloys: a few percent stronger at 650 C, about a tenth weaker at 870 C; stand-ins). Fatigue at 650 C, the lower of thread 3's two temperatures, where the tip's body carries its vibratory load: 0.90 of the room-temperature strength (stand-in), against the same 300 MPa. A bars set now gets two hot tensile tests |

P2 and P4 do not change. Thread 3's G3 rows that are days and dollars only (fracture, crack growth, creep, oxidation,
hydrogen and LOX compatibility) stay that way.

**What the changes do to each part's feasible region** (the truth's network margin over 60,000 random designs, 24
seeds; `twin/parts6/truth.py`):

| Part | Best true margin, median seed (before → now) | Share of designs that pass (before → now) | What binds at the best design now |
|---|---|---|---|
| P6-horn | 0.181 → 0.257 | 1.7 % → 2.2 % | yield (18 seeds), defects (6) |
| P5-kickbracket | 0.089 → 0.21 | 9.2 % → 18 % | density (all) |
| P1-injector | 0.21 → 0.21 | unchanged | density (all) |
| P3-fuelnozzle | 0.21 → 0.106 | 6.5 % → 1.7 % | yield at 870 C (12 seeds), fatigue at 650 C (12) |

P3 is the one part that gets clearly harder. The direction follows from holding the part's minima while testing the
material where it is weaker (870 C, and fatigue at temperature). The size rests on two stand-in factors, 0.9 for the
870 C yield against 760 C's and 0.90 for fatigue at 650 C.

**Reproducibility.** The twin pins its numerical set-up (`twin/repro.py`: one BLAS thread, AVX-512 kernels). On this
rerun's runner (Xeon 6975P-C, AVX-512), the unchanged parts P2 and P4 reproduce `4cd5c94`'s campaigns bit for bit on
every arm ([`compare.md`](compare.md) counts them), so the differences on P1, P3, P5 and P6 come from the input change
and not from the machine. DAL PR 629's quick check ran on another machine, where 9 or 10 of 12 optimizer campaigns
matched `4cd5c94`'s log. Its conventional-lab rows were exact, and the conventional lab is exact here too.

## Files

| Path | What it holds |
|---|---|
| [`tables.md`](tables.md) | All benchmark tables: days to every gate by part and arm (median seed and the 25th-75th percentile band), the across-arm table, the value of the speed-up, and a detail table per part |
| [`summary.json`](summary.json) | The same numbers, machine-readable, with every seed's days per gate |
| [`fig/gates.png`](fig/gates.png) | Calendar days to each gate, per part and arm |
| [`fig/curves.png`](fig/curves.png) | Best measured coupon margin over time, per part and arm |
| [`fig/dag_<part>.png`](fig/), [`fig/dag_all.png`](fig/dag_all.png) | Each part's function network in FLAIME's style (stage panels, node numbers, `d=in→out`, cost tags, design inputs from below, the objective) |
| [`fig/dag_floor_<part>.png`](fig/) | The network beside PR 318's floor plan, each station marked with the node numbers it serves |
| [`stations.md`](stations.md) | Node → vertical lab station (PR 318) → DAL equipment today → twin roles → gaps; and who runs each of thread 3's rows |
| [`runs/runs.jsonl`](runs/runs.jsonl) | One line per campaign: gate days and dollars, every qualification process's gates, counts, spend, the sources used, CPU seconds |
| [`sources/`](sources/) | Copies of thread 1's `market/part_volumes.csv` and thread 3's `qualification/test_matrix.csv`, and the commits they were read at |
| [`compare.md`](compare.md) | Before (`4cd5c94`) and after this rerun: G4 and G5 by part and arm, pKGFN against BOFN and the standard GP seed by seed, the across-arm tables, the value of the speed-up, every gate of the parts that changed, and which campaigns reproduced bit for bit |
| [`why_conventional_p6.md`](why_conventional_p6.md) | The conventional lab's 24 P6 campaigns traced under both sets of checks: why its print window comes late, and why its design-value failures rise when the screen checks less (`python -m twin.parts6.why_conv`) |
| [`why_conventional_p3.md`](why_conventional_p3.md) | The conventional lab's 24 P3 campaigns with the truth as at `4cd5c94` and as now, and every laser setting at its starting composition: why it no longer passes the coupon screen |
| [`before-4cd5c94/`](before-4cd5c94/) | The benchmark as reported at `4cd5c94` (runs, tables, figures), before thread 3's property checks; superseded |
| [`placeholder/`](placeholder/) | The first benchmark, run on labeled placeholders and stopped after two seeds when both sibling files landed early; superseded |

Code: [`../../twin/parts6/`](../../twin/parts6/).

```bash
cd vertical-lab
python -m twin.parts6.dagfig                      # fig/dag_<part>.png, fig/dag_all.png
python -m twin.parts6.stations                    # stations.md, fig/dag_floor_<part>.png
python -m twin.parts6.bench run --days 1826 --seeds 24 --workers 4    # runs/runs.jsonl (resumes; about 3.5 h on 4 vCPUs)
python -m twin.parts6.report                      # summary.json, tables.md, fig/gates.png, fig/curves.png
python -m twin.parts6.compare                     # compare.md: before-4cd5c94/runs.jsonl against runs/runs.jsonl
python -m twin.parts6.why_conv                    # why_conventional_p6.md, why_conventional_p3.md (about a minute: the conventional arm only)
python -m twin.parts6.anim P6-horn pkgfn <seed> out.mp4   # the campaign video (not kept in git)
```

## The six parts

| ID | Part (reference-parts folder) | Material | What FT-1 prints |
|---|---|---|---|
| P1-injector | NASA MSFC 1.2K LOX/GH2 shear-coax injector PC020 | IN625 | face core 36 mm, D40 plate (PRINT_FIRST #5) |
| P2-tank | SDL / Velo3D half-ESPA propellant tank | Ti-6Al-4V | wall and vane coupon, T3 plate (#6) |
| P3-fuelnozzle | GE LEAP fuel nozzle tip | CoCr | proxy: the Delavan AM nozzle tip's exit end (34 × 34 × 15 mm, D40) |
| P4-pylonbracket | A350 XWB pylon bracket (Arconic) | Ti-6Al-4V | 0.292× scale on D40 |
| P5-kickbracket | F-22 cockpit kick-panel bracket | Ti-6Al-4V (the original is aluminum) | whole part at 0.6×, T3 plate (#10) |
| P6-horn | PolarCube 118.75 GHz corrugated feed horn | AlSi10Mg | aperture end, D40 plate (#1) |

**Alternates: none swapped in.** The task offered three alternates. Thread 1's and thread 3's files are both built
around the six above, and the data argue for keeping each one:

- **P6 horn, not the Trident II D5 backshell.** The horn is reference-parts grade B and PRINT_FIRST #1, with a sourced
  RF result (NIST CROMMA 20.32 dB ±0.5 dB). It is also the cheapest part in thread 3's matrix to qualify (75-292 days,
  $48k-$229k), and BYU can run 7 of its 17 rows itself. The backshell is grade C.
- **P2 tank, not the Bradford Comet bracket.** SDL's published test campaign (proof, burst, cycles, GEVS vibration) is
  what thread 3's P2 rows now follow. The bracket has far less public test data.
- **P3 LEAP tip, not the GE90-94B T25 housing.** Its volumes are sourced (thread 1: about 42,000 tips a year, the
  largest value of a month in the set). Two weaknesses are recorded and not hidden: CoCr is not confirmed, and the
  geometry FT-1 prints is the Delavan tip's exit end as a proxy (the repo never calls it a LEAP stand-in).

## The function network (one per part)

Each network has 8 to 11 nodes in six stages (`twin/parts6/network.py`), drawn in FLAIME's style
(`benchmarks/partial_kgfn/dag.py` and its `bofn_dag.png`, `pkgfn_dag.png` and `expanded_dag.png` on DAL main at
bcba5e0):

| Stage | Nodes | Design inputs (from below) | Outputs passed on |
|---|---|---|---|
| Composition | 0 CALPHAD and Scheil | three composition variables | freezing range, crack index |
| Powder | 1 dose, press, atomize; 2 sieve, PSD, oxygen | atomizer superheat | yield, D50, usable fraction, oxygen |
| Print (FT-1) | 3 FT-1 process window | laser power, speed, hatch (FT-1's screen: 150-360 W, 0.6-2.5 m/s, 60-140 µm) | density, defects |
| Heat treatment | 4 heat treat (HIP where the alloy needs it) | heat-treatment temperature | hardness, pore closure |
| Properties | 5 tensile, then 6 fatigue, 7 cryogenic tensile, 8 thermal, as each part needs | | each property's margin |
| Part | first article on FT-1; qualification (thread 3's G1-G5) | | gates |

The objective is the part's value: qualifying sooner, worth thread 1's "value of a month earlier".

## The campaign engine

**Taken unchanged from round 6 (`twin.round6.Facility6`, PR 427 at a9e1c1a):**

- stations, and the routes for each role;
- the facility window: ready between day 60 and day 100, drawn per seed;
- used equipment from the market survey;
- the atomizer: at most 8 runs a week by people, then 24/7 once the robots' cell is integrated;
- crucible pools, faults, and the ramp-up learning curve;
- booking each step with its helpers.

Steps are routed the way round 4's campaigns route them (`Campaign4._route`).

**Never wait for metal.** The vertical lab runs round 6's `parallel` plan: DAL's and BYU's own equipment from day 0,
then the in-house stations as they come online. The conventional lab runs `external` with
`lab="conventional"` (round 6c). An atomizer lot runs until it holds the powder asked for (at most 12 runs), so no
step waits for a delivery.

**Added for the parts (`twin/parts6/engine.py`):**

- FT-1 as a station: one machine, a person starts each build on a working day, online from day 40 (PR 294's late
  January coupons).
- The outside services PR 318 has no station for: HIP, fatigue, 77 K tensile, laser flash, CT, and the part's rigs.
- A truth per alloy family (`truth.py`) with heteroscedastic measurement noise.
- The qualification program below.

Each campaign runs one part on its own copy of the facility; parts do not compete for stations.

**Gates.** The discovery milestones are:

- **D1 print window:** FT-1 coupons at the density minimum with no cracks.
- **D2 coupon screen:** three bars, every checked property's mean less one standard deviation at or above its
  minimum. The checks follow thread 3's G3 rows (`network.checks`); P5's fatigue uses thread 3's equivalence rule
  instead, its mean and its R90 strength against the aluminum baseline's.
- **D3 first article on FT-1:** thread 3's first part-level inspection and first functional test, at their low case.

Then thread 3's five gates run as a program on the frozen process. Every row of `qualification/test_matrix.csv` for
the part starts at a person's sign-off and runs by a forward pass over `depends_on`:

| Gate | Name | What the twin does |
|---|---|---|
| G1 | Feedstock accepted | waits for the matrix's powder lots, which the twin's atomizer makes at FT-1 scale |
| G2 | Process locked | the matrix's rows, as days and dollars |
| G3 | Design values in hand | checks the design values against the truth: n specimens a property (the matrix's tensile count), mean less one sd |
| G4 | Part qualified | checks the qualification unit against the truth |
| G5 | Approved for flight or service | the matrix's rows, as days and dollars |

A row's days and dollars sit between its low and high at one pace per seed. The pace is the same across arms, so arms
are compared on common random numbers. A failure at G3 or G4 sends the next screened candidate to its first article.

Sign-off times differ by lab: the next working day at 10:00 in the vertical lab, and the Friday 13:00 meeting in the
conventional lab. Gates D1 and D2 count the first time they are reached. D3 and G1-G5 come from the one process that
got furthest, so a ladder never mixes a failed process with the one that replaced it. The first-reached times are
kept too (`gates_first_d`).

**Arms** (`twin/parts6/policies.py`):

- **pKGFN:** a cost-aware take on partial evaluation of the network. It is not the full knowledge gradient of DAL's
  `partial_kgfn`, which needs far more compute than 576 five-year campaigns allow. GPs model each node, and the policy
  chooses among:
  - a coupon window on an existing lot, when P(print ok) is uncertain;
  - bars on a lot;
  - a new lot with its plan.

  Each choice is ranked by network expected improvement per dollar, counting an hour as $25. After a bars set's
  tensile result, it may stop the set when the downstream GPs give the rest at most a 1 % chance of passing.
- **BOFN:** expected improvement of the network output by Monte Carlo through the node GPs; full evaluations only.
- **Standard GP:** one GP on the end-to-end margin, with expected improvement.
- **Conventional lab:** a handbook start, a 3 × 3 FT-1 window, then bars, then rule-based corrections. One thing is in
  flight at a time, and decisions are made at the 13:00 review on working days.

## Values (thread 1)

`value_per_month_earlier_usd_mid` from the part's `all (total)` row of thread 1's `market/part_volumes.csv`: its
benefit a year over twelve, the middle case. "Value of reaching a gate sooner" is the months earlier than the
conventional lab at the median seed times that value. Where the conventional lab's median seed misses the horizon,
the months are counted to the horizon only, so the figure is a lower bound (marked >=). Thread 1 counts a part's
market family where the exact part is too small to count, and says so in `unit_counted`.

## Caveats

- **FT-1's powders are AlSi10Mg and then 316L only.** For P1-P5 (IN625, Ti-6Al-4V, CoCr) the twin prints on FT-1 as a
  stand-in. Those builds only test geometry; the alloys' process windows and properties come from the twin's truth,
  not from FT-1. Thread 3 places P1-P5's process qualification and qualification units on a production LPBF machine at
  a service bureau, and the twin uses those rows' days and dollars.
- **Lab-scale lots.** The twin makes G1's qualification lots on its rePOWDER-class atomizer at FT-1 scale. A
  production qualification of P1-P5 would need kilogram lots from a commercial atomizer, which is not modeled.
- **The truth is a stand-in.** Each family's process window, defects, heat-treatment response and properties are
  smooth functions calibrated by judgment (`truth.py`); the requirements cite the standards where one exists and are
  labeled stand-ins otherwise.
- **Ti-6Al-4V was recalibrated once.** In the first version, Ti-6Al-4V could barely meet ASTM F2924's 10 % elongation
  and the 500 MPa fatigue stand-in at once: only 0.02 % of designs passed thread 3's design-value gate, at best
  +0.5 %. HIPed AM Ti-6Al-4V routinely meets F2924's 10 %, so the elongation base went from 6 % to 7 % and the fatigue
  ratio from 0.55 to 0.58, and 6 % of designs now pass. The placeholder runs in `placeholder/` used the first
  version.
- **The 319 alloy.** P6's tie to aluminum for space is DAL issue 279, but issue 279 has nothing on the 319 alloy; that
  work is DAL issue 480 and PR 481.
- **P4 and P5:** Arconic calls the A350 bracket non-load-bearing, and no tests or volumes were recorded in the
  reference-parts repo. The F-22 bracket's Ti-6Al-4V is an assumption; the original is aluminum.
- **P5's aluminum baseline is a stand-in.** Thread 3 checks the titanium bracket against the aluminum part it
  replaces, and that part's alloy is not public. The twin uses wrought 7075-T6, a common and corrosion-prone bracket
  alloy, with sheet minima that were not checked against the specification's table. A 2024-T3 baseline would put the
  elongation floor near 15 %, above most AM Ti-6Al-4V, and would make P5 much harder rather than easier.
- **P1's and P3's hot properties are stand-ins.** The temperature factors (IN625 at 538 C; Co-28Cr-6Mo at 650 and
  870 C, and its fatigue at 650 C) follow each family's trend and are not fitted to data, and the minima are the
  twin's earlier stand-ins, held as the parts' design needs. P3's result rests most on them (see the table in
  [the rerun](#the-rerun-with-thread-3s-property-checks)).
- **Nothing in the twin checks the horn's fatigue strength now.** Thread 3 tests the horn in vibration at the part
  level (P6-T06). The twin judges G4 on the part's feature margin and on its tensile, density and defects margin, not
  on fatigue strength. Against the old 70 MPa stand-in, the conventional lab's candidates at design values now have a
  median true fatigue margin of -0.017 (+0.071 when the screen checked it;
  [trace](why_conventional_p6.md)). If P6-T06 is sensitive to fatigue strength, the twin is optimistic about P6's G4,
  at least for the conventional lab.
- **The conventional lab has no fatigue lever for cobalt-chrome.** Its rules answer a fatigue verdict by raising the
  heat treatment toward HIP on Ti-6Al-4V and IN625, and by re-windowing the laser on everything else. With fatigue at
  650 C binding at its starting composition, that leaves it re-windowing on P3 ([trace](why_conventional_p3.md)). A
  metallurgist would more likely add carbon or molybdenum for strength, so its P3 result (no seed qualifies) is partly
  the rulebook's. The rerun keeps the rules as they were.
- **The conventional lab stalls in two seeds on the Ti-6Al-4V parts.** In seeds 4 and 12 its lots come out below one
  bars plate (a usable fraction of 2-10 % at its starting superheat, at most 12 atomizer runs a lot). Its rules raise
  the superheat only after a coupon window, not after a short lot, so it makes lot after lot and never finishes a bars
  set. That is why it reaches 22 of 24 on P2, P4 and P5, at `4cd5c94` and here. The rerun keeps its rules as they
  were.
- **Spend** counts everything bought or booked to that day, discovery included. The arms keep exploring to the
  horizon (no stopping rule), so spend to a late gate includes the search that ran alongside the qualification.

## Commits read

| What | Where | Commit |
|---|---|---|
| Round 6 engine (this PR's base) | byu-vcl PR 427, `claude/twin-round6` | a9e1c1a |
| Vertical lab floor and stations (read only) | byu-vcl PR 318, `claude/issue-303-20261103-1736` | fe6dc11 |
| FLAIME DAG code and figures | DAL main, `benchmarks/partial_kgfn/` | bcba5e0 |
| FT-1 | DAL PR 294, `claude/desktop-lpbf-fast-track` | 169c14b |
| Reference parts (read only) | reference-parts repo | 561a5fa |
| Thread 1: `market/part_volumes.csv` | DAL PR 591, `claude/issue-570-20261217-2131` | see `sources/sources.json` |
| Thread 3: `qualification/test_matrix.csv` | DAL PR 590, `claude/retry-issue-572-20261217-2207` (supersedes PR 585) | see `sources/sources.json` |
| The consistency check that asked for this rerun (C5, C6) and its quick P6 check | DAL PR 629, `claude/issue-568-20261218-1747`, `market/synthesis/CONSISTENCY.md` and `twin_check/` | 08b03a4 |

## Run history

Both sibling files kept changing during this run, so the grid was rerun as they did. Each run's lines in
`runs/runs.jsonl` record the commits they used (`sources`) and the code commit (`tag`).

| When (UTC, Dec 17-18) | Thread 1 values | Thread 3 matrix | Campaigns | What became of it |
|---|---|---|---|---|
| 22:02-22:18 | placeholder | placeholder | 48 of 288 (two seeds) | stopped once both files had landed; kept in `placeholder/` |
| 22:29-23:15 | 3765d44 | 7706a9e (PR 590) | 143 of 288 | stopped: thread 3 had revised 55 rows and added 7; not kept |
| 23:16-00:51 | 8d87766 | a92010e (PR 590) | 288 (seeds 0-11) | first full benchmark (4.45 CPU-hours); both files were unchanged from 22:50 on, and both PRs were later marked ready at these commits |
| 01:03-02:23 | 8d87766 | a92010e (PR 590) | 288 more (seeds 12-23) | extends the same grid to 24 seeds; the simulation code is identical (between d5df270 and 6538869 only `anim.py` and the outputs changed); 8.45 CPU-hours for all 576 |
