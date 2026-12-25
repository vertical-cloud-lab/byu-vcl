# Discovery to qualification, one part at a time: six function networks on the twin (round 6)

byu-vcl issue 579, thread 5 of 5 of [DAL issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568).
**Every number here is simulated.** For each of six metal AM anchor parts there is a function network in FLAIME's
style:

composition → powder → print on FT-1 → heat treatment → properties → part-level tests and qualification gates.

Simulated campaigns run each network on the twin's round 6 engine (PR 427). Four arms compete: pKGFN, BOFN and a
standard GP in the vertical lab, against the conventional lab. Each arm runs 24 seeds per part over a five-year
horizon, with no stopping rule. Thread 3's test matrix sets the qualification gates and thread 1's volumes and
prices set the value of time. Both are read from DAL at the commits in [`sources/sources.json`](sources/sources.json).

**This is the benchmark on thread 3's final matrix and thread 1's final values.** Two reruns brought it here, both
asked for by DAL PR 629's consistency check (`market/synthesis/CONSISTENCY.md`):

- **P3 without the engine tests** (C10, C11 and C7). Thread 3's final matrix (`0270678`) leaves P3's engine-level
  tests (P3-T09) to the engine program, as it does P1's, so P3's 96 campaigns were rerun on it with the checks
  unchanged. Thread 1's final values (`1fa0c42`) change only P2's value of a month.
  [What changed](#the-p3-rerun-without-the-engine-tests); the benchmark before it is in
  [`before-394e5fa/`](before-394e5fa/), and [`compare.md`](compare.md) sets the two side by side.
- **Thread 3's property checks and lot counts** (C5 and C6): P6 checked on tensile alone, P5 against the aluminum part
  it replaces, P1's hot yield at 538 C, and P3's hot yield at 650 and 870 C with fatigue at temperature and 10 powder
  lots. [What changed](#the-rerun-with-thread-3s-property-checks); the run before it is in
  [`before-4cd5c94/`](before-4cd5c94/), and [`before-394e5fa/compare.md`](before-394e5fa/compare.md) sets the two
  side by side.

<!-- RESULTS-START -->
## Results

576 campaigns: four arms × 24 seeds × six parts, 1,826 days each. P3's 96 ran at b88bf82 on thread 3's final matrix (`0270678`). The other 480 are the run reported at `394e5fa`, on thread 3 at `a92010e`: P6 and P5 at 1ae4030, P1 at fd643d9, P2 and P4 at 56ce720. The simulation code is the same at all four commits. Thread 3's rows for those five parts are the same at both matrix commits as far as the twin reads them. A cell is the median seed in bold, then the 25th-75th percentile across seeds and how many seeds reached the gate. Full tables, including every gate for every part: [`tables.md`](tables.md). P3 before, in the control and after, campaign by campaign, and what moved the value of the speed-up: [`compare.md`](compare.md).

**Random search (issue 592)** adds 432 campaigns at 24 seeds, on thread 3's final matrix (`0270678`, which differs
from `a92010e` only in P3's rows): random search and Sobol in the vertical lab, and random search in the conventional
lab, each drawing new designs uniformly on the cube every arm searches, each draw a full evaluation, every slot filled
(twin/parts6/policies.py `RandomSearch`). Against it, seed by seed at G4: pKGFN, BOFN and the standard GP are clearly
sooner on P3 (by a median of 300-455 days) and P6 (735-755 days) and not clearly different on P1, P2, P4 and P5 (-26
to +103 days); random search's median seed qualifies five of the six parts (118 of 144 campaigns reach G4, against
133-139 for the three); Sobol is never clearly different from random search; and in the conventional lab the
metallurgist is sooner than random search on P1, P2, P4 and P5. The optimizers' rows are provisional: the twin's
acquisition search was weak (byu-vcl issue 591). The tables below and `tables.md` have every arm.

**Findings (simulated; median seed, 24 seeds a cell):**

- **Without the engine tests, every optimizer qualifies P3 sooner, and BOFN's median seed qualifies again.** pKGFN's
  median seed reaches G4 on day 1,168 instead of 1,265 and G5 on day 1,251 instead of 1,365, in 20 of 24 seeds
  instead of 17. The standard GP's reaches them on days 1,190 and 1,279 instead of 1,259 and 1,327, in 17 of 24 seeds
  as before. BOFN's median seed had missed both and now reaches them on days 1,185 and 1,287; 17 of its 24 seeds
  qualify instead of 11. The conventional lab's 24 campaigns are identical, since none of them passes G3 and so none
  reaches the row. The row cost $2M-$20M a program, so P3's spend to G5 falls to about a third at the median seed
  (pKGFN $12.5M → $3.8M, BOFN $10.0M → $3.8M, standard GP $10.0M → $3.5M).
- **Where a program's G4 verdict holds, the row's days come off exactly, as C10 expected.** On this runner none of
  the 96 campaigns differs from the control before its first G3 verdict. In all 30 whose first program passed G4
  both with and without the row, G4 came exactly the row's duration sooner at the seed's pace, 121-317 days (a
  median of 175 for pKGFN, 139 for BOFN and 160 for the standard GP), and G5 did too in all 29 that reached it in
  both. Taking the row off `394e5fa`'s campaigns with their verdicts held reproduces C10's estimate: 1,100 and 1,185
  days for pKGFN, 1,122 and 1,190 for the standard GP.
- **The G4 verdict is drawn again, both ways.** The twin draws the qualification unit's scatter from the measurement
  stream discovery also uses, so a G4 that comes sooner takes another draw. In 26 of the 72 optimizer campaigns the
  first G4 came out differently: 11 pass → fail, 12 fail → pass, and 3 now inside the horizon. BOFN gains on balance
  and its median seed now qualifies; the standard GP loses on balance and its medians move 68 and 48 days instead of
  C10's 137 ([details](#the-p3-rerun-without-the-engine-tests)).
- **The machine moved pKGFN's searches; the matrix did not.** This runner has no AVX-512, unlike `394e5fa`'s, so the
  twin's pinned kernels fall back to the libraries' own. On the old matrix, 22 of pKGFN's 24 campaigns part from
  `394e5fa`'s before their first G3 verdict, against 3 of BOFN's, 1 of the standard GP's and none of the
  conventional lab's. The policies read nothing the matrix changed. The machine alone moves pKGFN's medians to 1,226
  and 1,333 days (from 1,265 and 1,365), so of its 97 days at G4, 39 are the machine's and 58 the row's.
- **What it is worth.** Reaching G4 sooner than the conventional lab is worth at least $28.8M for pKGFN, $28.2M for
  BOFN and $26.5M for the standard GP, summed over the six parts, against $27.5M, $19.3M and $25.6M at `394e5fa`. P3
  adds $1.37M, $9.02M and $0.96M; for pKGFN, $550K of that is the machine's and $817K the row's. P2's lower value of
  a month (thread 1 at `1fa0c42`: $148,339 instead of $162,506, C11) takes $50K, $83K and $57K off, as C11 computed.
  At G5 the totals are $28.2M, $27.7M and $26.3M (from $26.6M, $20.2M and $25.7M). All are lower bounds, because the
  conventional lab misses the horizon on P3 and P6.
- **The vertical lab still qualifies more parts, sooner.** Over the six parts, pKGFN reaches G4 in 139 of 144
  part-seeds, the standard GP in 134, BOFN in 133 and the conventional lab in 86 (136, 134, 127 and 86 at `394e5fa`).
  On the four parts where the conventional lab's median seed qualifies, the vertical lab is 1.27-1.37 times faster to
  G4, as before; P3 is not one of them.
- **No optimizer is clearly ahead on any part.** Seed by seed on P3, the median of pKGFN's days to G4 less the
  standard GP's is -261, with a 90 % bootstrap interval of -435 to +26, and less BOFN's -54 (-291 to +104). On the
  control both were 0 days (-276 to +104 and -132 to +32): the row takes the same days off every arm at a seed, so
  the gap opens through the redrawn verdicts. The other parts' comparisons are as at `394e5fa`, where the nearest to
  a lead were BOFN ahead of pKGFN on P2 (48 days, -4 to +186) and pKGFN ahead of the standard GP on P4 (42 days, -63
  to +7). The pKGFN here is a cost-aware stand-in, not the full partial knowledge gradient (see Caveats).

**From the rerun before this one, with thread 3's property checks** (reported at `394e5fa`; [what
changed](#the-rerun-with-thread-3s-property-checks)):

- **Thread 3's checks sped up P5 and P6, left P1 where it was, and slowed P3 down a lot.** P2 and P4 did not
  change, and their campaigns repeat the run at `4cd5c94` bit for bit.
- **On P6 the full grid confirms DAL PR 629's quick check.** Every arm's coupon screen comes earlier (pKGFN day 277
  → 247, BOFN 307 → 254, standard GP 339 → 248, conventional lab 1,073 → 620). BOFN and the standard GP reach G5
  133 and 67 days sooner, and pKGFN only 17, so **pKGFN's lead on the horn is gone.** Seed by seed it led BOFN by 44
  days and the standard GP by 60, with 90 % bootstrap intervals clear of zero. It now leads them by 9 and 10 days,
  with intervals of -69 to +83 and -76 to +55. The conventional lab gets the horn approved in 6 of 24 seeds instead
  of 10, with 4 design-value failures per campaign instead of 2. The quick check (seeds 0-11, on another machine)
  had 69, 109 and about 0 days, 10 → 6 seeds and 2 → 4 failures.
- **P3 is the part the new checks make hard.** Its yield at 870 C and its fatigue at 650 C are now tested against
  the same minima, with stand-in factors of 0.36 and 0.90 of room temperature's. That shrinks the feasible region
  from 6.5 % of designs to 1.7 %. The vertical lab's coupon screen comes 57-168 days later. With the engine row
  still in, pKGFN's median seed qualified on day 1,265 instead of 1,070, and the standard GP's on day 1,259 instead
  of 949, each in 17 of 24 seeds (24 and 21 before). BOFN's median seed no longer qualified: 11 of 24 seeds did,
  against 18. Without the row they now qualify on days 1,168, 1,190 and 1,185 (above). The conventional lab passes
  the screen in only 10 of 24 seeds and qualifies none (11 before). Its rules answer a fatigue verdict on
  cobalt-chrome by re-windowing the laser, which cannot lift the alloy's strength ([why](why_conventional_p3.md)).
- **P5 gets easier and P1 barely moves.** With a 7075-T6 aluminum bracket (a stand-in) as the baseline instead of
  Ti-6Al-4V's F2924 minima, every arm qualifies the kick bracket sooner: 42-90 days sooner in the vertical lab and 23
  in the conventional lab. Checking yield at 538 C instead of 650 C leaves P1's medians where they were: 53 of its 96
  campaigns are identical, including every one of the standard GP's and the conventional lab's, and a few BOFN
  and pKGFN seeds move either way.
- **Why the conventional lab finds P6's print window so late** ([trace](why_conventional_p6.md)). It starts at the
  specification midpoint, Cu 1.75 wt%, whose hot-cracking index of 0.80 leaves no laser setting that prints. Its rules
  cut copper only after an elongation verdict. Defects verdicts are the most common, and they send it back to
  re-window the laser at the same composition. So about nine bars-set judgments pass before copper is down to
  0.35 wt%, where the window opens in 18 of 24 seeds. With fatigue and conductivity checked, each judgment waited for
  two outside labs: 52 days between judgments at the median, against 28 with tensile only. Hence day 658 against 441.
  The other parts start on compositions that print, so their D1 comes on day 164-204. **Its design-value failures
  rise with the lighter screen for two reasons.** The faster loop sends 103 candidates to design values instead of
  63. And the fatigue check, which tracks yield in the twin, had been turning weak candidates away: the true tensile
  margin is below zero in 99 of the 103 candidates now checked, against 54 of 63.
- **P5's approval (G5) is still often out of reach.** Thread 3 ends the bracket's program with an in-service
  evaluation, so only 17 to 20 of 24 seeds per arm are approved within five years. Read P5 at G4.

### Benchmark: days to G4 (part qualified) by part and arm

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | random search (vertical lab) | Sobol (vertical lab) | conventional lab | random search (conventional lab) |
|---|---|---|---|---|---|---|---|
| P1-injector | **797** (732-1,049; 23/24) | **832** (713-1,135; 21/24) | **870** (717-1,223; 21/24) | **909** (766-1,226; 22/24) | **799** (650-1,097; 22/24) | **1,502** (1,148-not reached; 14/24) | **not reached** (not reached; 4/24) |
| P2-tank | **608** (517-738; 24/24) | **538** (496-588; 24/24) | **592** (512-639; 24/24) | **598** (526-686; 24/24) | **626** (532-789; 24/24) | **716** (623-960; 22/24) | **1,540** (959-not reached; 14/24) |
| P3-fuelnozzle | **1,168** (744-1,427; 20/24) | **1,185** (833-not reached; 17/24) | **1,190** (963-not reached; 17/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 4/24) | **not reached** (not reached; 0/24) | **not reached** (not reached; 0/24) |
| P4-pylonbracket | **520** (482-600; 24/24) | **497** (445-608; 24/24) | **560** (492-632; 24/24) | **574** (493-686; 24/24) | **591** (495-768; 24/24) | **582** (537-642; 22/24) | **1,240** (808-not reached; 14/24) |
| P5-kickbracket | **430** (391-494; 24/24) | **429** (379-469; 24/24) | **455** (381-496; 24/24) | **408** (370-498; 24/24) | **436** (382-492; 24/24) | **539** (522-563; 22/24) | **663** (555-836; 24/24) |
| P6-horn | **492** (418-590; 24/24) | **508** (423-587; 23/24) | **508** (423-641; 24/24) | **1,290** (846-not reached; 18/24) | **1,407** (927-not reached; 16/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 2/24) |

### Benchmark: days to G5 (approved for flight or service) by part and arm

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | random search (vertical lab) | Sobol (vertical lab) | conventional lab | random search (conventional lab) |
|---|---|---|---|---|---|---|---|
| P1-injector | **866** (774-1,089; 23/24) | **894** (751-1,171; 21/24) | **915** (757-1,272; 21/24) | **946** (820-1,263; 22/24) | **848** (690-1,170; 21/24) | **1,543** (1,190-not reached; 14/24) | **not reached** (not reached; 4/24) |
| P2-tank | **667** (557-783; 24/24) | **577** (541-647; 24/24) | **642** (560-703; 24/24) | **667** (570-774; 24/24) | **700** (571-829; 24/24) | **792** (656-1,030; 22/24) | **1,578** (1,030-not reached; 14/24) |
| P3-fuelnozzle | **1,251** (840-1,551; 20/24) | **1,287** (936-not reached; 17/24) | **1,279** (1,039-not reached; 17/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 3/24) | **not reached** (not reached; 0/24) | **not reached** (not reached; 0/24) |
| P4-pylonbracket | **563** (519-652; 24/24) | **541** (485-653; 24/24) | **614** (526-673; 24/24) | **636** (531-742; 24/24) | **669** (534-810; 24/24) | **634** (572-715; 22/24) | **1,288** (895-not reached; 14/24) |
| P5-kickbracket | **1,159** (989-1,607; 19/24) | **1,154** (927-1,569; 20/24) | **1,185** (966-1,646; 20/24) | **1,112** (924-1,698; 19/24) | **1,164** (916-1,665; 20/24) | **1,326** (1,058-not reached; 17/24) | **1,398** (1,268-not reached; 17/24) |
| P6-horn | **510** (435-620; 24/24) | **522** (437-608; 23/24) | **527** (437-657; 24/24) | **1,319** (860-not reached; 18/24) | **1,429** (946-not reached; 16/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 2/24) |

### Benchmark across arms: the median part at every gate

Each cell is the median over the six parts of each part's median-seed days, with a part whose median seed misses the horizon counted as later than every other (so a row never goes backward), then how many parts' median seeds reached the gate.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 119 (6/6) | 264 (6/6) | 371 (6/6) | 389 (6/6) | 479 (6/6) | 520 (6/6) | 564 (6/6) | 766 (6/6) |
| BOFN (vertical lab) | 137 (6/6) | 264 (6/6) | 354 (6/6) | 375 (6/6) | 442 (6/6) | 473 (6/6) | 523 (6/6) | 736 (6/6) |
| standard GP (vertical lab) | 143 (6/6) | 273 (6/6) | 369 (6/6) | 389 (6/6) | 495 (6/6) | 529 (6/6) | 576 (6/6) | 779 (6/6) |
| random search (vertical lab) | 156 (6/6) | 298 (6/6) | 452 (6/6) | 477 (6/6) | 611 (6/6) | 640 (5/6) | 753 (5/6) | 1,029 (5/6) |
| Sobol (vertical lab) | 163 (6/6) | 283 (6/6) | 370 (5/6) | 394 (5/6) | 542 (5/6) | 579 (5/6) | 712 (5/6) | 1,006 (5/6) |
| conventional lab | 184 (6/6) | 395 (5/6) | 517 (5/6) | 666 (5/6) | 746 (5/6) | 864 (4/6) | 1,109 (4/6) | 1,435 (4/6) |
| random search (conventional lab) | 173 (6/6) | 857 (4/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) |

### Against random search, seed by seed

Each arm against random search in the same lab: the vertical lab's arms against random search there, the conventional lab's metallurgist against random search in the conventional lab. Seed s of every arm shares the seed's random numbers (the facility's ready day, the truth's draws), so the arms are paired by seed. A cell is the median over the seeds of the days random search took less the arm's (positive: the arm was sooner; a seed past the horizon counts at the horizon, so a difference with one is a bound), how many seeds the arm was sooner and later, and the two-sided sign test's p (ties dropped). Random search's own row is in the tables above. The model-based arms (pKGFN, BOFN, standard GP) are provisional: the twin's acquisition search was weak (byu-vcl issue 591).

#### Days to G4 (part qualified) against random search

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | Sobol (vertical lab) | conventional lab |
|---|---|---|---|---|---|
| P1-injector | **+103** (13 sooner, 11 later; p 0.84) | **+14** (13 sooner, 11 later; p 0.84) | **+74** (13 sooner, 11 later; p 0.84) | **+64** (15 sooner, 9 later; p 0.31) | **+63** (12 sooner, 2 later; p 0.013) |
| P2-tank | **-26** (11 sooner, 13 later; p 0.84) | **+66** (17 sooner, 7 later; p 0.064) | **+16** (13 sooner, 11 later; p 0.84) | **+17** (14 sooner, 10 later; p 0.54) | **+476** (19 sooner, 4 later; p 0.0026) |
| P3-fuelnozzle | **+455** (16 sooner, 4 later; p 0.012) | **+320** (15 sooner, 4 later; p 0.019) | **+302** (14 sooner, 4 later; p 0.031) | **+0** (3 sooner, 6 later; p 0.51) | **+0** (0 sooner, 0 later; p 1) |
| P4-pylonbracket | **+40** (15 sooner, 9 later; p 0.31) | **+60** (16 sooner, 7 later; p 0.093) | **+48** (15 sooner, 9 later; p 0.31) | **+19** (14 sooner, 10 later; p 0.54) | **+455** (19 sooner, 3 later; p 0.00086) |
| P5-kickbracket | **-6** (10 sooner, 14 later; p 0.54) | **+0** (12 sooner, 12 later; p 1) | **+0** (11 sooner, 11 later; p 1) | **-3** (10 sooner, 13 later; p 0.68) | **+102** (19 sooner, 5 later; p 0.0066) |
| P6-horn | **+755** (21 sooner, 3 later; p 0.00028) | **+736** (20 sooner, 4 later; p 0.0015) | **+735** (22 sooner, 2 later; p 3.6e-05) | **-32** (8 sooner, 13 later; p 0.38) | **+0** (6 sooner, 2 later; p 0.29) |
| parts where the arm was sooner or later than random search (p < 0.05) | sooner on 2, later on 0, no clear difference on 4 | sooner on 2, later on 0, no clear difference on 4 | sooner on 2, later on 0, no clear difference on 4 | sooner on 0, later on 0, no clear difference on 6 | sooner on 4, later on 0, no clear difference on 2 |

#### Days to G5 (approved for flight or service) against random search

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | Sobol (vertical lab) | conventional lab |
|---|---|---|---|---|---|
| P1-injector | **+103** (13 sooner, 11 later; p 0.84) | **+14** (13 sooner, 11 later; p 0.84) | **+74** (13 sooner, 11 later; p 0.84) | **+64** (15 sooner, 9 later; p 0.31) | **+63** (12 sooner, 2 later; p 0.013) |
| P2-tank | **-26** (11 sooner, 13 later; p 0.84) | **+66** (17 sooner, 7 later; p 0.064) | **+16** (13 sooner, 11 later; p 0.84) | **+17** (14 sooner, 10 later; p 0.54) | **+476** (19 sooner, 4 later; p 0.0026) |
| P3-fuelnozzle | **+392** (16 sooner, 4 later; p 0.012) | **+306** (15 sooner, 4 later; p 0.019) | **+261** (14 sooner, 4 later; p 0.031) | **+0** (2 sooner, 6 later; p 0.29) | **+0** (0 sooner, 0 later; p 1) |
| P4-pylonbracket | **+40** (15 sooner, 9 later; p 0.31) | **+59** (16 sooner, 7 later; p 0.093) | **+48** (15 sooner, 9 later; p 0.31) | **+19** (14 sooner, 10 later; p 0.54) | **+455** (19 sooner, 3 later; p 0.00086) |
| P5-kickbracket | **+0** (8 sooner, 11 later; p 0.65) | **+0** (10 sooner, 10 later; p 1) | **+0** (8 sooner, 10 later; p 0.81) | **+0** (9 sooner, 11 later; p 0.82) | **+34** (15 sooner, 3 later; p 0.0075) |
| P6-horn | **+755** (21 sooner, 3 later; p 0.00028) | **+736** (20 sooner, 4 later; p 0.0015) | **+735** (22 sooner, 2 later; p 3.6e-05) | **-26** (8 sooner, 13 later; p 0.38) | **+0** (6 sooner, 2 later; p 0.29) |
| parts where the arm was sooner or later than random search (p < 0.05) | sooner on 2, later on 0, no clear difference on 4 | sooner on 2, later on 0, no clear difference on 4 | sooner on 2, later on 0, no clear difference on 4 | sooner on 0, later on 0, no clear difference on 6 | sooner on 4, later on 0, no clear difference on 2 |

### What the speed is worth

Speed-up: the conventional lab's median days over the arm's, geometric mean over the parts where both reached the gate. Value: months earlier than the conventional lab at the median seed times the part's value per month, summed over parts; where the conventional lab's median seed misses the horizon the months are counted to day 1,826 only (a lower bound, marked >=).

| Arm | seeds reaching G4 | seeds reaching G5 | speed-up to G4 | speed-up to G5 | value of reaching G4 sooner | value of reaching G5 sooner | spend to G5 (median part) | qualification programs, all five years (median part) |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 139/144 | 134/144 | 1.33x (n=4) | 1.29x (n=4) | >= $28.8M | >= $28.2M | $1,046k | $542k |
| BOFN (vertical lab) | 133/144 | 129/144 | 1.37x (n=4) | 1.34x (n=4) | >= $28.2M | >= $27.7M | $843k | $465k |
| standard GP (vertical lab) | 134/144 | 130/144 | 1.27x (n=4) | 1.25x (n=4) | >= $26.5M | >= $26.3M | $1,008k | $483k |
| random search (vertical lab) | 118/144 | 113/144 | 1.28x (n=4) | 1.23x (n=4) | >= $15.7M | >= $17.3M | $967k | $493k |
| Sobol (vertical lab) | 114/144 | 108/144 | 1.27x (n=4) | 1.22x (n=4) | >= $16.9M | >= $17.7M | $1,155k | $306k |
| conventional lab | 86/144 | 81/144 | - | - | - | - | $366k | $257k |
| random search (conventional lab) | 58/144 | 51/144 | 0.56x (n=3) | 0.62x (n=3) | $-7.7M | $-6.6M | $459k | $90k |

![Calendar days to each gate](fig/gates.png)

![Best measured coupon margin over time](fig/curves.png)

**Animation:** one campaign moving through the stations, from the run at `4cd5c94` (the stations and the flow are the same in this rerun): the P6 horn under pKGFN at seed 5, one of the two middle seeds at G5 (day 528 against a 24-seed median of 527 then), 26 s, in a [draft release](https://github.com/vertical-cloud-lab/byu-vcl/releases/tag/untagged-7d24e830b4c7d5d1f62e), visible to people with write access. Frames are not kept in git.

<!-- RESULTS-END -->

## The P3 rerun without the engine tests

DAL PR 629's consistency check (`market/synthesis/CONSISTENCY.md`, C10) found that thread 3 dropped P3's engine row
after this benchmark had read the matrix. Thread 3's final matrix (`0270678`, PR 590; the file last changed at
`155a475`) leaves P3-T09's engine-level tests to the engine program, as it already did for P1. Those are the 150-hour
endurance test, the initial maintenance inspection and the teardown (14 CFR 33.87, 33.90 and 33.93), 120-365 days
and $2M-$20M. P3-T10, the FAA's compliance findings, now follows the component and material rows. By the twin's forward
pass over the rows, P3's qualification program goes from 395-1,140 days and $2.87M-$24.3M to 275-775 days and
$870K-$4.29M at thread 3's low and high.

Thread 1's final values (`1fa0c42`, PR 591) change one number the twin reads: P2's value of a month, from $162,506
to $148,339, because P2's printed price is now SDL's 2025 "under $60K" (C4, C11). No campaign reads the values, so
P2's days stay and only its dollar value moves. The rest is as at `394e5fa`: the checks, the round 6 engine, 1,826
days, no stopping rule, heteroscedastic noise and common random numbers. Only P3's 96 campaigns were rerun. Thread 3's
rows for the other five parts are the same at both commits as far as the twin reads them; P6-M01 is reworded, and
the twin does not read the wording.

**A control for the machine.** This rerun ran on an AMD EPYC 7763, which has no AVX-512. `394e5fa` ran on a Xeon
6975P-C, which has it. The twin's pin asks for AVX-512 kernels (`twin/repro.py`), so here numpy, OpenBLAS and torch
choose their own (OpenBLAS's Haswell kernels, numpy's AVX2: [`runs/env_p3_rerun.json`](runs/env_p3_rerun.json)). A
sum can then differ in its last bit, and a near-tie in an optimizer's ranking can go the other way. So P3 was also
run on the old matrix on the same kind of runner (the control, `runs/p3_control_a92010e.jsonl`). The control against
the rerun is the engine row's effect alone; the control against `394e5fa` is the machine's. [`compare.md`](compare.md)
has every campaign.

**The G4 verdict is drawn again.** The engine row sat between a program's design values (G3) and its qualification
(G4). A program books all its gate events when it starts, and G4's and G5's come after G3's, so on one machine every
P3 campaign repeats the control up to its first G3 verdict, pass or fail. A program whose G4 verdict is unchanged then
reaches G4 and G5 exactly the row's duration sooner at the seed's pace. But the twin draws the qualification unit's
part-to-part and test scatter from the measurement stream that discovery's coupons and bars also use
(`truth.qualification`). A G4 that comes sooner therefore takes another draw, as a different qualification unit
would, and the draws for later coupons shift by one. The rerun keeps that as it was at `394e5fa`, so some verdicts
flip both ways. One more path: a program whose design values fail at G3 stops there, but the G4 and G5 events booked
for it still fire, now on other days, and in the vertical lab every event wakes the policy. So a campaign can also
part from the control after a failed G3.

<!-- P3-RESULTS -->

**Results.** P3's days to G4 and G5 before (`394e5fa`), in the control and after. The last three rows split the change
into the engine row's share and the machine's ([`compare.md`](compare.md) has every campaign):

| P3-fuelnozzle, G4 | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| before: `394e5fa` (Xeon 6975P-C), thread 3 at `a92010e` | **1,265** (964-not reached; 17/24) | **not reached** (1,000-not reached; 11/24) | **1,259** (1,074-not reached; 17/24) | **not reached** (not reached; 0/24) |
| control: this runner (EPYC 7763), thread 3 at `a92010e` | **1,226** (943-not reached; 16/24) | **not reached** (1,000-not reached; 11/24) | **1,259** (1,074-not reached; 17/24) | **not reached** (not reached; 0/24) |
| after: this runner, thread 3 at `0270678` | **1,168** (744-1,427; 20/24) | **1,185** (833-not reached; 17/24) | **1,190** (963-not reached; 17/24) | **not reached** (not reached; 0/24) |
| change, after minus before | -97 (17/24 → 20/24) | now reached (11/24 → 17/24) | -68 (17/24 → 17/24) | both not reached (0/24 → 0/24) |
| the engine row: after minus control | -58 (16/24 → 20/24) | now reached (11/24 → 17/24) | -68 (17/24 → 17/24) | both not reached (0/24 → 0/24) |
| the machine: control minus before | -39 (17/24 → 16/24) | both not reached (11/24 → 11/24) | +0 (17/24 → 17/24) | both not reached (0/24 → 0/24) |

| P3-fuelnozzle, G5 | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| before: `394e5fa` (Xeon 6975P-C), thread 3 at `a92010e` | **1,365** (1,048-not reached; 17/24) | **not reached** (1,089-not reached; 11/24) | **1,327** (1,172-not reached; 17/24) | **not reached** (not reached; 0/24) |
| control: this runner (EPYC 7763), thread 3 at `a92010e` | **1,333** (1,038-not reached; 16/24) | **not reached** (1,089-not reached; 11/24) | **1,327** (1,172-not reached; 16/24) | **not reached** (not reached; 0/24) |
| after: this runner, thread 3 at `0270678` | **1,251** (840-1,551; 20/24) | **1,287** (936-not reached; 17/24) | **1,279** (1,039-not reached; 17/24) | **not reached** (not reached; 0/24) |
| change, after minus before | -114 (17/24 → 20/24) | now reached (11/24 → 17/24) | -48 (17/24 → 17/24) | both not reached (0/24 → 0/24) |
| the engine row: after minus control | -82 (16/24 → 20/24) | now reached (11/24 → 17/24) | -48 (16/24 → 17/24) | both not reached (0/24 → 0/24) |
| the machine: control minus before | -32 (17/24 → 16/24) | both not reached (11/24 → 11/24) | +0 (17/24 → 16/24) | both not reached (0/24 → 0/24) |

<!-- P3-WHERE -->
**The engine row did what C10 expected wherever a verdict held.** On this runner, none of the 96 campaigns differs
from the control before its first G3 verdict. In all 30 campaigns whose first program passed G4 both with and without
the row, G4 came exactly the row's duration sooner at the seed's pace, and so did G5 in all 29 that reached G5 in
both; the 30th now reaches G5 inside the horizon. At the 24 seeds' paces the row took 121-317 days (median 171), so
those campaigns gained 121-317 days:

| Arm | campaigns | days sooner at G4, median (range) | at G5 |
|---|---|---|---|
| pKGFN (vertical lab) | 10 | 175 (133-317) | 175 (133-317) |
| BOFN (vertical lab) | 9 | 139 (121-282) | 139 (121-282) |
| standard GP (vertical lab) | 11 | 160 (121-317) | 149 (121-236) |
| conventional lab | 0 | - | - |

**But in 26 of the 72 optimizer campaigns the first G4 came out differently.** 11 passed with the row and fail
without it, 12 failed and now pass, and in 3 the first G4 had fallen past the horizon and now comes inside it. BOFN
gains the most (6 fail → pass and 1 more inside the horizon, against 2 pass → fail), and its median seed now
qualifies. The standard GP loses on balance (2 against 5), and its medians move only 68 and 48 days, against C10's
137. One pKGFN campaign (seed 8) parted after a failed G3, through the G4 and G5 events still booked for the failed
program. The conventional lab's 24 campaigns are identical, since none passes G3:

| Campaign | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab | all |
|---|---|---|---|---|---|
| identical | 0 | 4 | 3 | 24 | 31 |
| first G4 passed in both | 10 | 9 | 11 | 0 | 30 |
| first G4 failed in both | 5 | 2 | 1 | 0 | 8 |
| first G4 verdict redrawn: pass → fail | 4 | 2 | 5 | 0 | 11 |
| first G4 verdict redrawn: fail → pass | 4 | 6 | 2 | 0 | 12 |
| first G4 now inside the horizon (pass) | 0 | 1 | 1 | 0 | 2 |
| first G4 now inside the horizon (fail) | 0 | 0 | 1 | 0 | 1 |
| parted after a failed G3 | 1 | 0 | 0 | 0 | 1 |
| total | 24 | 24 | 24 | 24 | 96 |

Counting every program's G4 verdict, the control → after: pKGFN 16 passes and 11 failures → 20 and 12, BOFN 11 and 10
→ 17 and 5, the standard GP 17 and 3 → 17 and 8. With the verdicts held, C10's estimate reproduces: taking the row off
`394e5fa`'s campaigns gives C10's 1,100 and 1,122 days at G4 for pKGFN and the standard GP, and the same estimate from
the control gives 1,053 and 1,122. The redrawn verdicts put the medians at 1,168 and 1,190:

| G4, median seed (seeds reaching it) | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| before (`394e5fa`) | 1,265 (17/24) | not reached (11/24) | 1,259 (17/24) | not reached (0/24) |
| C10's estimate: before less the row | 1,100 (17/24) | not reached (11/24) | 1,122 (17/24) | not reached (0/24) |
| control (this runner, `a92010e`) | 1,226 (16/24) | not reached (11/24) | 1,259 (17/24) | not reached (0/24) |
| control less the row, verdicts kept | 1,053 (16/24) | not reached (11/24) | 1,122 (17/24) | not reached (0/24) |
| after (this runner, `0270678`) | 1,168 (20/24) | 1,185 (17/24) | 1,190 (17/24) | not reached (0/24) |

**The machine moved pKGFN's searches, not the matrix.** On the old matrix, all 24 of pKGFN's campaigns part from
`394e5fa`'s, 22 of them before their first G3 verdict; the searches first differ on day 561 at the median (433-1,671).
Only 3 of BOFN's part that early (2 more after their first G3), 1 of the standard GP's (on day 202), and none of the
conventional lab's. The machine alone moves pKGFN's medians from 1,265 to 1,226 days at G4 and from 1,365 to 1,333 at
G5, with one seed fewer reaching each. It leaves BOFN's and the standard GP's G4 where they were. Of pKGFN's 97 days
at G4, 39 are the machine's and 58 the row's.

| Arm | campaigns | identical to `394e5fa` | the same up to the first G3 verdict, parted after it | parted before the first G3 verdict | day the search first parts, median (range) |
|---|---|---|---|---|---|
| pKGFN (vertical lab) | 24 | 0 | 2 | 22 | 561 (433-1,671) |
| BOFN (vertical lab) | 24 | 19 | 2 | 3 | 407 (368-591) |
| standard GP (vertical lab) | 24 | 23 | 0 | 1 | 202 (202-202) |
| conventional lab | 24 | 24 | 0 | 0 | - |

## The rerun with thread 3's property checks

DAL PR 629's consistency check (`market/synthesis/CONSISTENCY.md`, C5 and C6) found that for P1, P3, P5 and P6 the
twin checked properties that thread 3's matrix does not test, or at other temperatures or against another baseline,
and that it made 5 powder lots for P3 where thread 3 asks for 10. This rerun changes only those inputs. Everything
else is as in the run at `4cd5c94`: thread 1 at `8d87766`, thread 3 at `a92010e`, the round 6 engine, the 1,826-day
horizon, no stopping rule, heteroscedastic noise and common random numbers across arms. The run at `4cd5c94` is kept
in [`before-4cd5c94/`](before-4cd5c94/), and [`before-394e5fa/compare.md`](before-394e5fa/compare.md) sets the two
side by side. P3's numbers in that comparison are from before the P3 rerun above.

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

**Reproducibility.** The twin pins its numerical set-up (`twin/repro.py`: one BLAS thread, AVX-512 kernels). On that
rerun's runner (Xeon 6975P-C, AVX-512), the unchanged parts P2 and P4 reproduce `4cd5c94`'s campaigns bit for bit on
every arm ([`before-394e5fa/compare.md`](before-394e5fa/compare.md) counts them), so the differences on P1, P3, P5 and
P6 come from the input change and not from the machine. DAL PR 629's quick check ran on another machine, where 9 or 10 of 12 optimizer campaigns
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
| [`runs/runs.jsonl`](runs/runs.jsonl) | One line per campaign: gate days and dollars, every qualification process's gates, counts, spend, the sources used (P3's lines record thread 3 at `0270678`, the others `a92010e`), CPU seconds |
| [`runs/p3_control_a92010e.jsonl`](runs/p3_control_a92010e.jsonl) | The control: P3's 96 campaigns on thread 3 at `a92010e`, run on the same kind of runner as the P3 rerun (AMD EPYC 7763), to tell the engine row's effect from the machine's |
| [`sources/`](sources/) | Copies of thread 1's `market/part_volumes.csv` (`1fa0c42`) and thread 3's `qualification/test_matrix.csv` (`0270678`), with the commits and SHA-256 sums they were read at, and what changed from the copies before |
| [`compare.md`](compare.md) | Before (`394e5fa`) and after the P3 rerun: P3's G4 and G5 before, in the control and after; where the change acts, campaign by campaign (the machine, the engine row's days, redrawn G4 verdicts); pKGFN against the other optimizers on P3; the across-arm tables and what moved the value of the speed-up |
| [`why_conventional_p6.md`](why_conventional_p6.md) | The conventional lab's 24 P6 campaigns traced under both sets of checks: why its print window comes late, and why its design-value failures rise when the screen checks less (`python -m twin.parts6.why_conv`) |
| [`why_conventional_p3.md`](why_conventional_p3.md) | The conventional lab's 24 P3 campaigns with the truth as at `4cd5c94` and as now, and every laser setting at its starting composition: why it no longer passes the coupon screen |
| [`before-394e5fa/`](before-394e5fa/) | The benchmark as reported at `394e5fa` (runs, tables, figures, the sources it read), with thread 3's property checks but before the P3 rerun; superseded for P3 and for P2's value. Its [`compare.md`](before-394e5fa/compare.md) sets it against `4cd5c94` |
| [`before-4cd5c94/`](before-4cd5c94/) | The benchmark as reported at `4cd5c94` (runs, tables, figures), before thread 3's property checks; superseded |
| [`placeholder/`](placeholder/) | The first benchmark, run on labeled placeholders and stopped after two seeds when both sibling files landed early; superseded |

