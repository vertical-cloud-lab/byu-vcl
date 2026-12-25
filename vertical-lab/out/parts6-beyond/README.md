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
## Results

Every number here is simulated. 504 campaigns: 12 seeds per arm and part, a 1,826-day horizon (five years), no stopping rule. Days count from the day the money arrives; the vertical lab's facility is ready between day 60 and day 100 (drawn per seed). A cell is the median seed in bold, then the 25th-75th percentile across seeds and how many seeds reached the gate; "not reached" means later than the horizon. Gates: D1 print window; D2 coupon screen; D3 first article (FT-1); G1 feedstock accepted; G2 process locked; G3 design values in hand; G4 part qualified; G5 approved for flight or service.

Values: DAL market/cross-field/part_volumes.csv (thread 1, draft PR 643) at DAL commit 9eb8c20 (branch `claude/issue-636-20261223-0210`, issue 636).  
Gates: DAL qualification/cross-field/test_matrix.csv (thread 3, draft PR 642) at DAL commit 2b3bc42 (branch `claude/issue-638-20261223-0210`, issue 638).  
Code: the campaigns ran at `d914284` for pKGFN, BOFN, standard GP; `97ef29c` for random search, Sobol, random search (conventional lab); `35ae03d` for conventional lab. `runs/runs.jsonl` records each run's commit.

![Days to G4 and G5, twelve parts and every arm](fig/beside_aerospace.png)

[`fig/gates.png`](fig/gates.png) has every gate for this wave's six, and [`fig/curves.png`](fig/curves.png) the best measured coupon margin over time. [`tables.md`](tables.md) holds a detail table per part (every gate, spend, failures, months sooner) and is the table view of both figures.
<!-- RESULTS-END -->

**Findings (simulated; median seed, 12 seeds a cell):**

- **Two of the six qualify about as fast as #568's aerospace parts, and the other four don't.** N2's capsule
  reaches G4 on day 441-482 in the vertical lab (506 for the conventional lab) and I3's mandible plate on day 627-682
  (760). Both reach G5 in every arm, in 734-997 days. N1's filter strip qualifies on day 1,222 (BOFN), 1,335 (pKGFN),
  1,482 (standard GP) and 1,592 (conventional). E1's burner tip qualifies on day 1,161 with pKGFN and 1,342 with BOFN;
  the median seeds of the standard GP and the conventional lab miss the five years (6 and 2 seeds of 12 qualify).
  I1's cage qualifies at the median seed only with BOFN (day 981, 9 seeds of 12; pKGFN 4, the standard GP 6, the
  conventional lab none). E2's vane qualifies in 1-2 seeds of 12 with pKGFN and BOFN, and never with the other two.
- **Across the six, the median part takes about twice as long as the aerospace six.** It reaches G4 on day 1,101
  with BOFN and 1,248 with pKGFN, against 523 and 564 for #568's parts. The standard GP's and the conventional lab's
  median part don't qualify within five years (aerospace: 576 and 1,109). The discovery gates are close to
  aerospace's (BOFN's median part passes the coupon screen on day 328, against 264); the gap opens at G3.
- **G3's design values are where the wave fails most.** The coupon screen rests on three bars, the design values on
  thread 3's 6-60 specimens. E2's are rupture specimens over the program's three lots, with a lot-to-lot offset and a
  cap at 10,000 h, and fail in 14-17 of the vertical lab's 24-28 programs; E2's first articles also fail often (41 of
  73 for pKGFN, 51 of 78 for BOFN). I1's design values are on powder reused ten times and fail in 17-19 of 28-30
  programs for BOFN and the standard GP. E1's fail in 6-13 of 15-28. N2's, I3's and N1's rarely fail (0-5 of
  11-18).
