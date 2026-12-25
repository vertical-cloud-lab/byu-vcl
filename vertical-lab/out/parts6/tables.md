# Six parts on the twin: benchmark tables

Every number here is simulated. 1008 campaigns: 24 seeds per arm and part, a 1,826-day horizon (five years), no stopping rule. Days count from the day the money arrives; the vertical lab's facility is ready between day 60 and day 100 (drawn per seed). A cell is the median seed in bold, then the 25th-75th percentile across seeds and how many seeds reached the gate; "not reached" means later than the horizon. Gates: D1 print window; D2 coupon screen; D3 first article (FT-1); G1 feedstock accepted; G2 process locked; G3 design values in hand; G4 part qualified; G5 approved for flight or service.

Values: DAL market/part_volumes.csv at DAL commit 1fa0c42 (branch `claude/issue-570-20261217-2131`, issue 570).
Gates: DAL qualification/test_matrix.csv (branch `claude/retry-issue-572-20261217-2207`, issue 572), at the DAL commit each part's campaigns ran on: 0270678 for P3-fuelnozzle; 0270678, a92010e for P1-injector, P2-tank, P4-pylonbracket, P5-kickbracket, P6-horn (`runs/runs.jsonl` records it run by run; `sources/sources.json` says what differs).

## Benchmark: days to G4 (part qualified) by part and arm

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | random search (vertical lab) | Sobol (vertical lab) | conventional lab | random search (conventional lab) |
|---|---|---|---|---|---|---|---|
| P1-injector | **797** (732-1,049; 23/24) | **832** (713-1,135; 21/24) | **870** (717-1,223; 21/24) | **909** (766-1,226; 22/24) | **799** (650-1,097; 22/24) | **1,502** (1,148-not reached; 14/24) | **not reached** (not reached; 4/24) |
| P2-tank | **608** (517-738; 24/24) | **538** (496-588; 24/24) | **592** (512-639; 24/24) | **598** (526-686; 24/24) | **626** (532-789; 24/24) | **716** (623-960; 22/24) | **1,540** (959-not reached; 14/24) |
| P3-fuelnozzle | **1,168** (744-1,427; 20/24) | **1,185** (833-not reached; 17/24) | **1,190** (963-not reached; 17/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 4/24) | **not reached** (not reached; 0/24) | **not reached** (not reached; 0/24) |
| P4-pylonbracket | **520** (482-600; 24/24) | **497** (445-608; 24/24) | **560** (492-632; 24/24) | **574** (493-686; 24/24) | **591** (495-768; 24/24) | **582** (537-642; 22/24) | **1,240** (808-not reached; 14/24) |
| P5-kickbracket | **430** (391-494; 24/24) | **429** (379-469; 24/24) | **455** (381-496; 24/24) | **408** (370-498; 24/24) | **436** (382-492; 24/24) | **539** (522-563; 22/24) | **663** (555-836; 24/24) |
| P6-horn | **492** (418-590; 24/24) | **508** (423-587; 23/24) | **508** (423-641; 24/24) | **1,290** (846-not reached; 18/24) | **1,407** (927-not reached; 16/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 2/24) |

## Benchmark: days to G5 (approved for flight or service) by part and arm

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | random search (vertical lab) | Sobol (vertical lab) | conventional lab | random search (conventional lab) |
|---|---|---|---|---|---|---|---|
| P1-injector | **866** (774-1,089; 23/24) | **894** (751-1,171; 21/24) | **915** (757-1,272; 21/24) | **946** (820-1,263; 22/24) | **848** (690-1,170; 21/24) | **1,543** (1,190-not reached; 14/24) | **not reached** (not reached; 4/24) |
| P2-tank | **667** (557-783; 24/24) | **577** (541-647; 24/24) | **642** (560-703; 24/24) | **667** (570-774; 24/24) | **700** (571-829; 24/24) | **792** (656-1,030; 22/24) | **1,578** (1,030-not reached; 14/24) |
| P3-fuelnozzle | **1,251** (840-1,551; 20/24) | **1,287** (936-not reached; 17/24) | **1,279** (1,039-not reached; 17/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 3/24) | **not reached** (not reached; 0/24) | **not reached** (not reached; 0/24) |
| P4-pylonbracket | **563** (519-652; 24/24) | **541** (485-653; 24/24) | **614** (526-673; 24/24) | **636** (531-742; 24/24) | **669** (534-810; 24/24) | **634** (572-715; 22/24) | **1,288** (895-not reached; 14/24) |
| P5-kickbracket | **1,159** (989-1,607; 19/24) | **1,154** (927-1,569; 20/24) | **1,185** (966-1,646; 20/24) | **1,112** (924-1,698; 19/24) | **1,164** (916-1,665; 20/24) | **1,326** (1,058-not reached; 17/24) | **1,398** (1,268-not reached; 17/24) |
| P6-horn | **510** (435-620; 24/24) | **522** (437-608; 23/24) | **527** (437-657; 24/24) | **1,319** (860-not reached; 18/24) | **1,429** (946-not reached; 16/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 2/24) |