Code: [`../../twin/parts6/`](../../twin/parts6/).

```bash
cd vertical-lab
python -m twin.parts6.dagfig                      # fig/dag_<part>.png, fig/dag_all.png
python -m twin.parts6.stations                    # stations.md, fig/dag_floor_<part>.png
python -m twin.parts6.bench run --days 1826 --seeds 24 --workers 4    # runs/runs.jsonl (resumes; about 3.5 h on 4 vCPUs)
python -m twin.parts6.bench run --parts P3-fuelnozzle --seeds 24 --workers 4 --file p3_0270678.jsonl   # the P3 rerun, merged into runs.jsonl
python -m twin.parts6.bench run --parts P3-fuelnozzle --seeds 24 --workers 4 --file p3_control_a92010e.jsonl \
    --src out/parts6/before-394e5fa/sources       # the control: P3 on the old matrix
python -m twin.parts6.report                      # summary.json, tables.md, fig/gates.png, fig/curves.png
python -m twin.parts6.compare                     # compare.md: before-394e5fa/ against runs/runs.jsonl, with the control
python -m twin.parts6.compare checks              # before-394e5fa/compare.md: before-4cd5c94/ against before-394e5fa/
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
  $51.4K-$188K at thread 3's low and high; an earlier version of this README quoted thread 3's draft, `32523ee`), and
  BYU can run 7 of its 17 rows itself. The backshell is grade C.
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
- **P3's G4 verdict comes from the shared measurement stream.** The twin draws a qualification unit's part-to-part
  and test scatter from the stream that discovery's coupons and bars also use (`truth.qualification`). So when P3's G4
  came sooner without the engine row, each program's verdict was drawn again, and later coupons drew the numbers after
  it. Verdicts flipped both ways ([`compare.md`](compare.md) counts them). A stream of its own for each qualification
  program would keep a verdict when only its timing changes, and would make the speed-up exactly the row's days in
  every campaign whose first program qualifies. The rerun keeps the stream as it was at `394e5fa`, so that P3 runs on the same code as the other
  five parts.
- **P3 ran on another machine than the other five parts.** The P3 rerun and its control ran on an AMD EPYC 7763; the
  other 480 campaigns ran on a Xeon 6975P-C with AVX-512, which the twin's pin asks for (`twin/repro.py`). Here the pin
  falls back to the libraries' own kernels ([`runs/env_p3_rerun.json`](runs/env_p3_rerun.json)), and an optimizer's
  search can take another path from its first near-tie on. P3's change from `394e5fa` therefore mixes the engine row
  and the machine, and [`compare.md`](compare.md) splits them with the control. The four arms on P3 share one
  machine, so they compare fairly with each other on P3; P3's days beside another part's come from two machines.
- **Thread 1's P3 qualification columns still include the engine row** at `1fa0c42` (C10 asks thread 1 to rebuild
  them). The twin reads only P3's value of a month from thread 1, which is the same at both commits ($428,188), so
  nothing here moves.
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
| The consistency check that asked for the property checks (C5, C6) and its quick P6 check | DAL PR 629, `claude/issue-568-20261218-1747`, `market/synthesis/CONSISTENCY.md` and `twin_check/` | 08b03a4 |
| The consistency check that asked for the P3 rerun (C10, C11, C7) | DAL PR 629, the same branch and file | 8ffa66c |

## Run history

Both sibling files kept changing during this run, so the grid was rerun as they did. Each run's lines in
`runs/runs.jsonl` record the commits they used (`sources`) and the code commit (`tag`).

| When (UTC, Dec 17-19) | Thread 1 values | Thread 3 matrix | Campaigns | What became of it |
|---|---|---|---|---|
| 22:02-22:18 | placeholder | placeholder | 48 of 288 (two seeds) | stopped once both files had landed; kept in `placeholder/` |
| 22:29-23:15 | 3765d44 | 7706a9e (PR 590) | 143 of 288 | stopped: thread 3 had revised 55 rows and added 7; not kept |
| 23:16-00:51 | 8d87766 | a92010e (PR 590) | 288 (seeds 0-11) | first full benchmark (4.45 CPU-hours); both files were unchanged from 22:50 on, and both PRs were later marked ready at these commits |
| 01:03-02:23 | 8d87766 | a92010e (PR 590) | 288 more (seeds 12-23) | extends the same grid to 24 seeds; the simulation code is identical (between d5df270 and 6538869 only `anim.py` and the outputs changed); 8.45 CPU-hours for all 576 |
| Dec 18, 19:46-22:58 | 8d87766 | a92010e (PR 590) | 576, with thread 3's property checks and lot counts (DAL PR 629, C5 and C6) | this README for P1, P2, P4, P5 and P6, reported at `394e5fa` and kept in `before-394e5fa/`. P6 and P5 at 1ae4030, P1 and P3 at fd643d9, P2 and P4 at 56ce720: the same simulation code (between them only figures, reports and the trace scripts changed). P2's and P4's 192 campaigns repeat `4cd5c94`'s bit for bit. 12.5 CPU-hours on 4 workers; the run at `4cd5c94` is in `before-4cd5c94/` |
| Dec 18, 23:33 to Dec 19, 00:21 | 1fa0c42 | 0270678 (PR 590) | 96: P3 only, without the engine tests (DAL PR 629, C10 and C11) | this README's P3 lines, at b88bf82, on an AMD EPYC 7763 (no AVX-512; `runs/env_p3_rerun.json`). 3.05 CPU-hours on 4 workers, 48 minutes. They replace P3's lines from `394e5fa` in `runs/runs.jsonl` |
| Dec 19, 00:21-01:11 | 8d87766 | a92010e (PR 590) | 96: the control, P3 on the old matrix on the same kind of runner | `runs/p3_control_a92010e.jsonl`, at 7e6c2d8 (`--src out/parts6/before-394e5fa/sources`). 3.2 CPU-hours on 4 workers, 51 minutes. Against the rerun it is the engine row's effect alone; against `394e5fa`, the machine's |
