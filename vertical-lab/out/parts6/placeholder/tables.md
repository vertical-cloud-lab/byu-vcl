# Six parts on the twin: benchmark tables

Every number here is simulated. 48 campaigns: 2 seeds per arm and part, a 1,826-day horizon (five years), no stopping rule. Days count from the day the money arrives; the vertical lab's facility is ready between day 60 and day 100 (drawn per seed). A cell is the median seed in bold, then the 25th-75th percentile across seeds and how many seeds reached the gate; "not reached" means later than the horizon. Gates: G1 print window; G2 coupon allowables; G3 first article; G4 qualified.

Values: placeholders (labeled PH1/PH3 in network.py).
Gates: placeholders (labeled PH1/PH3 in network.py).

## Benchmark: days to G4 (qualified) by part and arm

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| P1-injector | **578** (539-616; 2/2) | **1,137** (828-1,446; 2/2) | **762** (737-786; 2/2) | **not reached** (--not reached; 1/2) |
| P2-tank | **502** (476-528; 2/2) | **523** (489-558; 2/2) | **881** (819-943; 2/2) | **649** (639-659; 2/2) |
| P3-fuelnozzle | **787** (673-901; 2/2) | **802** (679-925; 2/2) | **582** (512-651; 2/2) | **not reached** (--not reached; 1/2) |
| P4-pylonbracket | **611** (568-654; 2/2) | **518** (489-548; 2/2) | **783** (673-893; 2/2) | **710** (688-732; 2/2) |
| P5-kickbracket | **582** (561-603; 2/2) | **498** (484-513; 2/2) | **622** (561-682; 2/2) | **621** (610-632; 2/2) |
| P6-horn | **872** (729-1,015; 2/2) | **713** (563-863; 2/2) | **681** (525-837; 2/2) | **1,367** (1,331-1,403; 2/2) |

## Benchmark across arms: the median part at every gate

Each cell is the median over the six parts of the part's median-seed days (parts whose median seed reached the gate / 6). Parts that never reach a gate are left out of that cell's median, so read it with the count.

| Arm | G1 print window | G2 coupon allowables | G3 first article | G4 qualified |
|---|---|---|---|---|
| pKGFN (vertical lab) | 82 (6/6) | 323 (6/6) | 389 (6/6) | 597 (6/6) |
| BOFN (vertical lab) | 134 (6/6) | 307 (6/6) | 373 (6/6) | 618 (6/6) |
| standard GP (vertical lab) | 144 (6/6) | 431 (6/6) | 521 (6/6) | 721 (6/6) |
| conventional lab | 193 (6/6) | 423 (6/6) | 602 (6/6) | 680 (4/6) |

## What the speed is worth

Speed-up: the conventional lab's median days over the arm's, geometric mean over the parts where both reached the gate. Value: months earlier than the conventional lab at the median seed times the part's value per month, summed over parts; where the conventional lab's median seed misses the horizon the months are counted to day 1,826 only (a lower bound, marked >=).

| Arm | seeds reaching G4 | seeds reaching G4 | speed-up to G4 | speed-up to G4 | value of reaching G4 sooner | value of reaching G4 sooner | spend to G4 (median part) | of which qualification |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 12/12 | 12/12 | 1.26x (n=4) | 1.26x (n=4) | >= $180.8M | >= $180.8M | $568k | $0k |
| BOFN (vertical lab) | 12/12 | 12/12 | 1.42x (n=4) | 1.42x (n=4) | >= $177.4M | >= $177.4M | $543k | $0k |
| standard GP (vertical lab) | 12/12 | 12/12 | 1.08x (n=4) | 1.08x (n=4) | >= $215.1M | >= $215.1M | $684k | $0k |
| conventional lab | 10/12 | 10/12 | - | - | - | - | $167k | $0k |

## P1-injector: NASA 1.2K LOX/GH2 shear-coax injector PC020 (Inconel 625)