## Benchmark across arms: the median part at every gate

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

## Against random search, seed by seed

Each arm against random search in the same lab: the vertical lab's arms against random search there, the conventional lab's metallurgist against random search in the conventional lab. Seed s of every arm shares the seed's random numbers (the facility's ready day, the truth's draws), so the arms are paired by seed. A cell is the median over the seeds of the days random search took less the arm's (positive: the arm was sooner; a seed past the horizon counts at the horizon, so a difference with one is a bound), how many seeds the arm was sooner and later, and the two-sided sign test's p (ties dropped). Random search's own row is in the tables above. The model-based arms (pKGFN, BOFN, standard GP) are provisional: the twin's acquisition search was weak (byu-vcl issue 591).

### Days to G4 (part qualified) against random search

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | Sobol (vertical lab) | conventional lab |
|---|---|---|---|---|---|
| P1-injector | **+103** (13 sooner, 11 later; p 0.84) | **+14** (13 sooner, 11 later; p 0.84) | **+74** (13 sooner, 11 later; p 0.84) | **+64** (15 sooner, 9 later; p 0.31) | **+63** (12 sooner, 2 later; p 0.013) |
| P2-tank | **-26** (11 sooner, 13 later; p 0.84) | **+66** (17 sooner, 7 later; p 0.064) | **+16** (13 sooner, 11 later; p 0.84) | **+17** (14 sooner, 10 later; p 0.54) | **+476** (19 sooner, 4 later; p 0.0026) |
| P3-fuelnozzle | **+455** (16 sooner, 4 later; p 0.012) | **+320** (15 sooner, 4 later; p 0.019) | **+302** (14 sooner, 4 later; p 0.031) | **+0** (3 sooner, 6 later; p 0.51) | **+0** (0 sooner, 0 later; p 1) |
| P4-pylonbracket | **+40** (15 sooner, 9 later; p 0.31) | **+60** (16 sooner, 7 later; p 0.093) | **+48** (15 sooner, 9 later; p 0.31) | **+19** (14 sooner, 10 later; p 0.54) | **+455** (19 sooner, 3 later; p 0.00086) |
| P5-kickbracket | **-6** (10 sooner, 14 later; p 0.54) | **+0** (12 sooner, 12 later; p 1) | **+0** (11 sooner, 11 later; p 1) | **-3** (10 sooner, 13 later; p 0.68) | **+102** (19 sooner, 5 later; p 0.0066) |
| P6-horn | **+755** (21 sooner, 3 later; p 0.00028) | **+736** (20 sooner, 4 later; p 0.0015) | **+735** (22 sooner, 2 later; p 3.6e-05) | **-32** (8 sooner, 13 later; p 0.38) | **+0** (6 sooner, 2 later; p 0.29) |
| parts where the arm was sooner or later than random search (p < 0.05) | sooner on 2, later on 0, no clear difference on 4 | sooner on 2, later on 0, no clear difference on 4 | sooner on 2, later on 0, no clear difference on 4 | sooner on 0, later on 0, no clear difference on 6 | sooner on 4, later on 0, no clear difference on 2 |

