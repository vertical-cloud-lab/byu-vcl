# Six parts outside aerospace on the twin: benchmark tables

Every number here is simulated. 504 campaigns: 12 seeds per arm and part, a 1,826-day horizon (five years), no stopping rule. Days count from the day the money arrives; the vertical lab's facility is ready between day 60 and day 100 (drawn per seed). A cell is the median seed in bold, then the 25th-75th percentile across seeds and how many seeds reached the gate; "not reached" means later than the horizon. Gates: D1 print window; D2 coupon screen; D3 first article (FT-1); G1 feedstock accepted; G2 process locked; G3 design values in hand; G4 part qualified; G5 approved for flight or service.

Values: DAL market/cross-field/part_volumes.csv (thread 1, draft PR 643) at DAL commit 9eb8c20 (branch `claude/issue-636-20261223-0210`, issue 636).
Gates: DAL qualification/cross-field/test_matrix.csv (thread 3, draft PR 642) at DAL commit 2b3bc42 (branch `claude/issue-638-20261223-0210`, issue 638).
Code: the campaigns ran at `d914284` for pKGFN, BOFN, standard GP; `97ef29c` for random search, Sobol, random search (conventional lab); `35ae03d` for conventional lab. `runs/runs.jsonl` records each run's commit.

## Benchmark: days to G4 (part qualified) by part and arm

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | random search (vertical lab) | Sobol (vertical lab) | conventional lab | random search (conventional lab) |
|---|---|---|---|---|---|---|---|
| E1-h2-burner | **1,161** (1,003-1,466; 11/12) | **1,342** (1,183-1,566; 10/12) | **not reached** (1,240-not reached; 6/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 2/12) | **not reached** (not reached; 0/12) |
| I1-interbody-cage | **not reached** (1,412-not reached; 4/12) | **981** (802-not reached; 9/12) | **not reached** (1,388-not reached; 6/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |
| E2-cooled-vane | **not reached** (not reached; 1/12) | **not reached** (not reached; 2/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |
| N2-irradiation-capsule | **452** (420-467; 12/12) | **441** (396-506; 12/12) | **482** (420-506; 12/12) | **449** (430-475; 12/12) | **457** (381-512; 12/12) | **506** (480-566; 11/12) | **873** (693-1,153; 11/12) |
| I3-patient-specific | **627** (533-940; 12/12) | **658** (585-774; 12/12) | **682** (645-855; 12/12) | **691** (578-867; 12/12) | **715** (627-923; 12/12) | **760** (660-1,111; 11/12) | **1,437** (1,079-not reached; 8/12) |
| N1-debris-filter | **1,335** (1,138-not reached; 9/12) | **1,222** (987-1,550; 10/12) | **1,482** (1,140-not reached; 7/12) | **not reached** (1,509-not reached; 5/12) | **1,583** (1,109-not reached; 7/12) | **1,592** (1,275-not reached; 7/12) | **not reached** (not reached; 0/12) |

## Benchmark: days to G5 (approved for flight or service) by part and arm

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | random search (vertical lab) | Sobol (vertical lab) | conventional lab | random search (conventional lab) |
|---|---|---|---|---|---|---|---|
| E1-h2-burner | **not reached** (1,614-not reached; 5/12) | **not reached** (1,773-not reached; 4/12) | **not reached** (not reached; 3/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |
| I1-interbody-cage | **not reached** (1,604-not reached; 4/12) | **1,171** (982-not reached; 9/12) | **not reached** (1,558-not reached; 4/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |
| E2-cooled-vane | **not reached** (not reached; 1/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |
| N2-irradiation-capsule | **749** (648-825; 12/12) | **734** (603-842; 12/12) | **765** (606-843; 12/12) | **724** (629-820; 12/12) | **742** (579-845; 12/12) | **771** (694-949; 11/12) | **1,172** (1,036-1,344; 11/12) |
| I3-patient-specific | **825** (685-1,116; 12/12) | **870** (749-966; 12/12) | **874** (808-1,017; 12/12) | **857** (744-1,069; 11/12) | **899** (821-1,081; 12/12) | **997** (833-1,274; 11/12) | **not reached** (1,240-not reached; 6/12) |
| N1-debris-filter | **not reached** (not reached; 1/12) | **not reached** (not reached; 2/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |

## Benchmark across arms: the median part at every gate

Each cell is the median over the six parts of each part's median-seed days, with a part whose median seed misses the horizon counted as later than every other (so a row never goes backward), then how many parts' median seeds reached the gate.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 100 (6/6) | 340 (5/6) | 526 (5/6) | 551 (5/6) | 728 (5/6) | 1,088 (4/6) | 1,248 (4/6) | not reached (2/6) |
| BOFN (vertical lab) | 169 (6/6) | 328 (6/6) | 388 (6/6) | 415 (6/6) | 584 (6/6) | 968 (5/6) | 1,101 (5/6) | not reached (3/6) |
| standard GP (vertical lab) | 167 (6/6) | 610 (6/6) | 790 (6/6) | 815 (6/6) | 952 (6/6) | 1,542 (4/6) | not reached (3/6) | not reached (2/6) |
| random search (vertical lab) | 201 (6/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (2/6) | not reached (2/6) | not reached (2/6) |
| Sobol (vertical lab) | 193 (6/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (2/6) |
| conventional lab | 193 (6/6) | 770 (5/6) | 1,148 (4/6) | 1,226 (4/6) | not reached (3/6) | not reached (3/6) | not reached (3/6) | not reached (2/6) |
| random search (conventional lab) | 304 (5/6) | not reached (2/6) | not reached (2/6) | not reached (2/6) | not reached (2/6) | not reached (2/6) | not reached (2/6) | not reached (1/6) |

## Against random search, seed by seed

Each arm against random search in the same lab: the vertical lab's arms against random search there, the conventional lab's metallurgist against random search in the conventional lab. Seed s of every arm shares the seed's random numbers (the facility's ready day, the truth's draws), so the arms are paired by seed. A cell is the median over the seeds of the days random search took less the arm's (positive: the arm was sooner; a seed past the horizon counts at the horizon, so a difference with one is a bound), how many seeds the arm was sooner and later, and the two-sided sign test's p (ties dropped). Random search's own row is in the tables above. The model-based arms (pKGFN, BOFN, standard GP) are provisional: the twin's acquisition search was weak (byu-vcl issue 591).

### Days to G4 (part qualified) against random search

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | Sobol (vertical lab) | conventional lab |
|---|---|---|---|---|---|
| E1-h2-burner | **+665** (11 sooner, 0 later; p 0.00098) | **+484** (10 sooner, 0 later; p 0.002) | **+265** (6 sooner, 0 later; p 0.031) | **+0** (1 sooner, 0 later; p 1) | **+0** (2 sooner, 0 later; p 0.5) |
| I1-interbody-cage | **+0** (4 sooner, 0 later; p 0.12) | **+845** (9 sooner, 0 later; p 0.0039) | **+32** (6 sooner, 0 later; p 0.031) | **+0** (1 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) |
| E2-cooled-vane | **+0** (1 sooner, 0 later; p 1) | **+0** (2 sooner, 0 later; p 0.5) | **+0** (0 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) |
| N2-irradiation-capsule | **+1** (6 sooner, 6 later; p 1) | **-2** (6 sooner, 6 later; p 1) | **-16** (3 sooner, 9 later; p 0.15) | **+7** (8 sooner, 4 later; p 0.39) | **+252** (9 sooner, 1 later; p 0.021) |
| I3-patient-specific | **+38** (7 sooner, 5 later; p 0.77) | **+21** (8 sooner, 4 later; p 0.39) | **+8** (6 sooner, 6 later; p 1) | **+35** (7 sooner, 5 later; p 0.77) | **+582** (8 sooner, 3 later; p 0.23) |
| N1-debris-filter | **+214** (9 sooner, 1 later; p 0.021) | **+205** (10 sooner, 1 later; p 0.012) | **+40** (6 sooner, 3 later; p 0.51) | **+36** (6 sooner, 3 later; p 0.51) | **+234** (7 sooner, 0 later; p 0.016) |
| parts where the arm was sooner or later than random search (p < 0.05) | sooner on 2, later on 0, no clear difference on 4 | sooner on 3, later on 0, no clear difference on 3 | sooner on 2, later on 0, no clear difference on 4 | sooner on 0, later on 0, no clear difference on 6 | sooner on 2, later on 0, no clear difference on 4 |

### Days to G5 (approved for flight or service) against random search

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | Sobol (vertical lab) | conventional lab |
|---|---|---|---|---|---|
| E1-h2-burner | **+0** (5 sooner, 0 later; p 0.062) | **+0** (4 sooner, 0 later; p 0.12) | **+0** (3 sooner, 0 later; p 0.25) | **+0** (0 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) |
| I1-interbody-cage | **+0** (4 sooner, 0 later; p 0.12) | **+655** (9 sooner, 0 later; p 0.0039) | **+0** (4 sooner, 0 later; p 0.12) | **+0** (1 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) |
| E2-cooled-vane | **+0** (1 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) |
| N2-irradiation-capsule | **+1** (6 sooner, 6 later; p 1) | **-2** (6 sooner, 6 later; p 1) | **-16** (3 sooner, 9 later; p 0.15) | **+7** (8 sooner, 4 later; p 0.39) | **+252** (9 sooner, 1 later; p 0.021) |
| I3-patient-specific | **+38** (7 sooner, 5 later; p 0.77) | **+21** (8 sooner, 4 later; p 0.39) | **+8** (6 sooner, 6 later; p 1) | **+36** (7 sooner, 5 later; p 0.77) | **+574** (8 sooner, 3 later; p 0.23) |
| N1-debris-filter | **+0** (1 sooner, 0 later; p 1) | **+0** (2 sooner, 0 later; p 0.5) | **+0** (0 sooner, 1 later; p 1) | **+0** (1 sooner, 0 later; p 1) | **+0** (0 sooner, 0 later; p 1) |
| parts where the arm was sooner or later than random search (p < 0.05) | sooner on 0, later on 0, no clear difference on 6 | sooner on 1, later on 0, no clear difference on 5 | sooner on 0, later on 0, no clear difference on 6 | sooner on 0, later on 0, no clear difference on 6 | sooner on 1, later on 0, no clear difference on 5 |


## What the speed is worth

Speed-up: the conventional lab's median days over the arm's, geometric mean over the parts where both reached the gate. Value: months earlier than the conventional lab at the median seed times the part's value per month, summed over parts; where the conventional lab's median seed misses the horizon the months are counted to day 1,826 only (a lower bound, marked >=).

| Arm | seeds reaching G4 | seeds reaching G5 | speed-up to G4 | speed-up to G5 | value of reaching G4 sooner | value of reaching G5 sooner | spend to G5 (median part) | qualification programs, all five years (median part) |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 49/72 | 35/72 | 1.17x (n=3) | 1.12x (n=2) | >= $38.0M | $1.7M | $1,892k | $769k |
| BOFN (vertical lab) | 55/72 | 39/72 | 1.20x (n=3) | 1.10x (n=2) | >= $51.2M | >= $14.6M | $1,730k | $786k |
| standard GP (vertical lab) | 43/72 | 31/72 | 1.08x (n=3) | 1.07x (n=2) | $4.7M | $1.2M | $1,562k | $623k |
| random search (vertical lab) | 29/72 | 24/72 | 1.11x (n=2) | 1.11x (n=2) | $1.0M | $1.6M | $857k | $244k |
| Sobol (vertical lab) | 33/72 | 26/72 | 1.06x (n=3) | 1.07x (n=2) | $1.1M | $1.1M | $1,554k | $248k |
| conventional lab | 31/72 | 22/72 | - | - | - | - | $526k | $218k |
| random search (conventional lab) | 19/72 | 17/72 | 0.55x (n=2) | 0.66x (n=1) | $-8.7M | $-2.6M | $449k | $0k |

## E1-h2-burner: Hydrogen-ready premix burner tip; stand-in: Stuttgart micro-injector pilot (Inconel 718)

Value: $1,262k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 20,920 a year at $18k each (premix burner assemblies (one per combustor can, or per burner position in an annular combustor) made a year worldwide, new units plus replacements and rebuilt tips, any route). FT-1 piece: the whole injector tip at full size (19 tubes, 342 holes), D40.

Qualification program (thread 3): 26 rows, $666k-$3,376k; 3 powder lot(s) for G1; design values from 60 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **100** (72-221; 12/12) | **538** (468-608; 11/12) | **753** (508-1,150; 11/12) | **771** (531-1,168; 11/12) | **877** (663-1,259; 11/12) | **976** (791-1,335; 11/12) | **1,161** (1,003-1,466; 11/12) | **not reached** (1,614-not reached; 5/12) | $2,851k | 0 / 0 / 0 | - | 2 (G4) |
| BOFN (vertical lab) | **197** (142-248; 12/12) | **607** (511-635; 12/12) | **820** (648-964; 12/12) | **843** (679-990; 12/12) | **943** (841-1,128; 12/12) | **1,105** (967-1,317; 11/12) | **1,342** (1,183-1,566; 10/12) | **not reached** (1,773-not reached; 4/12) | $2,442k | 0 / 1 / 0 | - | 8 (G4) |
| standard GP (vertical lab) | **183** (125-252; 12/12) | **1,048** (665-1,512; 11/12) | **1,173** (762-1,553; 11/12) | **1,194** (785-1,575; 11/12) | **1,306** (896-1,664; 10/12) | **not reached** (1,003-not reached; 6/12) | **not reached** (1,240-not reached; 6/12) | **not reached** (not reached; 3/12) | $2,107k | 0 / 0 / 0 | - | 5 (G4) |
| random search (vertical lab) | **234** (205-253; 12/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | - | 0 / 0 / 0 | - | 10 (D1) |
| Sobol (vertical lab) | **212** (178-221; 12/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 0/12) | - | 0 / 0 / 0 | - | 10 (D1) |
| conventional lab | **200** (190-212; 12/12) | **1,646** (1,127-not reached; 9/12) | **1,692** (1,170-not reached; 9/12) | **1,774** (1,262-not reached; 7/12) | **not reached** (1,435-not reached; 5/12) | **not reached** (not reached; 2/12) | **not reached** (not reached; 2/12) | **not reached** (not reached; 0/12) | - | 0 / 0 / 0 | - | 11 (G1) |
| random search (conventional lab) | **447** (279-986; 12/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | - | 0 / 0 / 0 | - | 10 (D1) |

## I1-interbody-cage: Porous titanium interbody fusion cage; stand-in: Stryker Tritanium PL (Ti-6Al-4V ELI)

Value: $612k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 330,000 a year at $3k each (metal interbody cages implanted a year in the US, any route (printed share est. 40-80 %)). FT-1 piece: the whole cage at full size, 28 x 9 x 10 mm, T3 or D40.

Qualification program (thread 3): 30 rows, $199k-$1,058k; 3 powder lot(s) for G1; design values from 30 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **94** (74-161; 12/12) | **not reached** (429-not reached; 6/12) | **not reached** (504-not reached; 6/12) | **not reached** (534-not reached; 6/12) | **not reached** (721-not reached; 6/12) | **not reached** (1,230-not reached; 4/12) | **not reached** (1,412-not reached; 4/12) | **not reached** (1,604-not reached; 4/12) | $1,629k | 0 / 0 / 0 | - | 9 (G2) |
| BOFN (vertical lab) | **133** (79-197; 12/12) | **357** (339-392; 12/12) | **440** (403-616; 12/12) | **468** (427-640; 12/12) | **626** (586-774; 12/12) | **830** (634-not reached; 9/12) | **981** (802-not reached; 9/12) | **1,171** (982-not reached; 9/12) | $1,730k | 0 / 1 / 0 | >= 21.5 | 5 (G5) |
| standard GP (vertical lab) | **151** (99-171; 12/12) | **838** (615-1,175; 11/12) | **1,067** (937-1,373; 11/12) | **1,088** (961-1,400; 11/12) | **1,214** (1,092-1,581; 11/12) | **1,646** (1,241-not reached; 8/12) | **not reached** (1,388-not reached; 6/12) | **not reached** (1,558-not reached; 4/12) | $2,329k | 0 / 0 / 0 | - | 5 (G4) |
| random search (vertical lab) | **135** (101-170; 12/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | - | 0 / 0 / 0 | - | 8 (D1) |
| Sobol (vertical lab) | **174** (117-206; 12/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) | $2,353k | 0 / 0 / 0 | - | 2 (D1) |
| conventional lab | **165** (153-175; 12/12) | **not reached** (900-not reached; 4/12) | **not reached** (1,187-not reached; 4/12) | **not reached** (1,312-not reached; 4/12) | **not reached** (1,478-not reached; 4/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | - | 0 / 0 / 0 | - | 0 (D1) |
| random search (conventional lab) | **127** (102-168; 12/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | - | 0 / 0 / 0 | - | 5 (D1) |

## E2-cooled-vane: Cooled first-stage vane; stand-in: PSM's 501F-class row-1 vane (rebuilt to grade C in DAL PR 641: 166 mm span, 247 mm chord), beside the Siemens SGT-800 vane 1 (grade D) (gamma-prime nickel superalloy (IN939 / CM247LC class))

Value: $2,400k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 33,800 a year at $51k each (first-stage vane or nozzle segments made a year worldwide (sets x segments per set), new engines plus hot-gas-path replacements, any route; printed share today under 1 % (est.)). FT-1 piece: a trailing-edge coupon with the in-wall cooling (0.6-1 mm channels) and crack coupons, T3.

Qualification program (thread 3): 24 rows, $460k-$2,433k; 3 powder lot(s) for G1; design values from 20 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **250** (204-273; 12/12) | **382** (361-455; 12/12) | **685** (529-845; 12/12) | **715** (559-867; 12/12) | **878** (761-988; 12/12) | **not reached** (1,544-not reached; 4/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) | $2,631k | 2 / 1 / 0 | - | 8 (G2) |
| BOFN (vertical lab) | **271** (223-357; 12/12) | **520** (460-586; 12/12) | **745** (624-890; 11/12) | **769** (658-918; 11/12) | **919** (839-1,081; 11/12) | **not reached** (not reached; 2/12) | **not reached** (not reached; 2/12) | **not reached** (not reached; 0/12) | - | 4 / 1 / 0 | - | 1 (G2) |
| standard GP (vertical lab) | **309** (240-329; 12/12) | **811** (610-1,056; 12/12) | **1,062** (801-1,172; 11/12) | **1,087** (827-1,194; 11/12) | **1,255** (997-1,367; 11/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | - | 1 / 1 / 0 | - | 7 (G2) |
| random search (vertical lab) | **323** (235-535; 12/12) | **not reached** (894-not reached; 6/12) | **not reached** (1,528-not reached; 4/12) | **not reached** (1,552-not reached; 4/12) | **not reached** (not reached; 3/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | - | 0 / 0 / 0 | - | 7 (D2) |
| Sobol (vertical lab) | **281** (237-384; 12/12) | **not reached** (1,581-not reached; 4/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | - | 0 / 0 / 0 | - | 5 (D1) |
| conventional lab | **272** (246-290; 12/12) | **995** (878-1,441; 10/12) | **not reached** (1,537-not reached; 6/12) | **not reached** (1,657-not reached; 5/12) | **not reached** (not reached; 3/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | - | 1 / 0 / 0 | - | 11 (D3) |
| random search (conventional lab) | **not reached** (564-not reached; 6/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | - | 0 / 0 / 0 | - | 5 (D1) |

## N2-irradiation-capsule: Irradiation-test capsule; stand-in: ORNL LPBF 316H HFIR rabbit (316H stainless)

Value: $200k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 455 a year at $8k each (capsules inserted a year in US test reactors (HFIR, ATR, MITR), any route and alloy). FT-1 piece: the whole capsule at full size, 64 x 11 x 11 mm, T3.

Qualification program (thread 3): 20 rows, $132k-$846k; 2 powder lot(s) for G1; design values from 6 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **95** (55-173; 12/12) | **226** (125-252; 12/12) | **287** (259-301; 12/12) | **312** (289-319; 12/12) | **385** (372-408; 12/12) | **385** (372-408; 12/12) | **452** (420-467; 12/12) | **749** (648-825; 12/12) | $996k | 0 / 0 / 0 | 0.7 | 10 (G5) |
| BOFN (vertical lab) | **142** (91-184; 12/12) | **235** (211-239; 12/12) | **278** (262-289; 12/12) | **300** (283-313; 12/12) | **382** (346-418; 12/12) | **382** (346-418; 12/12) | **441** (396-506; 12/12) | **734** (603-842; 12/12) | $898k | 0 / 0 / 0 | 1.2 | 10 (G5) |
| standard GP (vertical lab) | **141** (98-183; 12/12) | **254** (209-294; 12/12) | **299** (270-331; 12/12) | **326** (292-353; 12/12) | **405** (371-443; 12/12) | **405** (371-443; 12/12) | **482** (420-506; 12/12) | **765** (606-843; 12/12) | $1,017k | 0 / 0 / 0 | 0.2 | 11 (G5) |
| random search (vertical lab) | **129** (88-158; 12/12) | **235** (165-251; 12/12) | **289** (259-311; 12/12) | **310** (285-338; 12/12) | **387** (377-414; 12/12) | **387** (377-414; 12/12) | **449** (430-475; 12/12) | **724** (629-820; 12/12) | $857k | 0 / 0 / 0 | 1.6 | 11 (G5) |
| Sobol (vertical lab) | **174** (76-207; 12/12) | **222** (213-274; 12/12) | **281** (262-322; 12/12) | **305** (283-352; 12/12) | **387** (338-445; 12/12) | **387** (338-445; 12/12) | **457** (381-512; 12/12) | **742** (579-845; 12/12) | $886k | 0 / 0 / 0 | 1.0 | 11 (G5) |
| conventional lab | **187** (178-193; 12/12) | **214** (207-220; 11/12) | **266** (250-272; 11/12) | **376** (358-387; 11/12) | **452** (431-485; 11/12) | **452** (431-485; 11/12) | **506** (480-566; 11/12) | **771** (694-949; 11/12) | $481k | 0 / 0 / 0 | - | 7 (G5) |
| random search (conventional lab) | **128** (89-171; 12/12) | **436** (179-812; 11/12) | **549** (325-913; 11/12) | **747** (543-1,045; 11/12) | **820** (638-1,111; 11/12) | **820** (638-1,111; 11/12) | **873** (693-1,153; 11/12) | **1,172** (1,036-1,344; 11/12) | $504k | 0 / 0 / 0 | -13.2 | 1 (G5) |

## I3-patient-specific: Patient-specific implant; stand-in: KLS Martin IPS mandible plate (Ti-6Al-4V ELI (K163579's printed plates are Ti-6Al-4V; its machined ones CP Ti))

Value: $281k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 2,250 a year at $8k each (patient-specific metal implants a year in the US, any maker (sum of the four indications)). FT-1 piece: the whole plate at full size, 89.6 x 29.9 x 2.5 mm, T3.

Qualification program (thread 3): 18 rows, $149k-$790k; 2 powder lot(s) for G1; design values from 30 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **103** (70-122; 12/12) | **203** (110-231; 12/12) | **284** (271-604; 12/12) | **308** (292-632; 12/12) | **492** (431-818; 12/12) | **534** (464-859; 12/12) | **627** (533-940; 12/12) | **825** (685-1,116; 12/12) | $872k | 0 / 0 / 0 | 5.7 | 10 (G5) |
| BOFN (vertical lab) | **108** (78-149; 12/12) | **209** (155-257; 12/12) | **314** (293-415; 12/12) | **334** (323-446; 12/12) | **511** (476-654; 12/12) | **552** (511-693; 12/12) | **658** (585-774; 12/12) | **870** (749-966; 12/12) | $852k | 0 / 0 / 0 | 4.2 | 5 (G5) |
| standard GP (vertical lab) | **109** (78-147; 12/12) | **239** (210-260; 12/12) | **407** (342-563; 12/12) | **425** (364-585; 12/12) | **564** (511-746; 12/12) | **599** (556-781; 12/12) | **682** (645-855; 12/12) | **874** (808-1,017; 12/12) | $922k | 0 / 0 / 0 | 4.0 | 8 (G5) |
| random search (vertical lab) | **170** (77-206; 12/12) | **227** (188-256; 12/12) | **343** (307-524; 12/12) | **376** (335-545; 12/12) | **567** (470-728; 12/12) | **612** (504-771; 12/12) | **691** (578-867; 12/12) | **857** (744-1,069; 11/12) | $724k | 1 / 0 / 0 | 4.6 | 2 (G5) |
| Sobol (vertical lab) | **152** (104-207; 12/12) | **210** (155-242; 12/12) | **316** (299-626; 12/12) | **347** (325-651; 12/12) | **564** (497-806; 12/12) | **614** (538-843; 12/12) | **715** (627-923; 12/12) | **899** (821-1,081; 12/12) | $934k | 0 / 0 / 0 | 3.2 | 1 (G5) |
| conventional lab | **165** (153-175; 12/12) | **213** (208-226; 11/12) | **351** (281-744; 11/12) | **463** (395-857; 11/12) | **631** (546-1,002; 11/12) | **671** (582-1,037; 11/12) | **760** (660-1,111; 11/12) | **997** (833-1,274; 11/12) | $571k | 0 / 0 / 0 | - | 0 (G5) |
| random search (conventional lab) | **176** (73-249; 12/12) | **347** (224-820; 12/12) | **830** (378-1,094; 12/12) | **1,036** (524-1,264; 11/12) | **1,146** (658-1,474; 10/12) | **1,173** (690-not reached; 9/12) | **1,437** (1,079-not reached; 8/12) | **not reached** (1,240-not reached; 6/12) | $395k | 0 / 0 / 0 | - | 11 (G5) |

## N1-debris-filter: Debris-filtering bottom nozzle; stand-in: Westinghouse AMBN (filter strip) (Inconel 718 (low-cobalt variant: placeholder))

Value: $1,050k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 19,030 a year at $8k each (bottom nozzles and lower tie plates loaded a year worldwide (one per fuel assembly), any route). FT-1 piece: a full-size filter strip, 8 x 3 cells, D40.

Qualification program (thread 3): 25 rows, $1,069k-$5,583k; 3 powder lot(s) for G1; design values from 20 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **100** (72-221; 12/12) | **298** (266-351; 12/12) | **367** (332-408; 12/12) | **387** (354-433; 12/12) | **579** (508-639; 12/12) | **1,201** (1,107-1,425; 11/12) | **1,335** (1,138-not reached; 9/12) | **not reached** (not reached; 1/12) | $2,155k | 0 / 0 / 0 | - | 5 (G4) |
| BOFN (vertical lab) | **197** (142-248; 12/12) | **298** (275-308; 12/12) | **337** (316-379; 12/12) | **362** (346-407; 12/12) | **543** (492-600; 12/12) | **1,183** (987-1,431; 11/12) | **1,222** (987-1,550; 10/12) | **not reached** (not reached; 2/12) | $2,411k | 0 / 0 / 0 | - | 10 (G4) |
| standard GP (vertical lab) | **185** (131-252; 12/12) | **408** (334-530; 12/12) | **518** (428-609; 12/12) | **544** (460-627; 12/12) | **690** (674-753; 12/12) | **1,438** (1,140-not reached; 9/12) | **1,482** (1,140-not reached; 7/12) | **not reached** (not reached; 0/12) | - | 0 / 0 / 0 | - | 5 (G4) |
| random search (vertical lab) | **232** (201-250; 12/12) | **606** (441-1,295; 12/12) | **651** (490-1,345; 12/12) | **676** (515-1,385; 12/12) | **794** (710-1,604; 11/12) | **not reached** (1,322-not reached; 6/12) | **not reached** (1,509-not reached; 5/12) | **not reached** (not reached; 1/12) | $2,244k | 0 / 0 / 0 | - | 5 (G3) |
| Sobol (vertical lab) | **211** (178-216; 12/12) | **694** (391-not reached; 8/12) | **753** (443-not reached; 8/12) | **781** (473-not reached; 8/12) | **962** (606-not reached; 8/12) | **1,583** (1,109-not reached; 7/12) | **1,583** (1,109-not reached; 7/12) | **not reached** (not reached; 1/12) | $2,174k | 0 / 0 / 0 | - | 4 (G4) |
| conventional lab | **200** (190-212; 12/12) | **544** (453-668; 10/12) | **603** (511-724; 10/12) | **678** (587-838; 10/12) | **800** (748-1,072; 10/12) | **1,592** (1,275-not reached; 7/12) | **1,592** (1,275-not reached; 7/12) | **not reached** (not reached; 0/12) | - | 0 / 0 / 0 | - | 5 (G4) |
| random search (conventional lab) | **432** (199-775; 12/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | - | 0 / 0 / 0 | - | 9 (D1) |

## Beside #568's six aerospace parts

The aerospace six are PR 580's grid as committed there (`out/parts6/summary.json`: 1008 campaigns, 24 seeds per arm and part, thread 3's aerospace matrix); this wave's six are the grid above (504 campaigns). Same engine, same arms, same horizon and facility; each wave's own thread 1 and thread 3 files. A cell is the median seed in bold, the 25th-75th percentile and how many seeds reached the gate.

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

## The parts' own nodes: what the campaigns read

| Arm | E2: bars sets with a rupture run-out at 1,000 h (median seed) | I1: error of the lab's oxygen-pickup estimate (median seed) | I3: patient parts within the envelope after G4 (median over the seeds reaching G4; the expected share) |
|---|---|---|---|
| pKGFN (vertical lab) | 23 | 7% | 90% of 20 (93% expected; 12 seeds) |
| BOFN (vertical lab) | 26 | 13% | 92% of 20 (94% expected; 12 seeds) |
| standard GP (vertical lab) | 17 | 13% | 95% of 20 (98% expected; 12 seeds) |
| random search (vertical lab) | 12 | 13% | 92% of 20 (98% expected; 12 seeds) |
| Sobol (vertical lab) | 16 | 13% | 92% of 20 (95% expected; 12 seeds) |
| conventional lab | 3 | 32% | 95% of 20 (93% expected; 11 seeds) |
| random search (conventional lab) | 1 | 13% | 95% of 20 (99% expected; 8 seeds) |