Value: $60k a month earlier (placeholder: a month of sales (volume x price / 12)); 12 a year at $60k each. FT-1 piece: face core, 36 mm, D40 plate (PRINT_FIRST #5).

| Arm | G1 print window | G2 coupon allowables | G3 first article | G4 qualified | spend to G4 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G4 | median seed |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **105** (105-105; 2/2) | **199** (172-227; 2/2) | **375** (336-414; 2/2) | **578** (539-616; 2/2) | $658k | 2 / 0 / 0 | >= 41.0 | 1 (G4) |
| BOFN (vertical lab) | **198** (189-208; 2/2) | **241** (228-255; 2/2) | **362** (353-371; 2/2) | **1,137** (828-1,446; 2/2) | $1,523k | 7 / 0 / 1 | >= 22.6 | 1 (G4) |
| standard GP (vertical lab) | **272** (245-298; 2/2) | **397** (382-413; 2/2) | **578** (575-581; 2/2) | **762** (737-786; 2/2) | $918k | 2 / 0 / 0 | >= 35.0 | 1 (G4) |
| conventional lab | **212** (202-223; 2/2) | **645** (624-666; 2/2) | **1,226** (982-1,470; 2/2) | **not reached** (--not reached; 1/2) | $250k | 6 / 0 / 0 | - | 1 (G4) |

## P2-tank: SDL / Velo3D half-ESPA propellant tank (Ti-6Al-4V)

Value: $20k a month earlier (placeholder: a month of sales (volume x price / 12)); 6 a year at $40k each. FT-1 piece: wall and vane coupon, T3 plate (PRINT_FIRST #6).

| Arm | G1 print window | G2 coupon allowables | G3 first article | G4 qualified | spend to G4 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G4 | median seed |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **82** (73-91; 2/2) | **346** (324-367; 2/2) | **389** (365-413; 2/2) | **502** (476-528; 2/2) | $326k | 0 / 0 / 0 | 4.8 | 0 (G4) |
| BOFN (vertical lab) | **132** (114-150; 2/2) | **322** (296-348; 2/2) | **386** (362-409; 2/2) | **523** (489-558; 2/2) | $351k | 0 / 0 / 0 | 4.2 | 1 (G4) |
| standard GP (vertical lab) | **144** (127-160; 2/2) | **465** (402-529; 2/2) | **525** (462-588; 2/2) | **881** (819-943; 2/2) | $769k | 0 / 0 / 1 | -7.6 | 0 (G4) |
| conventional lab | **173** (167-179; 2/2) | **384** (371-397; 2/2) | **472** (471-473; 2/2) | **649** (639-659; 2/2) | $104k | 0 / 0 / 0 | - | 0 (G4) |

## P3-fuelnozzle: GE LEAP fuel nozzle tip (print proxy: Delavan nozzle tip exit end) (CoCr (Co-28Cr-6Mo))

Value: $5,208k a month earlier (placeholder: a month of sales (volume x price / 12)); 25,000 a year at $2k each. FT-1 piece: Delavan exit end, 34 x 34 x 15 mm on D40 (or the LEAP tip at 0.395x).

| Arm | G1 print window | G2 coupon allowables | G3 first article | G4 qualified | spend to G4 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G4 | median seed |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **102** (100-104; 2/2) | **299** (297-301; 2/2) | **389** (388-390; 2/2) | **787** (673-901; 2/2) | $975k | 1 / 0 / 1 | >= 34.1 | 1 (G4) |
| BOFN (vertical lab) | **193** (184-203; 2/2) | **291** (247-335; 2/2) | **443** (404-483; 2/2) | **802** (679-925; 2/2) | $984k | 2 / 0 / 0 | >= 33.6 | 1 (G4) |
| standard GP (vertical lab) | **251** (233-269; 2/2) | **339** (317-360; 2/2) | **399** (371-427; 2/2) | **582** (512-651; 2/2) | $626k | 0 / 0 / 0 | >= 40.9 | 1 (G4) |
| conventional lab | **212** (202-223; 2/2) | **461** (433-490; 2/2) | **732** (595-870; 2/2) | **not reached** (--not reached; 1/2) | $260k | 1 / 0 / 2 | - | 1 (G4) |

## P4-pylonbracket: Arconic A350 XWB pylon bracket (Ti-6Al-4V)

Value: $50k a month earlier (placeholder: a month of sales (volume x price / 12)); 200 a year at $3k each. FT-1 piece: 0.292x on D40, or a full-size section.

| Arm | G1 print window | G2 coupon allowables | G3 first article | G4 qualified | spend to G4 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G4 | median seed |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **82** (73-91; 2/2) | **346** (324-367; 2/2) | **407** (370-445; 2/2) | **611** (568-654; 2/2) | $478k | 0 / 0 / 0 | 3.2 | 0 (G4) |
| BOFN (vertical lab) | **132** (114-150; 2/2) | **322** (296-348; 2/2) | **367** (336-399; 2/2) | **518** (489-548; 2/2) | $445k | 0 / 0 / 0 | 6.3 | 1 (G4) |
| standard GP (vertical lab) | **144** (127-160; 2/2) | **465** (402-529; 2/2) | **530** (465-595; 2/2) | **783** (673-893; 2/2) | $743k | 0 / 0 / 0 | -2.4 | 0 (G4) |
| conventional lab | **173** (167-179; 2/2) | **384** (371-397; 2/2) | **467** (466-469; 2/2) | **710** (688-732; 2/2) | $168k | 0 / 0 / 0 | - | 1 (G4) |

## P5-kickbracket: F-22 cockpit kick-panel bracket (Ti-6Al-4V (was aluminum))

Value: $2k a month earlier (placeholder: a month of sales (volume x price / 12)); 20 a year at $2k each. FT-1 piece: whole part at 0.6x, T3 (PRINT_FIRST #10).

| Arm | G1 print window | G2 coupon allowables | G3 first article | G4 qualified | spend to G4 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G4 | median seed |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **82** (73-91; 2/2) | **346** (324-367; 2/2) | **450** (442-459; 2/2) | **582** (561-603; 2/2) | $376k | 0 / 0 / 0 | 1.2 | 0 (G4) |
| BOFN (vertical lab) | **132** (114-150; 2/2) | **322** (296-348; 2/2) | **374** (349-400; 2/2) | **498** (484-513; 2/2) | $337k | 0 / 0 / 0 | 4.0 | 1 (G4) |
| standard GP (vertical lab) | **144** (127-160; 2/2) | **465** (402-529; 2/2) | **518** (454-581; 2/2) | **622** (561-682; 2/2) | $444k | 0 / 0 / 0 | -0.0 | 0 (G4) |
| conventional lab | **173** (167-179; 2/2) | **384** (371-397; 2/2) | **467** (466-469; 2/2) | **621** (610-632; 2/2) | $80k | 0 / 0 / 0 | - | 0 (G4) |

## P6-horn: PolarCube 118.75 GHz corrugated feed horn (AlSi10Mg (toward the 319 family, DAL issue 279))

Value: $17k a month earlier (placeholder: a month of sales (volume x price / 12)); 50 a year at $4k each. FT-1 piece: aperture end, 17 x 17 x 14 mm on D40 (PRINT_FIRST #1).

| Arm | G1 print window | G2 coupon allowables | G3 first article | G4 qualified | spend to G4 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G4 | median seed |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **50** (50-50; 2/2) | **261** (256-266; 2/2) | **332** (324-340; 2/2) | **872** (729-1,015; 2/2) | $866k | 4 / 0 / 2 | 16.3 | 1 (G4) |
| BOFN (vertical lab) | **136** (112-160; 2/2) | **279** (267-290; 2/2) | **372** (329-416; 2/2) | **713** (563-863; 2/2) | $641k | 4 / 0 / 0 | 21.5 | 0 (G4) |
| standard GP (vertical lab) | **120** (111-128; 2/2) | **313** (272-354; 2/2) | **351** (305-397; 2/2) | **681** (525-837; 2/2) | $617k | 2 / 0 / 0 | 22.5 | 1 (G4) |
| conventional lab | **644** (639-649; 2/2) | **1,071** (967-1,175; 2/2) | **1,246** (1,203-1,289; 2/2) | **1,367** (1,331-1,403; 2/2) | $165k | 0 / 0 / 0 | - | 1 (G4) |