### Days to G5 (approved for flight or service) against random search

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | Sobol (vertical lab) | conventional lab |
|---|---|---|---|---|---|
| P1-injector | **+103** (13 sooner, 11 later; p 0.84) | **+14** (13 sooner, 11 later; p 0.84) | **+74** (13 sooner, 11 later; p 0.84) | **+64** (15 sooner, 9 later; p 0.31) | **+63** (12 sooner, 2 later; p 0.013) |
| P2-tank | **-26** (11 sooner, 13 later; p 0.84) | **+66** (17 sooner, 7 later; p 0.064) | **+16** (13 sooner, 11 later; p 0.84) | **+17** (14 sooner, 10 later; p 0.54) | **+476** (19 sooner, 4 later; p 0.0026) |
| P3-fuelnozzle | **+392** (16 sooner, 4 later; p 0.012) | **+306** (15 sooner, 4 later; p 0.019) | **+261** (14 sooner, 4 later; p 0.031) | **+0** (2 sooner, 6 later; p 0.29) | **+0** (0 sooner, 0 later; p 1) |
| P4-pylonbracket | **+40** (15 sooner, 9 later; p 0.31) | **+59** (16 sooner, 7 later; p 0.093) | **+48** (15 sooner, 9 later; p 0.31) | **+19** (14 sooner, 10 later; p 0.54) | **+455** (19 sooner, 3 later; p 0.00086) |
| P5-kickbracket | **+0** (8 sooner, 11 later; p 0.65) | **+0** (10 sooner, 10 later; p 1) | **+0** (8 sooner, 10 later; p 0.81) | **+0** (9 sooner, 11 later; p 0.82) | **+34** (15 sooner, 3 later; p 0.0075) |
| P6-horn | **+755** (21 sooner, 3 later; p 0.00028) | **+736** (20 sooner, 4 later; p 0.0015) | **+735** (22 sooner, 2 later; p 3.6e-05) | **-26** (8 sooner, 13 later; p 0.38) | **+0** (6 sooner, 2 later; p 0.29) |
| parts where the arm was sooner or later than random search (p < 0.05) | sooner on 2, later on 0, no clear difference on 4 | sooner on 2, later on 0, no clear difference on 4 | sooner on 2, later on 0, no clear difference on 4 | sooner on 0, later on 0, no clear difference on 6 | sooner on 4, later on 0, no clear difference on 2 |


## What the speed is worth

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

## P1-injector: NASA 1.2K LOX/GH2 shear-coax injector PC020 (Inconel 625)