- **For E2, E1 and N1, G5 sits past the horizon whatever the arm.** Thread 3's G5 rows take 455-1,370 days for E2
  (long-term rupture and field service), 425-940 for E1 (field validation in a customer engine) and 750-2,185 for N1
  (lead use assemblies over refueling outages, after G3's irradiated tensile at 365-900 days). Only 0-5 seeds of 12
  reach G5 for those three parts.
- **BOFN beats pKGFN on this wave; on #568's six they were even.** BOFN qualifies 55 of 72 campaigns and pKGFN 49
  (standard GP 43, conventional 31). pKGFN is faster on E1 (1,161 against 1,342) and I3 (627 against 658). BOFN is
  faster on N1 (1,222 against 1,335), N2 (441 against 452) and above all I1, where pKGFN passes the coupon screen in
  only 6 seeds of 12. Two mechanisms, one per group of seeds:
  - In seeds 3, 6 and 8, pKGFN abandons almost every set after its tensile (in seed 3, 563 of 736 because the
    elongation fails clearly, 157 more because the node GPs give them under a 1 % chance). So its lattice and strut
    nodes rarely see data, and it never tests a set whose true margin is positive.
  - In seeds 7, 10 and 11, it does test sets whose true margin is positive (the best +0.03 to +0.07), but its best
    measured screen falls short by 0.007-0.034. pKGFN reuses powder, so it learns the oxygen pickup per reuse
    (0.0060-0.0064 wt% by the end, against the truth's 0.0052-0.0062) and projects more oxygen after ten reuses: in
    seed 11 the oxygen after reuse is the one check its best set fails (0.071 wt% in the build plus ten reuses at
    0.0062 is 0.132, against 0.13). BOFN never reuses powder, keeps the literature's 0.005 wt% and so screens more
    leniently; G3, on powder reused ten times with the true pickup, still passes in 9 of its 12 seeds.

  A pKGFN whose acquisition knows that a set failing its tensile yields no downstream data was tried after the grid
  (below, [Variants](#variants-from-the-issue-569-synthesis)): it qualifies 7 seeds of 12 against 3 for its control,
  but it isn't a clean fix.
- **Where both qualify, the vertical lab's lead is smaller than on the aerospace six; most of the value is in parts
  the conventional lab never qualifies.** The speed-up to G4 over the three parts where both reach it (N2, I3, N1) is
  1.20x for BOFN, 1.17x for pKGFN and 1.08x for the standard GP, against 1.27-1.37x over four aerospace parts. Valued
  with thread 1, reaching G4 sooner is worth at least $51.2M (BOFN) and $38.0M (pKGFN) summed over the six. Most of
  it is E1 ($20.1M and $27.6M) and, for BOFN, I1 ($17.0M), where the conventional lab's median seed misses the
  horizon and the months are counted to day 1,826 only, so these are lower bounds; N1 adds $12.8M and $8.9M. The
  aerospace six: at least $28.2M and $28.8M.
- **The parts' own nodes, as the campaigns read them.**
  - E2: the vertical-lab arms' median seed reads 17-26 bars sets with a rupture run-out at the 1,000 h cap, and
    the conventional lab's reads 3.
  - I1: pKGFN's estimate of the oxygen picked up per reuse is off by 7 % at the median seed; BOFN's and the
    standard GP's by 13 %, and the conventional lab's by 32 %.
  - I3: after G4, 90-95 % of 20 patient parts, each its own lot, come out inside the envelope.

<!-- TABLES-START -->
### Days to G4 (part qualified), twelve parts

| Wave | Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | random search (vertical lab) | Sobol (vertical lab) | conventional lab | random search (conventional lab) |
|---|---|---|---|---|---|---|---|---|
| aerospace | P1-injector | **797** (732-1,049; 23/24) | **832** (713-1,135; 21/24) | **870** (717-1,223; 21/24) | **909** (766-1,226; 22/24) | **799** (650-1,097; 22/24) | **1,502** (1,148-not reached; 14/24) | **not reached** (not reached; 4/24) |
| aerospace | P2-tank | **608** (517-738; 24/24) | **538** (496-588; 24/24) | **592** (512-639; 24/24) | **598** (526-686; 24/24) | **626** (532-789; 24/24) | **716** (623-960; 22/24) | **1,540** (959-not reached; 14/24) |
| aerospace | P3-fuelnozzle | **1,168** (744-1,427; 20/24) | **1,185** (833-not reached; 17/24) | **1,190** (963-not reached; 17/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 4/24) | **not reached** (not reached; 0/24) | **not reached** (not reached; 0/24) |
| aerospace | P4-pylonbracket | **520** (482-600; 24/24) | **497** (445-608; 24/24) | **560** (492-632; 24/24) | **574** (493-686; 24/24) | **591** (495-768; 24/24) | **582** (537-642; 22/24) | **1,240** (808-not reached; 14/24) |
| aerospace | P5-kickbracket | **430** (391-494; 24/24) | **429** (379-469; 24/24) | **455** (381-496; 24/24) | **408** (370-498; 24/24) | **436** (382-492; 24/24) | **539** (522-563; 22/24) | **663** (555-836; 24/24) |
| aerospace | P6-horn | **492** (418-590; 24/24) | **508** (423-587; 23/24) | **508** (423-641; 24/24) | **1,290** (846-not reached; 18/24) | **1,407** (927-not reached; 16/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 2/24) |
| outside aerospace | E1-h2-burner | **1,161** (1,003-1,466; 11/12) | **1,342** (1,183-1,566; 10/12) | **not reached** (1,240-not reached; 6/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 2/12) | **not reached** (not reached; 0/12) |
| outside aerospace | I1-interbody-cage | **not reached** (1,412-not reached; 4/12) | **981** (802-not reached; 9/12) | **not reached** (1,388-not reached; 6/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |
| outside aerospace | E2-cooled-vane | **not reached** (not reached; 1/12) | **not reached** (not reached; 2/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |
| outside aerospace | N2-irradiation-capsule | **452** (420-467; 12/12) | **441** (396-506; 12/12) | **482** (420-506; 12/12) | **449** (430-475; 12/12) | **457** (381-512; 12/12) | **506** (480-566; 11/12) | **873** (693-1,153; 11/12) |
| outside aerospace | I3-patient-specific | **627** (533-940; 12/12) | **658** (585-774; 12/12) | **682** (645-855; 12/12) | **691** (578-867; 12/12) | **715** (627-923; 12/12) | **760** (660-1,111; 11/12) | **1,437** (1,079-not reached; 8/12) |
| outside aerospace | N1-debris-filter | **1,335** (1,138-not reached; 9/12) | **1,222** (987-1,550; 10/12) | **1,482** (1,140-not reached; 7/12) | **not reached** (1,509-not reached; 5/12) | **1,583** (1,109-not reached; 7/12) | **1,592** (1,275-not reached; 7/12) | **not reached** (not reached; 0/12) |

### Days to G5 (approved for flight or service), twelve parts

| Wave | Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | random search (vertical lab) | Sobol (vertical lab) | conventional lab | random search (conventional lab) |
|---|---|---|---|---|---|---|---|---|
| aerospace | P1-injector | **866** (774-1,089; 23/24) | **894** (751-1,171; 21/24) | **915** (757-1,272; 21/24) | **946** (820-1,263; 22/24) | **848** (690-1,170; 21/24) | **1,543** (1,190-not reached; 14/24) | **not reached** (not reached; 4/24) |
| aerospace | P2-tank | **667** (557-783; 24/24) | **577** (541-647; 24/24) | **642** (560-703; 24/24) | **667** (570-774; 24/24) | **700** (571-829; 24/24) | **792** (656-1,030; 22/24) | **1,578** (1,030-not reached; 14/24) |
| aerospace | P3-fuelnozzle | **1,251** (840-1,551; 20/24) | **1,287** (936-not reached; 17/24) | **1,279** (1,039-not reached; 17/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 3/24) | **not reached** (not reached; 0/24) | **not reached** (not reached; 0/24) |
| aerospace | P4-pylonbracket | **563** (519-652; 24/24) | **541** (485-653; 24/24) | **614** (526-673; 24/24) | **636** (531-742; 24/24) | **669** (534-810; 24/24) | **634** (572-715; 22/24) | **1,288** (895-not reached; 14/24) |
| aerospace | P5-kickbracket | **1,159** (989-1,607; 19/24) | **1,154** (927-1,569; 20/24) | **1,185** (966-1,646; 20/24) | **1,112** (924-1,698; 19/24) | **1,164** (916-1,665; 20/24) | **1,326** (1,058-not reached; 17/24) | **1,398** (1,268-not reached; 17/24) |
| aerospace | P6-horn | **510** (435-620; 24/24) | **522** (437-608; 23/24) | **527** (437-657; 24/24) | **1,319** (860-not reached; 18/24) | **1,429** (946-not reached; 16/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 2/24) |
| outside aerospace | E1-h2-burner | **not reached** (1,614-not reached; 5/12) | **not reached** (1,773-not reached; 4/12) | **not reached** (not reached; 3/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |
| outside aerospace | I1-interbody-cage | **not reached** (1,604-not reached; 4/12) | **1,171** (982-not reached; 9/12) | **not reached** (1,558-not reached; 4/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |
| outside aerospace | E2-cooled-vane | **not reached** (not reached; 1/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |
| outside aerospace | N2-irradiation-capsule | **749** (648-825; 12/12) | **734** (603-842; 12/12) | **765** (606-843; 12/12) | **724** (629-820; 12/12) | **742** (579-845; 12/12) | **771** (694-949; 11/12) | **1,172** (1,036-1,344; 11/12) |
| outside aerospace | I3-patient-specific | **825** (685-1,116; 12/12) | **870** (749-966; 12/12) | **874** (808-1,017; 12/12) | **857** (744-1,069; 11/12) | **899** (821-1,081; 12/12) | **997** (833-1,274; 11/12) | **not reached** (1,240-not reached; 6/12) |
| outside aerospace | N1-debris-filter | **not reached** (not reached; 1/12) | **not reached** (not reached; 2/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |

### The median part at every gate, both waves

| Arm | Wave | D1 | D2 | D3 | G1 | G2 | G3 | G4 | G5 |
|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | aerospace | 119 (6/6) | 264 (6/6) | 371 (6/6) | 389 (6/6) | 479 (6/6) | 520 (6/6) | 564 (6/6) | 766 (6/6) |
| pKGFN (vertical lab) | outside aerospace | 100 (6/6) | 340 (5/6) | 526 (5/6) | 551 (5/6) | 728 (5/6) | 1,088 (4/6) | 1,248 (4/6) | not reached (2/6) |
| BOFN (vertical lab) | aerospace | 137 (6/6) | 264 (6/6) | 354 (6/6) | 375 (6/6) | 442 (6/6) | 473 (6/6) | 523 (6/6) | 736 (6/6) |
| BOFN (vertical lab) | outside aerospace | 169 (6/6) | 328 (6/6) | 388 (6/6) | 415 (6/6) | 584 (6/6) | 968 (5/6) | 1,101 (5/6) | not reached (3/6) |
| standard GP (vertical lab) | aerospace | 143 (6/6) | 273 (6/6) | 369 (6/6) | 389 (6/6) | 495 (6/6) | 529 (6/6) | 576 (6/6) | 779 (6/6) |
| standard GP (vertical lab) | outside aerospace | 167 (6/6) | 610 (6/6) | 790 (6/6) | 815 (6/6) | 952 (6/6) | 1,542 (4/6) | not reached (3/6) | not reached (2/6) |
| random search (vertical lab) | aerospace | 156 (6/6) | 298 (6/6) | 452 (6/6) | 477 (6/6) | 611 (6/6) | 640 (5/6) | 753 (5/6) | 1,029 (5/6) |
| random search (vertical lab) | outside aerospace | 201 (6/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (2/6) | not reached (2/6) | not reached (2/6) |
| Sobol (vertical lab) | aerospace | 163 (6/6) | 283 (6/6) | 370 (5/6) | 394 (5/6) | 542 (5/6) | 579 (5/6) | 712 (5/6) | 1,006 (5/6) |
| Sobol (vertical lab) | outside aerospace | 193 (6/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (2/6) |
| conventional lab | aerospace | 184 (6/6) | 395 (5/6) | 517 (5/6) | 666 (5/6) | 746 (5/6) | 864 (4/6) | 1,109 (4/6) | 1,435 (4/6) |
| conventional lab | outside aerospace | 193 (6/6) | 770 (5/6) | 1,148 (4/6) | 1,226 (4/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (2/6) |
| random search (conventional lab) | aerospace | 173 (6/6) | 857 (4/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) |
| random search (conventional lab) | outside aerospace | 304 (5/6) | not reached (2/6) | not reached (2/6) | not reached (2/6) | not reached (2/6) | not reached (2/6) | not reached (2/6) | not reached (1/6) |

### Seeds reaching G4 and G5, and the value of reaching them sooner

Value as in each wave's own tables: months earlier than the conventional lab at the median seed times the part's value per month (each wave's thread 1), summed over its six parts; >= where the conventional lab's median seed misses the horizon.

| Arm | Wave | seeds reaching G4 | seeds reaching G5 | value of reaching G4 sooner | value of reaching G5 sooner |
|---|---|---|---|---|---|
| pKGFN (vertical lab) | aerospace | 139/144 | 134/144 | >= $28.8M | >= $28.2M |
| pKGFN (vertical lab) | outside aerospace | 49/72 | 35/72 | >= $38.0M | $1.7M |
| BOFN (vertical lab) | aerospace | 133/144 | 129/144 | >= $28.2M | >= $27.7M |
| BOFN (vertical lab) | outside aerospace | 55/72 | 39/72 | >= $51.2M | >= $14.6M |
| standard GP (vertical lab) | aerospace | 134/144 | 130/144 | >= $26.5M | >= $26.3M |
| standard GP (vertical lab) | outside aerospace | 43/72 | 31/72 | $4.7M | $1.2M |
| random search (vertical lab) | aerospace | 118/144 | 113/144 | >= $15.7M | >= $17.3M |
| random search (vertical lab) | outside aerospace | 29/72 | 24/72 | $1.0M | $1.6M |
| Sobol (vertical lab) | aerospace | 114/144 | 108/144 | >= $16.9M | >= $17.7M |
| Sobol (vertical lab) | outside aerospace | 33/72 | 26/72 | $1.1M | $1.1M |
| conventional lab | aerospace | 86/144 | 81/144 | - | - |
| conventional lab | outside aerospace | 31/72 | 22/72 | - | - |
| random search (conventional lab) | aerospace | 58/144 | 51/144 | $-7.7M | $-6.6M |
| random search (conventional lab) | outside aerospace | 19/72 | 17/72 | $-8.7M | $-2.6M |

### Against random search, seed by seed

Each arm against random search in the same lab: the vertical lab's arms against random search there, the conventional lab's metallurgist against random search in the conventional lab. Seed s of every arm shares the seed's random numbers (the facility's ready day, the truth's draws), so the arms are paired by seed. A cell is the median over the seeds of the days random search took less the arm's (positive: the arm was sooner; a seed past the horizon counts at the horizon, so a difference with one is a bound), how many seeds the arm was sooner and later, and the two-sided sign test's p (ties dropped). Random search's own row is in the tables above. The model-based arms (pKGFN, BOFN, standard GP) are provisional: the twin's acquisition search was weak (byu-vcl issue 591).

#### Days to G4 (part qualified) against random search

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | Sobol (vertical lab) | conventional lab |
|---|---|---|---|---|---|
| E1-h2-burner | **+665** (11 sooner, 0 later; p 0.00098) | **+484** (10 sooner, 0 later; p 0.002) | **+265** (6 sooner, 0 later; p 0.031) | **+0** (1 sooner, 0 later; p 1) | **+0** (2 sooner, 0 later; p 0.5) |
| I1-interbody-cage | **+0** (4 sooner, 0 later; p 0.12) | **+845** (9 sooner, 0 later; p 0.0039) | **+32** (6 sooner, 0 later; p 0.031) | **+0** (1 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) |
| E2-cooled-vane | **+0** (1 sooner, 0 later; p 1) | **+0** (2 sooner, 0 later; p 0.5) | **+0** (0 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) |
| N2-irradiation-capsule | **+1** (6 sooner, 6 later; p 1) | **-2** (6 sooner, 6 later; p 1) | **-16** (3 sooner, 9 later; p 0.15) | **+7** (8 sooner, 4 later; p 0.39) | **+252** (9 sooner, 1 later; p 0.021) |
| I3-patient-specific | **+38** (7 sooner, 5 later; p 0.77) | **+21** (8 sooner, 4 later; p 0.39) | **+8** (6 sooner, 6 later; p 1) | **+35** (7 sooner, 5 later; p 0.77) | **+582** (8 sooner, 3 later; p 0.23) |
| N1-debris-filter | **+214** (9 sooner, 1 later; p 0.021) | **+205** (10 sooner, 1 later; p 0.012) | **+40** (6 sooner, 3 later; p 0.51) | **+36** (6 sooner, 3 later; p 0.51) | **+234** (7 sooner, 0 later; p 0.016) |
| parts where the arm was sooner or later than random search (p < 0.05) | sooner on 2, later on 0, no clear difference on 4 | sooner on 3, later on 0, no clear difference on 3 | sooner on 2, later on 0, no clear difference on 4 | sooner on 0, later on 0, no clear difference on 6 | sooner on 2, later on 0, no clear difference on 4 |

#### Days to G5 (approved for flight or service) against random search

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | Sobol (vertical lab) | conventional lab |
|---|---|---|---|---|---|
| E1-h2-burner | **+0** (5 sooner, 0 later; p 0.062) | **+0** (4 sooner, 0 later; p 0.12) | **+0** (3 sooner, 0 later; p 0.25) | **+0** (0 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) |
| I1-interbody-cage | **+0** (4 sooner, 0 later; p 0.12) | **+655** (9 sooner, 0 later; p 0.0039) | **+0** (4 sooner, 0 later; p 0.12) | **+0** (1 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) |
| E2-cooled-vane | **+0** (1 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) |
| N2-irradiation-capsule | **+1** (6 sooner, 6 later; p 1) | **-2** (6 sooner, 6 later; p 1) | **-16** (3 sooner, 9 later; p 0.15) | **+7** (8 sooner, 4 later; p 0.39) | **+252** (9 sooner, 1 later; p 0.021) |
| I3-patient-specific | **+38** (7 sooner, 5 later; p 0.77) | **+21** (8 sooner, 4 later; p 0.39) | **+8** (6 sooner, 6 later; p 1) | **+36** (7 sooner, 5 later; p 0.77) | **+574** (8 sooner, 3 later; p 0.23) |
| N1-debris-filter | **+0** (1 sooner, 0 later; p 1) | **+0** (2 sooner, 0 later; p 0.5) | **+0** (0 sooner, 1 later; p 1) | **+0** (1 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) |
| parts where the arm was sooner or later than random search (p < 0.05) | sooner on 0, later on 0, no clear difference on 6 | sooner on 1, later on 0, no clear difference on 5 | sooner on 0, later on 0, no clear difference on 6 | sooner on 0, later on 0, no clear difference on 6 | sooner on 1, later on 0, no clear difference on 5 |

### The parts' own nodes: what the campaigns read

| Arm | E2: bars sets with a rupture run-out at 1,000 h (median seed) | I1: error of the lab's oxygen-pickup estimate (median seed) | I3: patient parts within the envelope after G4 (median over the seeds reaching G4; the expected share) |
|---|---|---|---|
| pKGFN (vertical lab) | 23 | 7% | 90% of 20 (93% expected; 12 seeds) |
| BOFN (vertical lab) | 26 | 13% | 92% of 20 (94% expected; 12 seeds) |
| standard GP (vertical lab) | 17 | 13% | 95% of 20 (98% expected; 12 seeds) |
| random search (vertical lab) | 12 | 13% | 92% of 20 (98% expected; 12 seeds) |
| Sobol (vertical lab) | 16 | 13% | 92% of 20 (95% expected; 12 seeds) |
| conventional lab | 3 | 32% | 95% of 20 (93% expected; 11 seeds) |
| random search (conventional lab) | 1 | 13% | 95% of 20 (99% expected; 8 seeds) |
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
| `E2-cooled-vane` | Cooled first-stage vane; PSM's 501F-class row-1 vane, rebuilt to grade C in DAL PR 641 (166 mm span, 247 mm chord), beside the Siemens SGT-800 vane 1 (`energy/siemens-sgt-800-am-vane-1`) | gamma-prime nickel superalloy (alloy not stated) | C (the SGT-800's: D) | a trailing-edge coupon with the in-wall cooling (0.6-1 mm channels) and crack coupons, T3 | 33,800 first-stage vane segments a year worldwide; $51,300; $2.40M |
| `N2-irradiation-capsule` | Irradiation-test capsule; ORNL LPBF 316H HFIR rabbit (`nuclear-fission/ornl-lpbf-316h-hfir-rabbit-irradiation-capsule`) | 316H | B | the whole capsule, 64 × 11 × 11 mm, T3 | 455 capsules a year in US test reactors; $8,020; $200K |
| `I3-patient-specific` | Patient-specific implant; KLS Martin IPS mandible plate (`medical-implants/kls-martin-ips-implants-mandibular-reconstruction`) | Ti-6Al-4V ELI (K163579's printed plates are Ti-6Al-4V; its machined ones CP Ti) | B | the whole plate, 89.6 × 29.9 × 2.5 mm, T3 | 2,250 patient-specific implants a year in the US; $8,330; $281K |
| `N1-debris-filter` | Debris-filtering bottom nozzle; Westinghouse AMBN (`nuclear-fission/westinghouse-am-bottom-nozzle-ambn-farley`) | IN718 (cobalt limit a placeholder) | C | a full-size filter strip, 8 × 3 cells, D40 | 19,030 bottom nozzles a year worldwide; $7,820; $1.05M |

**Two labels changed after the grid ran** (DAL PR 645's synthesis, checks C2 and C8). E2's stand-in was the
SGT-800 vane 1 (grade D) with "a full-size slice of the in-wall cooling" as its first article. The part the energy
thread chose as E2's anchor is PSM's 501F-class row-1 vane, which thread 2 rebuilt to grade C (DAL PR 641): about
twice the SGT-800's chord and too big for FT-1 even as a slice, so the first article is now a trailing-edge coupon.
PSM calls its alloy proprietary, so the alloy stays "not stated". I3's anchor was labeled a "CP Ti plate (K163579)";
K163579's printed plates are Ti-6Al-4V, which is what the truth model uses, so it is now the "Ti-6Al-4V plate
(K163579's printed version)". The campaigns don't read these labels. [`variants.md`](variants.md) shows it with E2's
and I3's seed 0 in every arm, run on the code before and after the change. The `folder` column still names the
SGT-800's catalog folder: the PSM vane's catalog folder is named for an alloy its source doesn't confirm (C1), and
renaming it is the energy thread's call.

Thread 1's values are its `all (total)` rows (`value_per_month_earlier_usd_mid`, its benefit a year over twelve),
at `9eb8c20`. The campaigns ran with the copy at `ae11b5c`, which differs only in N1's value ($1.20M); values are read
at report time, so no campaign depends on them.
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
  holes, struts and walls; the printed strut or wall for lattice fatigue and burst). pKGFN's rule for abandoning a
  set after its tensile runs Monte Carlo through the part's own nodes (a set goes on if it has at least a 1 % chance
  of passing). The conventional lab gets handbook starts (IN718 solution 980 C and double age;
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

## What the real files changed

Both files landed before any campaign ran, so every result above is on them. To say what they changed, the six
parts ran again on the labeled placeholders (seeds 0-5, all four arms, the same code), paired campaign by campaign
([`compare_placeholder.md`](compare_placeholder.md) has every table):

- **Thread 1's values replaced the placeholders' month of sales** (PR 630's volume x price / 12) with its benefit
  of a month earlier. Most of the change is that definition. The campaigns don't read values, so only the value
  columns move.
- **Thread 3's matrix moved every gate from the first article on, and made qualification longer.** D1 and D2 are
  the same in all 144 pairs. Where both reach the gate, the median pair reaches G2 87 days later on the real matrix,
  G3 97, G4 152 and G5 211 days later. 62 pairs reach G5 within five years instead of 100. N1 moves most: G4 on day
  1,335-1,592 at the median seed instead of 571-848, from thread 3's irradiated tensile at G3 (365-900 days), which
  the placeholder did not have; its G5 leaves the horizon. E1's G4 moves 256-402 days later and its G5 leaves the
  horizon. N2's G4 moves 96-107 days in the vertical lab (161 for the conventional lab) and its G5 303-368. I1's G4
  moves 118-515 days, and I3's from 10 days sooner (the conventional lab) to 240 later. E2 doesn't qualify on either
  matrix. The placeholder was too short for every part, so the numbers above are the ones to use.

<!-- CHANGED-START -->
### Campaigns: 144 pairs (seeds 0-5, four arms, six parts)

A pair is the same part, arm and seed on both matrices. The discovery gates can differ only after the first first-article verdict: the matrix sets the first article's rows, the qualification lots share the atomizer with discovery, and every verdict draws from the measurement stream that later coupons use.

| Gate | pairs where it changed | median change where both reached (days; real - placeholder) | reached: placeholder / real |
|---|---|---|---|
| D1 | 0/144 | +0 | 144 / 144 |
| D2 | 0/144 | +0 | 133 / 133 |
| D3 | 129/144 | -5 | 128 / 129 |
| G1 | 128/144 | +1 | 127 / 128 |
| G2 | 128/144 | +87 | 127 / 126 |
| G3 | 108/144 | +97 | 105 / 98 |
| G4 | 105/144 | +152 | 103 / 95 |
| G5 | 101/144 | +211 | 100 / 62 |

#### By part and arm: median seed over the paired seeds, placeholder → real

| Part | Arm | D1 | D2 | D3 | G1 | G2 | G3 | G4 | G5 |
|---|---|---|---|---|---|---|---|---|---|
| E1-h2-burner | pkgfn | 134 | 541 | 621 → 678 | 636 → 699 | 666 → 813 | 716 → 913 | 845 → 1,101 | 913 → nr |
| E1-h2-burner | bofn | 221 | 607 | 816 → 832 | 832 → 856 | 868 → 989 | 927 → 1,257 | 1,063 → 1,465 | 1,134 → nr |
| E1-h2-burner | gp | 192 | 1,081 | 1,316 → 1,153 | 1,333 → 1,176 | 1,372 → 1,317 | 1,533 → nr | nr | nr |
| E1-h2-burner | conventional | 211 | 1,171 | 1,470 → 1,228 | 1,545 → 1,312 | 1,545 → 1,465 | nr | nr | nr |
| I1-interbody-cage | pkgfn | 117 | 428 | 703 → 498 | 725 → 525 | 784 → 708 | 846 → 1,058 | 938 → 1,241 | 1,159 → 1,433 |
| I1-interbody-cage | bofn | 150 | 348 | 543 → 447 | 569 → 475 | 625 → 650 | 684 → 735 | 772 → 890 | 983 → 1,059 |
| I1-interbody-cage | gp | 113 | 1,002 | 1,070 → 1,138 | 1,085 → 1,165 | 1,121 → 1,331 | 1,159 → 1,525 | 1,222 → 1,737 | 1,404 → nr |
| I1-interbody-cage | conventional | 175 | nr | nr | nr | nr | nr | nr | nr |
| E2-cooled-vane | pkgfn | 258 | 416 | 677 → 615 | 703 → 648 | 725 → 846 | nr | nr | nr |
| E2-cooled-vane | bofn | 337 | 571 | 785 → 887 | 810 → 917 | 836 → 1,122 | nr | nr | nr |
| E2-cooled-vane | gp | 230 | 643 | 1,043 → 1,047 | 1,069 → 1,071 | 1,090 → 1,220 | nr | nr | nr |
| E2-cooled-vane | conventional | 268 | 1,032 | nr | nr | nr | nr | nr | nr |
| N2-irradiation-capsule | pkgfn | 126 | 168 | 283 → 281 | 298 → 302 | 324 → 385 | 339 → 385 | 355 → 457 | 478 → 781 |
| N2-irradiation-capsule | bofn | 159 | 236 | 282 → 278 | 298 → 301 | 333 → 399 | 353 → 399 | 372 → 468 | 496 → 804 |
| N2-irradiation-capsule | gp | 117 | 266 | 307 → 304 | 322 → 326 | 350 → 405 | 366 → 405 | 380 → 487 | 521 → 838 |
| N2-irradiation-capsule | conventional | 193 | 220 | 271 → 269 | 377 → 381 | 377 → 480 | 392 → 480 | 397 → 558 | 530 → 898 |
| I3-patient-specific | pkgfn | 92 | 143 | 346 → 443 | 364 → 469 | 445 → 653 | 463 → 696 | 552 → 792 | 742 → 995 |
| I3-patient-specific | bofn | 128 | 221 | 404 → 314 | 426 → 334 | 499 → 512 | 520 → 556 | 629 → 666 | 824 → 890 |
| I3-patient-specific | gp | 83 | 245 | 483 → 454 | 498 → 476 | 554 → 652 | 570 → 690 | 652 → 772 | 841 → 949 |
| I3-patient-specific | conventional | 175 | 218 | 711 → 509 | 859 → 624 | 859 → 790 | 876 → 829 | 925 → 915 | 1,107 → 1,110 |
| N1-debris-filter | pkgfn | 134 | 278 | 389 → 376 | 408 → 403 | 484 → 612 | 585 → 1,335 | 585 → 1,335 | 826 → nr |
| N1-debris-filter | bofn | 212 | 304 | 380 → 352 | 403 → 378 | 476 → 587 | 571 → 1,349 | 571 → 1,511 | 832 → nr |
| N1-debris-filter | gp | 203 | 455 | 681 → 518 | 700 → 544 | 766 → 690 | 848 → 1,455 | 848 → 1,455 | 1,050 → nr |
| N1-debris-filter | conventional | 211 | 457 | 599 → 514 | 677 → 589 | 688 → 754 | 761 → 1,592 | 761 → 1,592 | 948 → nr |

"nr": the median seed is past the horizon. With 6 seeds a cell, these medians are rough; the grid's 12 seeds are in [`tables.md`](tables.md).

The values and the gates' own calendars, placeholder against real, are in [`compare_placeholder.md`](compare_placeholder.md).
<!-- CHANGED-END -->

### Thread 3's head: the grid ran on `2b3bc42`

Every campaign here (the grid, the placeholder comparison's real side and the variants) reads thread 3's matrix at
`2b3bc42`. Thread 3's head is now `2a570c9a` (05:47 UTC; DAL PR 645's check C7). Diffed here cell by cell, the two
have the same 143 rows, and they differ in the columns the twin reads in two rows only:

| Row | Column | `2b3bc42` (the campaigns) | `2a570c9a` (head) | What it moves in the twin |
|---|---|---|---|---|
| `I1-M05` (G3: static shear and tension of the porous structure, and shear fatigue) | `specimens` | 16 | 19 | nothing: design values take their specimen count from the part's tensile row, `I1-M02` |
| `I1-M05` | `cost_low_usd`, `cost_high_usd` | $1,900-21,000 | $2,200-23,700 | I1's G3 spend, +$300 to +$2,700 at a seed's pace; no day |
| `I3-T02` (G4: optical 3D scan of the test plates) | `cost_high_usd` | $2,400 | $8,000 | I3's G4 spend, up to +$5,600; no day |
| `I3-T02` | `byu_or_outside` | BYU | BYU+outside | nothing a campaign reports: the animation's station label and the row counts in [`stations.md`](stations.md) |

So no gate day moves, and spend moves by at most $5,600 in a campaign, against median spends of $1.3M-2.8M for the
vertical lab's arms on I1 and I3. The other differences are text the twin doesn't read: `notes` in 22 rows, `source`
in 25, `lab` in 19, `test` in 5, `standard` in 3 and `estimate_method` in 2 (sources and wording, for example E2's
PSM vane now "a proprietary nickel superalloy", and N1's cobalt planning limit 0.05 wt% in the notes). The polls in
[`sources/polls.md`](sources/polls.md) reached the same conclusion for the commits up to `26918c8`. The grid was not
rerun on the head (the request on byu-vcl PR 589, 23 December).

## Variants from the issue 569 synthesis

The DAL issue 569 synthesis ([DAL PR 645](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/645),
`market/cross-field/synthesis/`, "What it would take") asked for two variants, beside the grid and not replacing it.
Each has 12 seeds, paired with the grid's seeds 0-11. Every requirement is the grid's: the design-value rule (mean
less one standard deviation), E2's 500 h at 900 C and 200 MPa over three lots with the lot effect, I1's 0.13 wt%
oxygen after ten reuses, and thread 3's specimen counts and matrix (`2b3bc42`). [`variants.md`](variants.md) has every
gate per arm (median seed, 25th-75th percentile, seeds reaching), the paired changes, and the first-article and
design-value failures. The code is `twin/parts6/variants.py` (the runs) and `variants_report.py` (the tables).

**These ran on a runner without AVX-512** (an AMD EPYC 7763; [`runs/env_variants.json`](runs/env_variants.json)); the
grid's had it. In the campaigns checked here (E2's 12 seeds, I3's seed 0), the grid's code gives the standard GP's
and the conventional lab's campaigns field for field, and BOFN's too except E2's seeds 1 and 11 (counts and spend; no
gate day). pKGFN's differ, because its Monte Carlo uses numpy kernels
that numpy picks by CPU (`twin/repro.py`). So I1's variant is set against a control, pKGFN as in the grid rerun on this
runner, and E2's ten years against each campaign's own report at day 1,826. The relabeled code was also checked here:
E2's and I3's seed 0 in every arm give the same report, field for field, before (`e64cc79`) and after the labels
changed (8 of 8).

**Findings (simulated):**

- **I1: pKGFN with an acquisition that knows a failed tensile stops the set. It helps, but it isn't a clean fix.**
  The variant (`policies.PKGFN_TG`) counts no improvement in the samples where a set would fail its tensile screen
  and stop there, since such a set gets no measured margin. It qualifies I1 (G4) in 7 seeds of 12, against 3 for its
  control (4 in the grid). It passes the coupon screen in 9 against 6, and 6 seeds are approved (G5) against 3. Its
  median seed reaches G4 on day 1,517; the control's median seed misses the horizon. BOFN is still better: 9 seeds, day
  981 at the median seed in the grid. Seed by seed, 7 seeds do better, 3 worse and 2 the same:
  - Better: seeds 3 and 8 stop stalling, seeds 4, 9, 10 and 11 now qualify, and seed 7 now passes the screen but fails
    its design values.
  - Worse: seed 2, which the control qualifies on day 749, now stalls (654 of 675 sets stop after the tensile).
    Seed 0 falls short at the screen, and seed 1 qualifies 915 days later.
- **So the stall was mostly the acquisition, not the powder.** Two of the control's three stalled seeds (most sets
  stopped after the tensile) recover, and two of its three seeds whose best screen fell short qualify. The powder's
  own limit stays in one to three seeds of twelve in either version. There, the lab's estimate of the oxygen picked
  up per reuse runs 3-25 % above the truth, and its projection to ten reuses fails ASTM F3001's 0.13 wt% (control
  seeds 7, 10 and 11; variant seed 0).
- **What is left of the stall isn't powder reuse either.** Replays of the stalled seeds (control 3, 6 and 8; variant 2
  and 6) show 654-782 sets stopped after the tensile. About half of them are on fresh powder, their builds carry only
  0.001-0.003 wt% more oxygen than their lots, and they miss the elongation requirement by a median 29-33 %. The
  model's elongation node keeps predicting that such sets pass. The gate removes improvement only where the model
  itself predicts a failure, so it can't help where the model's predictions are wrong.
- **E2 over ten years: time is not the main limit.** With 3,652 days, G4 is reached in 4 seeds of 12 for pKGFN, 6
  for BOFN, 3 for the standard GP and 2 for the conventional lab. At day 1,826 of the same campaigns it was 2, 2, 0
  and 0. G5 is reached in 4, 4, 2 and 0. The median seed of every arm still misses G4, and every G4 after year five
  comes on day 2,080-3,536.
- **The extra years go into retries that mostly fail.** Programs started rise from 29 to 55 (pKGFN), 25 to 45 (BOFN),
  24 to 46 (standard GP) and 6 to 24 (conventional). Design-value sets fail 42, 34, 37 and 15 times over ten years,
  0.62-0.80 per program. First articles fail about as often as in the first five years (58 % for pKGFN, 72 % for
  BOFN). In every arm, 5 to 8 of the 12 campaigns end with a process locked (G2) and no design values in hand.
- **So E2's limit is the material against the requirement, as the synthesis said.** A ten-year horizon gives room for
  retries, and the retries mostly fail. Neither variant changes a requirement, and in the stand-in truth only 0.64 %
  of designs meet them all.

## Caveats

- **The I1 variant anticipates only the deterministic half of pKGFN's stop rule** (a tensile-level margin below
  -0.10 stops the set). The other half, which lets a set go on if the node GPs give it at least a 1 % chance once the
  part's own nodes have 15 sets, depends on the measured tensile, and the acquisition doesn't anticipate it.
- **A ten-year run is the five-year one only up to day 1,826.** Breakdowns up to day 2,326 are drawn as a five-year
  run draws them, and later ones on each station's own stream (`engine.DRAW_D`). A booking made before day 1,826 that
  runs past day 2,326 could in principle meet a breakdown that a five-year run doesn't draw. The checks found none.
  14 campaigns were run both ways on this runner: six conventional ones, E2's seed 0 in all four arms, BOFN's seeds 1
  and 11 and pKGFN's seeds 2 and 3. Their day-1,826 reports match field for field. The standard GP's and the
  conventional lab's 24 E2 campaigns also match the grid's records at day 1,826.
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
- **The conventional lab is PR 580's, with rules added for the new checks** (in `policies.Conventional._rule_x`:
  the oxidation, holes, rupture, oxygen, strut, wall, pressure-drop and envelope corrections, one at a time). One of
  them was a dead end and was fixed after the grid (N1's pressure drop; see the run history). One of PR 580's own
  loops is kept: a lot too light for a bars build makes it order the same lot again, forever if every lot comes out
  light. That stalls seed 4 of I1, N2 and I3 here (40 lots, no bars), as it does seeds 4 and 12 of P2, P4 and P5 in
  PR 580's grid. Its share of the conventional lab's failures here is 3 campaigns of 72.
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
| [`fig/beside_aerospace.png`](fig/beside_aerospace.png) | Days to G4 and G5 for the twelve parts of both waves and the four arms |
| [`fig/gates.png`](fig/gates.png), [`fig/curves.png`](fig/curves.png) | Calendar days to each gate, and the best measured coupon margin over time, per part and arm |
| [`compare_placeholder.md`](compare_placeholder.md) | What thread 1's and thread 3's files changed against the labeled placeholders: values, each gate's calendar, and the same campaigns paired seed by seed |
| [`fig/dag_<part>.png`](fig/), [`fig/dag_all.png`](fig/dag_all.png) | Each part's function network |
| [`fig/dag_floor_<part>.png`](fig/) | Each network beside PR 318's floor plan |
| [`stations.md`](stations.md) | Node → PR 318 station → DAL equipment → twin roles → gaps; who runs each of thread 3's rows |
| [`runs/runs.jsonl`](runs/runs.jsonl) | One line per campaign: gate days and dollars, every qualification process, counts, spend, the parts' own readings, the sources used, the commit, CPU seconds |
| [`runs/conventional_d914284.jsonl`](runs/conventional_d914284.jsonl) | The conventional lab's 72 campaigns before its N1 rule was fixed (replaced in `runs.jsonl` by the rerun at `35ae03d`) |
| [`runs/placeholder.jsonl`](runs/placeholder.jsonl) | The same code on the labeled placeholder matrix, seeds 0-5, for the comparison |
| [`variants.md`](variants.md) | The issue 569 synthesis's two variants beside the grid (I1's pKGFN knowing a failed tensile stops the set; E2 over ten years) and the relabel check, with every gate per arm, the paired changes and the failures |
| [`runs/i1_pkgfn_tg.jsonl`](runs/i1_pkgfn_tg.jsonl), [`runs/i1_pkgfn_runner.jsonl`](runs/i1_pkgfn_runner.jsonl) | I1's variant, seeds 0-11, and its control (pKGFN as in the grid, on the same runner) |
| [`runs/e2_ten_years.jsonl`](runs/e2_ten_years.jsonl) | E2's 48 campaigns over 3,652 days; each line keeps its report at day 1,826 (`at_draw_d`) |
| [`runs/relabel.jsonl`](runs/relabel.jsonl), [`runs/relabel_before.jsonl`](runs/relabel_before.jsonl) | E2 and I3, seed 0, every arm, after and before the labels changed |
| [`runs/e2_five_years_runner.jsonl`](runs/e2_five_years_runner.jsonl) | Four of E2's campaigns at five years on the variants' runner, which match the ten-year runs' day-1,826 reports |
| [`runs/i1_reuse_diag.json`](runs/i1_reuse_diag.json) | Replays of eight I1 campaigns: the reuse, oxygen and elongation of the sets that stop after their tensile and of those run through |
| [`runs/env_variants.json`](runs/env_variants.json) | The variants' runner's numerical set-up (no AVX-512) |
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
python -m twin.parts6.bench run --wave beyond --seeds 6 --workers 4 --file placeholder.jsonl \
    --src out/parts6-beyond/sources/placeholder                                     # runs/placeholder.jsonl
python -m twin.parts6.compare_beyond              # compare_placeholder.md
python -m twin.parts6.compare_beyond readme       # copies the tables into this README
python -m twin.parts6.variants run --workers 4     # the variants' runs (resumes), runs/*.jsonl above
python -m twin.parts6.variants report             # variants.md
```

To redo the conventional lab's rerun: move its lines out of `runs/runs.jsonl` and run the bench line above with
`--arms conventional` (72 campaigns, a few seconds).

## Commits read

| What | Where | Commit |
|---|---|---|
| The engine and #568's six | byu-vcl PR 580, `claude/issue-579-20261217-2131` | `27ca4d1` |
| The six parts and their field threads | DAL PR 630, `reference-parts/cross-field/ANCHORS_NEXT.md`; `energy/ANCHORS.md`, `medical-implants/ANCHORS.md`, `nuclear-fission/ANCHORS.md` | `91b692d`; `74b8cb1`, `d9554d5`, `d9014e4` |
| Thread 1: volumes, prices, value of a month | DAL PR 643, `claude/issue-636-20261223-0210`, `market/cross-field/part_volumes.csv` | `ae11b5c` (the campaigns' records); `9eb8c20` (the values in the tables) |
| Thread 3: qualification test matrix | DAL PR 642, `claude/issue-638-20261223-0210`, `qualification/cross-field/test_matrix.csv` | `2b3bc42` (every campaign); its head `2a570c9a` diffed against it (above) |
| Thread 2: E2's rebuilt vane (166 mm span, 247 mm chord, grade C) | DAL PR 641, `claude/issue-637-20261223-0210`, `assemblies/cross-field/` | `95775af` (as the synthesis read it) |
| The issue 569 synthesis: checks C2, C7 and C8, and "What it would take" | DAL PR 645, `claude/issue-569-20261223-0708`, `market/cross-field/synthesis/` | `fbbf961` |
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
- **04:45:** the grid finished (288 campaigns, 86 minutes on four workers) and was committed unchanged (`0031538`).
- **04:47:** the N1 rule fixed and the heat nodes retitled with the truth's HIP thresholds (`35ae03d`; the 35 tests
  of `test_parts6.py` and `test_parts6_beyond.py` pass, two of them new: the rule, and two of #568's campaigns against
  PR 580). The conventional lab's 72 campaigns were moved to `runs/conventional_d914284.jsonl` and rerun at `35ae03d`
  in 4 seconds. Only N1's changed: gate days in seeds 0, 1, 3, 6, 8 and 9, spend and counts alone in seeds 2, 4 and
  7. Every other part's campaigns match field for field.
- **04:47-05:36:** the placeholder comparison: seeds 0-5 of all six parts and four arms again (144 campaigns, code at
  `35ae03d`), on the labeled placeholder matrix instead of thread 3's.
- **05:10:** pKGFN's I1 campaigns traced in memory (no code change): seed 3's abandoned sets by reason, and seed 11's
  binding check (see the findings).
- **05:22:** thread 1's latest copy (`9eb8c20`) taken for the values. Both sibling branches had been still since
  04:10.
- **05:37:** P6's pKGFN campaign (seed 0) rerun on the final code: PR 580's gate days, counts and spend exactly,
  like the other three of the four checked.
- **07:53 (session 2, the issue 569 synthesis's requests on PR 589):** DAL PR 645 read at `fbbf961` (C2, C7, C8,
  "What it would take"); the grid is not rerun. **07:58:** thread 3's head `2a570c9a` diffed against `2b3bc42` (two
  rows' costs, one specimen count and one label; no gate day moves).
- **08:02 (`eaaecec`):** E2's and I3's labels; breakdowns past day 1,826 on each station's own stream (a ten-year
  run's day-1,826 report equals a five-year run's in six conventional campaigns); the variant `pkgfn_tg`. This runner
  is an AMD EPYC 7763 without AVX-512 ([`runs/env_variants.json`](runs/env_variants.json)); the conventional lab gives
  the grid's records here (6 of 6 checked).
- **08:03-09:09:** the variants' 80 campaigns on four workers (`variants.py`; 66 minutes), and the relabel check's 8 on
  `e64cc79` from a worktree. A ten-year E2 pKGFN campaign took 240-1,250 CPU-seconds.
- **08:17:** the relabel check's first half: on this runner the grid's code gives BOFN's, the standard GP's and the
  conventional lab's E2 and I3 seed-0 campaigns field for field, and not pKGFN's (I3's gate days move), hence the I1
  control. **08:38:** token re-minted.
- **09:11-09:21:** replays of eight I1 campaigns (`variants.py diag`); four five-year E2 runs on this runner give the
  ten-year runs' day-1,826 reports exactly, so the differences from the grid at day 1,826 are the machine's.
- **09:25:** [`variants.md`](variants.md) and this README. The builders were rerun (`dagfig`, `stations`, `report`,
  `compare_beyond`); only E2's and I3's network figures and two headings in `tables.md` change. 39 tests pass, 4 of
  them new: the labels, the ten-year run against the five-year one, the runs that keep no snapshot, and the variant's
  score.