Value: $591k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 900 a year at $52k each (main injectors built a year (one per engine), Western launch industry, any route; 40-70% printed today (est.)). FT-1 piece: face core, 36 mm, D40 plate (PRINT_FIRST #5).

Qualification program (thread 3): 29 rows, $354k-$1,848k; 5 powder lot(s) for G1; design values from 100 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **132** (86-224; 24/24) | **256** (220-284; 24/24) | **408** (349-665; 24/24) | **430** (368-685; 24/24) | **589** (530-806; 24/24) | **607** (559-826; 24/24) | **797** (732-1,049; 23/24) | **866** (774-1,089; 23/24) | $1,751k | 1 / 0 / 0 | 22.3 | 5 (G5) |
| BOFN (vertical lab) | **186** (92-225; 24/24) | **257** (237-287; 24/24) | **380** (317-552; 24/24) | **399** (345-580; 24/24) | **560** (521-759; 24/24) | **597** (547-803; 24/24) | **832** (713-1,135; 21/24) | **894** (751-1,171; 21/24) | $2,022k | 2 / 0 / 0 | 21.3 | 5 (G5) |
| standard GP (vertical lab) | **202** (106-227; 24/24) | **256** (212-306; 24/24) | **475** (369-612; 24/24) | **492** (390-649; 24/24) | **617** (521-817; 24/24) | **636** (551-846; 24/24) | **870** (717-1,223; 21/24) | **915** (757-1,272; 21/24) | $1,643k | 1 / 0 / 0 | 20.6 | 10 (G5) |
| random search (vertical lab) | **213** (189-225; 24/24) | **265** (234-289; 24/24) | **535** (342-756; 24/24) | **560** (362-780; 24/24) | **707** (524-926; 24/24) | **732** (562-957; 24/24) | **909** (766-1,226; 22/24) | **946** (820-1,263; 22/24) | $1,878k | 2 / 0 / 0 | 19.6 | 19 (G5) |
| Sobol (vertical lab) | **207** (155-222; 24/24) | **260** (233-298; 24/24) | **381** (322-585; 24/24) | **401** (340-612; 24/24) | **575** (463-773; 24/24) | **604** (489-812; 24/24) | **799** (650-1,097; 22/24) | **848** (690-1,170; 21/24) | $1,648k | 1 / 0 / 0 | 22.8 | 8 (G5) |
| conventional lab | **203** (192-211; 24/24) | **562** (532-609; 24/24) | **690** (624-990; 23/24) | **855** (734-1,100; 23/24) | **1,022** (869-1,243; 23/24) | **1,065** (888-1,268; 23/24) | **1,502** (1,148-not reached; 14/24) | **1,543** (1,190-not reached; 14/24) | $955k | 1 / 0 / 0 | - | 21 (G5) |
| random search (conventional lab) | **304** (187-491; 24/24) | **593** (289-1,078; 24/24) | **not reached** (866-not reached; 11/24) | **not reached** (1,083-not reached; 11/24) | **not reached** (1,189-not reached; 10/24) | **not reached** (1,206-not reached; 10/24) | **not reached** (not reached; 4/24) | **not reached** (not reached; 4/24) | $764k | 1 / 0 / 0 | - | 6 (D2) |

## P2-tank: SDL / Velo3D half-ESPA propellant tank (Ti-6Al-4V)

Value: $148k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 85 a year at $60k each (liquid-propellant tanks a year for ESPA-class and smaller spacecraft (CubeSats to about 180 kg), any route). FT-1 piece: wall and vane coupon, T3 plate (PRINT_FIRST #6).

Qualification program (thread 3): 28 rows, $258k-$1,193k; 3 powder lot(s) for G1; design values from 30 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **107** (70-199; 24/24) | **272** (256-297; 24/24) | **362** (312-537; 24/24) | **384** (333-555; 24/24) | **512** (439-664; 24/24) | **556** (466-692; 24/24) | **608** (517-738; 24/24) | **667** (557-783; 24/24) | $1,125k | 0 / 0 / 0 | 4.1 | 16 (G5) |
| BOFN (vertical lab) | **99** (59-138; 24/24) | **271** (246-294; 24/24) | **321** (297-343; 24/24) | **345** (318-368; 24/24) | **462** (429-486; 24/24) | **491** (456-525; 24/24) | **538** (496-588; 24/24) | **577** (541-647; 24/24) | $874k | 0 / 0 / 0 | 7.0 | 2 (G5) |
| standard GP (vertical lab) | **112** (72-163; 24/24) | **290** (255-314; 24/24) | **356** (320-387; 24/24) | **375** (339-411; 24/24) | **509** (442-557; 24/24) | **542** (469-586; 24/24) | **592** (512-639; 24/24) | **642** (560-703; 24/24) | $1,012k | 0 / 0 / 0 | 4.9 | 12 (G5) |
| random search (vertical lab) | **156** (71-193; 24/24) | **298** (249-328; 24/24) | **369** (322-465; 24/24) | **393** (344-489; 24/24) | **516** (444-604; 24/24) | **547** (482-633; 24/24) | **598** (526-686; 24/24) | **667** (570-774; 24/24) | $960k | 0 / 0 / 0 | 4.1 | 12 (G5) |
| Sobol (vertical lab) | **163** (132-216; 24/24) | **283** (256-312; 24/24) | **347** (318-547; 24/24) | **370** (342-572; 24/24) | **509** (457-711; 24/24) | **554** (487-743; 24/24) | **626** (532-789; 24/24) | **700** (571-829; 24/24) | $1,269k | 0 / 0 / 0 | 3.0 | 4 (G5) |
| conventional lab | **164** (157-175; 24/24) | **227** (218-280; 22/24) | **344** (295-669; 22/24) | **497** (452-769; 22/24) | **620** (553-869; 22/24) | **664** (582-896; 22/24) | **716** (623-960; 22/24) | **792** (656-1,030; 22/24) | $712k | 0 / 0 / 0 | - | 11 (G5) |
| random search (conventional lab) | **173** (71-229; 24/24) | **857** (306-not reached; 18/24) | **1,154** (477-not reached; 17/24) | **1,386** (702-not reached; 14/24) | **1,475** (848-not reached; 14/24) | **1,499** (892-not reached; 14/24) | **1,540** (959-not reached; 14/24) | **1,578** (1,030-not reached; 14/24) | $692k | 0 / 0 / 0 | -25.8 | 17 (G5) |

## P3-fuelnozzle: GE LEAP fuel nozzle tip (print proxy: Delavan nozzle tip exit end) (CoCr (Co-28Cr-6Mo))

Value: $428k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 42,000 a year at $2k each (LEAP fuel nozzle tips made a year (new engines plus spares and work in progress); all printed). FT-1 piece: Delavan exit end, 34 x 34 x 15 mm on D40 (or the LEAP tip at 0.395x).

Qualification program (thread 3): 24 rows, $870k-$4,289k; 10 powder lot(s) for G1; design values from 300 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **208** (87-229; 24/24) | **335** (302-368; 24/24) | **844** (463-994; 24/24) | **877** (494-1,032; 24/24) | **1,037** (637-1,193; 24/24) | **1,069** (659-1,236; 24/24) | **1,168** (744-1,427; 20/24) | **1,251** (840-1,551; 20/24) | $3,841k | 2 / 0 / 0 | >= 18.9 | 23 (G5) |
| BOFN (vertical lab) | **197** (91-235; 24/24) | **380** (327-479; 24/24) | **711** (464-1,116; 24/24) | **756** (506-1,166; 24/24) | **918** (675-1,310; 24/24) | **953** (709-1,377; 21/24) | **1,185** (833-not reached; 17/24) | **1,287** (936-not reached; 17/24) | $3,791k | 2 / 0 / 0 | >= 17.7 | 3 (G5) |
| standard GP (vertical lab) | **202** (106-229; 24/24) | **457** (380-546; 24/24) | **837** (689-1,095; 24/24) | **880** (719-1,134; 24/24) | **1,011** (855-1,271; 24/24) | **1,038** (880-1,299; 22/24) | **1,190** (963-not reached; 17/24) | **1,279** (1,039-not reached; 17/24) | $3,490k | 1 / 1 / 0 | >= 18.0 | 10 (G5) |
| random search (vertical lab) | **213** (179-223; 24/24) | **602** (372-1,224; 21/24) | **1,543** (661-not reached; 16/24) | **1,577** (710-not reached; 16/24) | **1,728** (838-not reached; 14/24) | **not reached** (1,313-not reached; 9/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 6/24) | $2,546k | 0 / 0 / 0 | - | 5 (G2) |
| Sobol (vertical lab) | **203** (144-219; 24/24) | **1,055** (637-1,364; 20/24) | **not reached** (1,387-not reached; 8/24) | **not reached** (1,426-not reached; 8/24) | **not reached** (1,579-not reached; 8/24) | **not reached** (not reached; 4/24) | **not reached** (not reached; 4/24) | **not reached** (not reached; 3/24) | $2,236k | 1 / 0 / 0 | - | 22 (D2) |
| conventional lab | **204** (192-213; 24/24) | **not reached** (1,378-not reached; 10/24) | **not reached** (not reached; 4/24) | **not reached** (not reached; 2/24) | **not reached** (not reached; 1/24) | **not reached** (not reached; 0/24) | **not reached** (not reached; 0/24) | **not reached** (not reached; 0/24) | - | 0 / 0 / 0 | - | 13 (D1) |
| random search (conventional lab) | **317** (187-499; 24/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 2/24) | **not reached** (not reached; 2/24) | **not reached** (not reached; 2/24) | **not reached** (not reached; 2/24) | **not reached** (not reached; 0/24) | **not reached** (not reached; 0/24) | - | 0 / 0 / 0 | - | 14 (D1) |

## P4-pylonbracket: Arconic A350 XWB pylon bracket (Ti-6Al-4V)

Value: $69k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 530 a year at $2k each (printed titanium brackets and fittings installed a year on the A350 and 787 (documented part types only)). FT-1 piece: 0.292x on D40, or a full-size section.

Qualification program (thread 3): 17 rows, $120k-$843k; 3 powder lot(s) for G1; design values from 90 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **107** (70-199; 24/24) | **272** (256-297; 24/24) | **330** (304-378; 24/24) | **348** (319-397; 24/24) | **447** (413-513; 24/24) | **484** (447-552; 24/24) | **520** (482-600; 24/24) | **563** (519-652; 24/24) | $727k | 0 / 0 / 0 | 2.4 | 17 (G5) |
| BOFN (vertical lab) | **99** (59-138; 24/24) | **271** (246-294; 24/24) | **327** (292-366; 24/24) | **351** (316-385; 24/24) | **422** (384-504; 24/24) | **456** (413-559; 24/24) | **497** (445-608; 24/24) | **541** (485-653; 24/24) | $652k | 0 / 0 / 0 | 3.1 | 17 (G5) |
| standard GP (vertical lab) | **112** (72-163; 24/24) | **290** (255-314; 24/24) | **364** (342-385; 24/24) | **389** (357-406; 24/24) | **481** (432-541; 24/24) | **516** (461-592; 24/24) | **560** (492-632; 24/24) | **614** (526-673; 24/24) | $727k | 0 / 0 / 0 | 0.7 | 11 (G5) |
| random search (vertical lab) | **156** (71-193; 24/24) | **298** (249-328; 24/24) | **366** (331-493; 24/24) | **391** (360-518; 24/24) | **483** (435-599; 24/24) | **524** (463-638; 24/24) | **574** (493-686; 24/24) | **636** (531-742; 24/24) | $709k | 0 / 0 / 0 | -0.0 | 12 (G5) |
| Sobol (vertical lab) | **163** (132-216; 24/24) | **283** (256-312; 24/24) | **359** (307-532; 24/24) | **386** (333-563; 24/24) | **487** (420-684; 24/24) | **528** (456-723; 24/24) | **591** (495-768; 24/24) | **669** (534-810; 24/24) | $980k | 0 / 0 / 0 | -1.1 | 4 (G5) |
| conventional lab | **164** (157-175; 24/24) | **227** (218-280; 22/24) | **299** (291-349; 22/24) | **431** (424-470; 22/24) | **491** (472-545; 22/24) | **532** (503-591; 22/24) | **582** (537-642; 22/24) | **634** (572-715; 22/24) | $366k | 0 / 0 / 0 | - | 7 (G5) |
| random search (conventional lab) | **173** (71-229; 24/24) | **857** (306-not reached; 18/24) | **916** (409-not reached; 17/24) | **1,103** (626-not reached; 15/24) | **1,165** (697-not reached; 14/24) | **1,199** (739-not reached; 14/24) | **1,240** (808-not reached; 14/24) | **1,288** (895-not reached; 14/24) | $459k | 0 / 0 / 0 | -21.5 | 22 (G5) |

## P5-kickbracket: F-22 cockpit kick-panel bracket (Ti-6Al-4V (was aluminum))

Value: $547k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 5,000 a year at $2k each (printed metal spare parts a year for US military aircraft (est.)). FT-1 piece: whole part at 0.6x, T3 (PRINT_FIRST #10).

Qualification program (thread 3): 15 rows, $83k-$497k; 3 powder lot(s) for G1; design values from 30 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **107** (70-199; 24/24) | **238** (143-260; 24/24) | **288** (265-313; 24/24) | **315** (289-340; 24/24) | **383** (357-425; 24/24) | **430** (391-494; 24/24) | **430** (391-494; 24/24) | **1,159** (989-1,607; 19/24) | $967k | 0 / 0 / 0 | 5.5 | 8 (G5) |
| BOFN (vertical lab) | **99** (59-138; 24/24) | **229** (155-252; 24/24) | **292** (260-317; 24/24) | **318** (278-341; 24/24) | **389** (340-415; 24/24) | **429** (379-469; 24/24) | **429** (379-469; 24/24) | **1,154** (927-1,569; 20/24) | $813k | 0 / 0 / 0 | 5.7 | 17 (G5) |
| standard GP (vertical lab) | **112** (72-163; 24/24) | **246** (176-270; 24/24) | **311** (276-339; 24/24) | **336** (295-364; 24/24) | **405** (349-433; 24/24) | **455** (381-496; 24/24) | **455** (381-496; 24/24) | **1,185** (966-1,646; 20/24) | $1,004k | 0 / 0 / 0 | 4.6 | 8 (G5) |
| random search (vertical lab) | **156** (71-193; 24/24) | **217** (148-250; 24/24) | **293** (253-342; 24/24) | **315** (273-360; 24/24) | **370** (331-439; 24/24) | **408** (370-498; 24/24) | **408** (370-498; 24/24) | **1,112** (924-1,698; 19/24) | $974k | 0 / 0 / 0 | 7.0 | 23 (G5) |
| Sobol (vertical lab) | **163** (132-216; 24/24) | **236** (182-265; 24/24) | **294** (257-328; 24/24) | **319** (284-351; 24/24) | **391** (346-433; 24/24) | **436** (382-492; 24/24) | **436** (382-492; 24/24) | **1,164** (916-1,665; 20/24) | $1,042k | 0 / 0 / 0 | 5.3 | 8 (G5) |
| conventional lab | **164** (157-175; 24/24) | **227** (217-234; 22/24) | **302** (294-319; 22/24) | **460** (449-472; 22/24) | **499** (482-510; 22/24) | **539** (522-563; 22/24) | **539** (522-563; 22/24) | **1,326** (1,058-not reached; 17/24) | $264k | 0 / 0 / 0 | - | 8 (G5) |
| random search (conventional lab) | **173** (71-229; 24/24) | **240** (151-385; 24/24) | **362** (293-594; 24/24) | **574** (484-770; 24/24) | **609** (514-800; 24/24) | **663** (555-836; 24/24) | **663** (555-836; 24/24) | **1,398** (1,268-not reached; 17/24) | $287k | 0 / 0 / 0 | -2.3 | 22 (G5) |

## P6-horn: PolarCube 118.75 GHz corrugated feed horn (AlSi10Mg (toward the 319 family, DAL issue 279))

Value: $73k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 2,440 a year at $4k each (feed horns built a year for satellites, any route (Starlink-type phased arrays excluded)). FT-1 piece: aperture end, 17 x 17 x 14 mm on D40 (PRINT_FIRST #1).

Qualification program (thread 3): 17 rows, $51k-$188k; 1 powder lot(s) for G1; design values from 12 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **171** (81-212; 24/24) | **247** (234-268; 24/24) | **380** (328-452; 24/24) | **394** (337-463; 24/24) | **421** (352-483; 24/24) | **425** (356-492; 24/24) | **492** (418-590; 24/24) | **510** (435-620; 24/24) | $210k | 1 / 0 / 0 | >= 43.2 | 18 (G5) |
| BOFN (vertical lab) | **175** (112-212; 24/24) | **254** (238-280; 24/24) | **382** (321-441; 24/24) | **400** (339-460; 24/24) | **417** (365-490; 24/24) | **424** (368-500; 24/24) | **508** (423-587; 23/24) | **522** (437-608; 23/24) | $204k | 1 / 0 / 0 | >= 42.8 | 6 (G5) |
| standard GP (vertical lab) | **175** (81-262; 24/24) | **248** (204-285; 24/24) | **374** (316-538; 24/24) | **389** (333-551; 24/24) | **403** (353-573; 24/24) | **410** (358-577; 24/24) | **508** (423-641; 24/24) | **527** (437-657; 24/24) | $209k | 1 / 0 / 0 | >= 42.7 | 3 (G5) |
| random search (vertical lab) | **132** (82-197; 24/24) | **378** (285-575; 24/24) | **1,069** (621-1,254; 22/24) | **1,091** (642-1,278; 22/24) | **1,112** (664-1,299; 22/24) | **1,151** (747-1,505; 20/24) | **1,290** (846-not reached; 18/24) | **1,319** (860-not reached; 18/24) | $275k | 2 / 0 / 0 | >= 16.7 | 14 (G5) |
| Sobol (vertical lab) | **163** (126-213; 24/24) | **405** (258-936; 22/24) | **1,200** (546-1,622; 19/24) | **1,223** (564-1,643; 19/24) | **1,245** (579-1,663; 19/24) | **1,346** (854-not reached; 16/24) | **1,407** (927-not reached; 16/24) | **1,429** (946-not reached; 16/24) | $267k | 2 / 0 / 0 | >= 13.0 | 13 (G5) |
| conventional lab | **441** (365-553; 24/24) | **620** (509-777; 21/24) | **807** (632-1,094; 21/24) | **835** (652-1,109; 21/24) | **872** (675-1,125; 21/24) | **not reached** (1,502-not reached; 7/24) | **not reached** (not reached; 6/24) | **not reached** (not reached; 6/24) | $163k | 2 / 4 / 0 | - | 3 (G2) |
| random search (conventional lab) | **141** (84-279; 24/24) | **not reached** (905-not reached; 10/24) | **not reached** (1,357-not reached; 7/24) | **not reached** (1,409-not reached; 7/24) | **not reached** (1,429-not reached; 7/24) | **not reached** (not reached; 4/24) | **not reached** (not reached; 2/24) | **not reached** (not reached; 2/24) | $83k | 0 / 0 / 0 | - | 13 (D1) |

