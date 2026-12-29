# The six-part benchmark before and after thread 3's property checks

*Kept as reported at `394e5fa`. P3 has since been rerun without the engine tests; see [`../compare.md`](../compare.md).*

**Every number here is simulated.** Before: byu-vcl `4cd5c94` (576 campaigns, [`before-4cd5c94/`](../before-4cd5c94/)). After: the rerun with thread 3's property checks (576 campaigns, [`runs.jsonl`](runs.jsonl)), commit(s) `1ae4030`, `56ce720`, `fd643d9`. Both read thread 1 at DAL `8d87766` and thread 3 at `a92010e`, on the round 6 engine, over 1,826 days with no stopping rule, heteroscedastic noise and common random numbers across arms. What changed is in the property checks and lot counts, following DAL PR 629's `market/synthesis/CONSISTENCY.md` (C5, C6); see [README](../README.md#the-rerun-with-thread-3s-property-checks). A cell is the median seed in bold, then the 25th-75th percentile across seeds and how many seeds reached the gate.

## Which campaigns the rerun reproduced

A campaign counts as reproduced when its gate days, counts and spend are identical in both files.

| Part | What changed | Campaigns in both | Identical | Arms with any difference |
|---|---|---|---|---|
| P1-injector | hot yield at 538 C (was 650 C) | 96 | 53 | bofn, pkgfn |
| P2-tank | unchanged | 96 | 96 | - |
| P3-fuelnozzle | hot yield at 650 and 870 C (was 760 C), fatigue at 650 C (was room temperature), 10 powder lots for G1 (was 5) | 96 | 0 | bofn, conventional, gp, pkgfn |
| P4-pylonbracket | unchanged | 96 | 96 | - |
| P5-kickbracket | tensile and fatigue against a 7075-T6 aluminum bracket (stand-in) instead of Ti-6Al-4V's F2924 minima | 96 | 2 | bofn, conventional, gp, pkgfn |
| P6-horn | tensile only (ASTM F3318), density and defects; fatigue and conductivity dropped | 96 | 0 | bofn, conventional, gp, pkgfn |

## Days to G4 (part qualified) by part and arm

**Before (4cd5c94)**

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| P1-injector | **797** (696-1,104; 24/24) | **833** (713-1,185; 22/24) | **870** (717-1,223; 21/24) | **1,502** (1,148-not reached; 14/24) |
| P2-tank | **608** (517-738; 24/24) | **538** (496-588; 24/24) | **592** (512-639; 24/24) | **716** (623-960; 22/24) |
| P3-fuelnozzle | **1,070** (808-1,400; 24/24) | **1,070** (720-not reached; 18/24) | **949** (766-1,225; 21/24) | **not reached** (1,594-not reached; 11/24) |
| P4-pylonbracket | **520** (482-600; 24/24) | **497** (445-608; 24/24) | **560** (492-632; 24/24) | **582** (537-642; 22/24) |
| P5-kickbracket | **520** (440-610; 24/24) | **472** (435-551; 24/24) | **511** (441-554; 24/24) | **562** (522-669; 22/24) |
| P6-horn | **505** (474-571; 24/24) | **627** (517-725; 24/24) | **579** (511-702; 24/24) | **not reached** (1,522-not reached; 11/24) |

**After (this rerun)**

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| P1-injector | **797** (732-1,049; 23/24) | **832** (713-1,135; 21/24) | **870** (717-1,223; 21/24) | **1,502** (1,148-not reached; 14/24) |
| P2-tank | **608** (517-738; 24/24) | **538** (496-588; 24/24) | **592** (512-639; 24/24) | **716** (623-960; 22/24) |
| P3-fuelnozzle | **1,265** (964-not reached; 17/24) | **not reached** (1,000-not reached; 11/24) | **1,259** (1,074-not reached; 17/24) | **not reached** (not reached; 0/24) |
| P4-pylonbracket | **520** (482-600; 24/24) | **497** (445-608; 24/24) | **560** (492-632; 24/24) | **582** (537-642; 22/24) |
| P5-kickbracket | **430** (391-494; 24/24) | **429** (379-469; 24/24) | **455** (381-496; 24/24) | **539** (522-563; 22/24) |
| P6-horn | **492** (418-590; 24/24) | **508** (423-587; 23/24) | **508** (423-641; 24/24) | **not reached** (not reached; 6/24) |

**Change in the median seed's days (after minus before; negative is sooner), and in seeds reaching G4**

| Part | What changed | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|---|
| P1-injector | hot yield at 538 C (was 650 C) | +0 (24/24 → 23/24) | -1 (22/24 → 21/24) | +0 (21/24 → 21/24) | +0 (14/24 → 14/24) |
| P2-tank | unchanged | +0 (24/24 → 24/24) | +0 (24/24 → 24/24) | +0 (24/24 → 24/24) | +0 (22/24 → 22/24) |
| P3-fuelnozzle | hot yield at 650 and 870 C (was 760 C), fatigue at 650 C (was room temperature), 10 powder lots for G1 (was 5) | +195 (24/24 → 17/24) | now not reached (18/24 → 11/24) | +310 (21/24 → 17/24) | both not reached (11/24 → 0/24) |
| P4-pylonbracket | unchanged | +0 (24/24 → 24/24) | +0 (24/24 → 24/24) | +0 (24/24 → 24/24) | +0 (22/24 → 22/24) |
| P5-kickbracket | tensile and fatigue against a 7075-T6 aluminum bracket (stand-in) instead of Ti-6Al-4V's F2924 minima | -90 (24/24 → 24/24) | -42 (24/24 → 24/24) | -56 (24/24 → 24/24) | -23 (22/24 → 22/24) |
| P6-horn | tensile only (ASTM F3318), density and defects; fatigue and conductivity dropped | -13 (24/24 → 24/24) | -120 (24/24 → 23/24) | -71 (24/24 → 24/24) | both not reached (11/24 → 6/24) |

## Days to G5 (approved for flight or service) by part and arm

**Before (4cd5c94)**

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| P1-injector | **866** (734-1,145; 24/24) | **894** (751-1,231; 22/24) | **915** (757-1,272; 21/24) | **1,543** (1,190-not reached; 14/24) |
| P2-tank | **667** (557-783; 24/24) | **577** (541-647; 24/24) | **642** (560-703; 24/24) | **792** (656-1,030; 22/24) |
| P3-fuelnozzle | **1,172** (893-1,470; 22/24) | **1,168** (791-not reached; 18/24) | **1,056** (840-1,356; 20/24) | **not reached** (1,663-not reached; 9/24) |
| P4-pylonbracket | **563** (519-652; 24/24) | **541** (485-653; 24/24) | **614** (526-673; 24/24) | **634** (572-715; 22/24) |
| P5-kickbracket | **1,310** (992-not reached; 18/24) | **1,247** (1,000-1,570; 20/24) | **1,249** (985-1,755; 19/24) | **1,417** (1,057-not reached; 16/24) |
| P6-horn | **527** (491-603; 24/24) | **656** (535-741; 24/24) | **594** (524-717; 24/24) | **not reached** (1,542-not reached; 10/24) |

**After (this rerun)**

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| P1-injector | **866** (774-1,089; 23/24) | **894** (751-1,171; 21/24) | **915** (757-1,272; 21/24) | **1,543** (1,190-not reached; 14/24) |
| P2-tank | **667** (557-783; 24/24) | **577** (541-647; 24/24) | **642** (560-703; 24/24) | **792** (656-1,030; 22/24) |
| P3-fuelnozzle | **1,365** (1,048-not reached; 17/24) | **not reached** (1,089-not reached; 11/24) | **1,327** (1,172-not reached; 17/24) | **not reached** (not reached; 0/24) |
| P4-pylonbracket | **563** (519-652; 24/24) | **541** (485-653; 24/24) | **614** (526-673; 24/24) | **634** (572-715; 22/24) |
| P5-kickbracket | **1,159** (989-1,607; 19/24) | **1,154** (927-1,569; 20/24) | **1,185** (966-1,646; 20/24) | **1,326** (1,058-not reached; 17/24) |
| P6-horn | **510** (435-620; 24/24) | **522** (437-608; 23/24) | **527** (437-657; 24/24) | **not reached** (not reached; 6/24) |

**Change in the median seed's days (after minus before; negative is sooner), and in seeds reaching G5**

| Part | What changed | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|---|
| P1-injector | hot yield at 538 C (was 650 C) | +0 (24/24 → 23/24) | +0 (22/24 → 21/24) | +0 (21/24 → 21/24) | +0 (14/24 → 14/24) |
| P2-tank | unchanged | +0 (24/24 → 24/24) | +0 (24/24 → 24/24) | +0 (24/24 → 24/24) | +0 (22/24 → 22/24) |
| P3-fuelnozzle | hot yield at 650 and 870 C (was 760 C), fatigue at 650 C (was room temperature), 10 powder lots for G1 (was 5) | +193 (22/24 → 17/24) | now not reached (18/24 → 11/24) | +270 (20/24 → 17/24) | both not reached (9/24 → 0/24) |
| P4-pylonbracket | unchanged | +0 (24/24 → 24/24) | +0 (24/24 → 24/24) | +0 (24/24 → 24/24) | +0 (22/24 → 22/24) |
| P5-kickbracket | tensile and fatigue against a 7075-T6 aluminum bracket (stand-in) instead of Ti-6Al-4V's F2924 minima | -151 (18/24 → 19/24) | -93 (20/24 → 20/24) | -64 (19/24 → 20/24) | -91 (16/24 → 17/24) |
| P6-horn | tensile only (ASTM F3318), density and defects; fatigue and conductivity dropped | -17 (24/24 → 24/24) | -133 (24/24 → 23/24) | -67 (24/24 → 24/24) | both not reached (10/24 → 6/24) |

## pKGFN against the other optimizers, seed by seed

The arms share each seed's random numbers, so two arms are best compared seed by seed. A cell is the median over the seeds of pKGFN's days minus the other arm's (negative: pKGFN sooner) in bold, then a 90 % bootstrap interval for that median (4,000 resamples of the seeds) and the seeds in which pKGFN was sooner. A seed that misses the gate counts at the horizon (day 1,826), so a difference involving a miss is a bound.

**G4 (part qualified)**

| Part | pKGFN - BOFN, before | pKGFN - BOFN, after | pKGFN - standard GP, before | pKGFN - standard GP, after |
|---|---|---|---|---|
| P1-injector | **+10** (-115 to +116; sooner in 12/24) | **-20** (-90 to +101; sooner in 13/24) | **-23** (-245 to +88; sooner in 13/24) | **+24** (-195 to +162; sooner in 11/24) |
| P2-tank | **+48** (-4 to +186; sooner in 8/24) | **+48** (-4 to +186; sooner in 8/24) | **-4** (-27 to +35; sooner in 12/24) | **-4** (-27 to +35; sooner in 12/24) |
| P3-fuelnozzle | **-12** (-144 to +105; sooner in 12/24) | **-35** (-439 to +12; sooner in 12/24) | **+18** (-60 to +78; sooner in 10/24) | **+0** (-237 to +106; sooner in 11/24) |
| P4-pylonbracket | **-10** (-74 to +52; sooner in 12/24) | **-10** (-74 to +52; sooner in 12/24) | **-42** (-63 to +7; sooner in 16/24) | **-42** (-63 to +7; sooner in 16/24) |
| P5-kickbracket | **+27** (-24 to +88; sooner in 11/24) | **+5** (-12 to +20; sooner in 11/24) | **-10** (-24 to +58; sooner in 13/24) | **-40** (-46 to +13; sooner in 15/24) |
| P6-horn | **-44** (-147 to -9; sooner in 16/24) | **-9** (-69 to +83; sooner in 13/24) | **-60** (-135 to -16; sooner in 16/24) | **-10** (-76 to +58; sooner in 12/24) |

**G5 (approved for flight or service)**

| Part | pKGFN - BOFN, before | pKGFN - BOFN, after | pKGFN - standard GP, before | pKGFN - standard GP, after |
|---|---|---|---|---|
| P1-injector | **+10** (-115 to +116; sooner in 12/24) | **-20** (-90 to +101; sooner in 13/24) | **-23** (-245 to +88; sooner in 13/24) | **+24** (-195 to +162; sooner in 11/24) |
| P2-tank | **+47** (-4 to +186; sooner in 8/24) | **+47** (-4 to +186; sooner in 8/24) | **-4** (-27 to +35; sooner in 12/24) | **-4** (-27 to +35; sooner in 12/24) |
| P3-fuelnozzle | **+16** (-129 to +105; sooner in 11/24) | **-35** (-309 to +12; sooner in 12/24) | **+18** (-60 to +78; sooner in 10/24) | **+0** (-230 to +106; sooner in 11/24) |
| P4-pylonbracket | **-10** (-74 to +52; sooner in 12/24) | **-10** (-74 to +52; sooner in 12/24) | **-42** (-63 to +7; sooner in 16/24) | **-42** (-63 to +7; sooner in 16/24) |
| P5-kickbracket | **+7** (+0 to +57; sooner in 8/24) | **+0** (-2 to +16; sooner in 9/24) | **+0** (-10 to +31; sooner in 9/24) | **-4** (-40 to +6; sooner in 12/24) |
| P6-horn | **-44** (-147 to -9; sooner in 16/24) | **-9** (-69 to +83; sooner in 13/24) | **-60** (-135 to -16; sooner in 16/24) | **-10** (-76 to +58; sooner in 12/24) |

## Across arms

### Benchmark across arms: the median part at every gate (before)

Each cell is the median over the six parts of each part's median-seed days, with a part whose median seed misses the horizon counted as later than every other (so a row never goes backward), then how many parts' median seeds reached the gate.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 119 (6/6) | 272 (6/6) | 368 (6/6) | 386 (6/6) | 487 (6/6) | 538 (6/6) | 564 (6/6) | 766 (6/6) |
| BOFN (vertical lab) | 135 (6/6) | 271 (6/6) | 368 (6/6) | 396 (6/6) | 496 (6/6) | 513 (6/6) | 583 (6/6) | 775 (6/6) |
| standard GP (vertical lab) | 153 (6/6) | 290 (6/6) | 369 (6/6) | 394 (6/6) | 502 (6/6) | 529 (6/6) | 586 (6/6) | 779 (6/6) |
| conventional lab | 184 (6/6) | 300 (6/6) | 517 (6/6) | 676 (6/6) | 821 (6/6) | 864 (5/6) | 1,109 (4/6) | 1,480 (4/6) |

### What the speed is worth (before)

Speed-up: the conventional lab's median days over the arm's, geometric mean over the parts where both reached the gate. Value: months earlier than the conventional lab at the median seed times the part's value per month, summed over parts; where the conventional lab's median seed misses the horizon the months are counted to day 1,826 only (a lower bound, marked >=).

| Arm | seeds reaching G4 | seeds reaching G5 | speed-up to G4 | speed-up to G5 | value of reaching G4 sooner | value of reaching G5 sooner | spend to G5 (median part) | qualification programs, all five years (median part) |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 144/144 | 136/144 | 1.28x (n=4) | 1.27x (n=4) | >= $29.0M | >= $28.2M | $1,118k | $542k |
| BOFN (vertical lab) | 136/144 | 132/144 | 1.35x (n=4) | 1.33x (n=4) | >= $29.3M | >= $29.1M | $900k | $465k |
| standard GP (vertical lab) | 138/144 | 132/144 | 1.24x (n=4) | 1.25x (n=4) | >= $29.2M | >= $29.8M | $1,034k | $483k |
| conventional lab | 102/144 | 93/144 | - | - | - | - | $539k | $477k |


### Benchmark across arms: the median part at every gate (after)

Each cell is the median over the six parts of each part's median-seed days, with a part whose median seed misses the horizon counted as later than every other (so a row never goes backward), then how many parts' median seeds reached the gate.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 119 (6/6) | 264 (6/6) | 371 (6/6) | 389 (6/6) | 479 (6/6) | 520 (6/6) | 564 (6/6) | 766 (6/6) |
| BOFN (vertical lab) | 137 (6/6) | 264 (6/6) | 354 (6/6) | 375 (6/6) | 442 (6/6) | 473 (6/6) | 523 (5/6) | 736 (5/6) |
| standard GP (vertical lab) | 143 (6/6) | 273 (6/6) | 369 (6/6) | 389 (6/6) | 495 (6/6) | 529 (6/6) | 576 (6/6) | 779 (6/6) |
| conventional lab | 184 (6/6) | 395 (5/6) | 517 (5/6) | 666 (5/6) | 746 (5/6) | 864 (4/6) | 1,109 (4/6) | 1,435 (4/6) |

### What the speed is worth (after)

Speed-up: the conventional lab's median days over the arm's, geometric mean over the parts where both reached the gate. Value: months earlier than the conventional lab at the median seed times the part's value per month, summed over parts; where the conventional lab's median seed misses the horizon the months are counted to day 1,826 only (a lower bound, marked >=).

| Arm | seeds reaching G4 | seeds reaching G5 | speed-up to G4 | speed-up to G5 | value of reaching G4 sooner | value of reaching G5 sooner | spend to G5 (median part) | qualification programs, all five years (median part) |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 136/144 | 131/144 | 1.33x (n=4) | 1.29x (n=4) | >= $27.5M | >= $26.6M | $1,046k | $542k |
| BOFN (vertical lab) | 127/144 | 123/144 | 1.37x (n=4) | 1.34x (n=4) | >= $19.3M | >= $20.2M | $843k | $465k |
| standard GP (vertical lab) | 134/144 | 130/144 | 1.27x (n=4) | 1.25x (n=4) | >= $25.6M | >= $25.7M | $1,008k | $483k |
| conventional lab | 86/144 | 81/144 | - | - | - | - | $366k | $257k |


## Every gate of the parts that changed, median seed before → after

| Part | Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | design values failed (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| P1-injector | pKGFN (vertical lab) | 132 → 132 (24 → 24) | 256 → 256 (24 → 24) | 428 → 408 (24 → 24) | 444 → 430 (24 → 24) | 585 → 589 (24 → 24) | 609 → 607 (24 → 24) | 797 → 797 (24 → 23) | 866 → 866 (24 → 23) | 0 → 0 |
| P1-injector | BOFN (vertical lab) | 186 → 186 (24 → 24) | 257 → 257 (24 → 24) | 404 → 380 (24 → 24) | 426 → 399 (24 → 24) | 583 → 560 (24 → 24) | 620 → 597 (24 → 24) | 833 → 832 (22 → 21) | 894 → 894 (22 → 21) | 0 → 0 |
| P1-injector | standard GP (vertical lab) | 202 → 202 (24 → 24) | 256 → 256 (24 → 24) | 475 → 475 (24 → 24) | 492 → 492 (24 → 24) | 617 → 617 (24 → 24) | 636 → 636 (24 → 24) | 870 → 870 (21 → 21) | 915 → 915 (21 → 21) | 0 → 0 |
| P1-injector | conventional lab | 203 → 203 (24 → 24) | 562 → 562 (24 → 24) | 690 → 690 (23 → 23) | 855 → 855 (23 → 23) | 1,022 → 1,022 (23 → 23) | 1,065 → 1,065 (23 → 23) | 1,502 → 1,502 (14 → 14) | 1,543 → 1,543 (14 → 14) | 0 → 0 |
| P3-fuelnozzle | pKGFN (vertical lab) | 204 → 208 (24 → 24) | 278 → 335 (24 → 24) | 406 → 623 (24 → 24) | 437 → 668 (24 → 24) | 625 → 850 (24 → 24) | 668 → 881 (24 → 24) | 1,070 → 1,265 (24 → 17) | 1,172 → 1,365 (22 → 17) | 0 → 0 |
| P3-fuelnozzle | BOFN (vertical lab) | 202 → 197 (24 → 24) | 290 → 380 (24 → 24) | 397 → 711 (23 → 24) | 440 → 756 (23 → 24) | 615 → 918 (23 → 23) | 648 → 953 (23 → 21) | 1,070 → not reached (18 → 11) | 1,168 → not reached (18 → 11) | 0 → 0 |
| P3-fuelnozzle | standard GP (vertical lab) | 201 → 202 (24 → 24) | 289 → 457 (24 → 24) | 362 → 760 (24 → 24) | 393 → 792 (24 → 24) | 553 → 993 (24 → 24) | 585 → 1,030 (24 → 22) | 949 → 1,259 (21 → 17) | 1,056 → 1,327 (20 → 17) | 0 → 1 |
| P3-fuelnozzle | conventional lab | 204 → 204 (24 → 24) | 372 → not reached (24 → 10) | 873 → not reached (23 → 4) | 996 → not reached (23 → 2) | 1,133 → not reached (23 → 1) | 1,356 → not reached (16 → 0) | not reached → not reached (11 → 0) | not reached → not reached (9 → 0) | 1 → 0 |
| P5-kickbracket | pKGFN (vertical lab) | 107 → 107 (24 → 24) | 272 → 238 (24 → 24) | 366 → 288 (24 → 24) | 389 → 315 (24 → 24) | 462 → 383 (24 → 24) | 520 → 430 (24 → 24) | 520 → 430 (24 → 24) | 1,310 → 1,159 (18 → 19) | 0 → 0 |
| P5-kickbracket | BOFN (vertical lab) | 99 → 99 (24 → 24) | 271 → 229 (24 → 24) | 338 → 292 (24 → 24) | 367 → 318 (24 → 24) | 426 → 389 (24 → 24) | 472 → 429 (24 → 24) | 472 → 429 (24 → 24) | 1,247 → 1,154 (20 → 20) | 0 → 0 |
| P5-kickbracket | standard GP (vertical lab) | 112 → 112 (24 → 24) | 290 → 246 (24 → 24) | 373 → 311 (24 → 24) | 394 → 336 (24 → 24) | 466 → 405 (24 → 24) | 511 → 455 (24 → 24) | 511 → 455 (24 → 24) | 1,249 → 1,185 (19 → 20) | 0 → 0 |
| P5-kickbracket | conventional lab | 164 → 164 (24 → 24) | 227 → 227 (22 → 22) | 315 → 302 (22 → 22) | 466 → 460 (22 → 22) | 512 → 499 (22 → 22) | 562 → 539 (22 → 22) | 562 → 539 (22 → 22) | 1,417 → 1,326 (16 → 17) | 0 → 0 |
| P6-horn | pKGFN (vertical lab) | 171 → 171 (24 → 24) | 277 → 247 (24 → 24) | 370 → 380 (24 → 24) | 384 → 394 (24 → 24) | 411 → 421 (24 → 24) | 422 → 425 (24 → 24) | 505 → 492 (24 → 24) | 527 → 510 (24 → 24) | 0 → 0 |
| P6-horn | BOFN (vertical lab) | 171 → 175 (24 → 24) | 307 → 254 (24 → 24) | 486 → 382 (24 → 24) | 501 → 400 (24 → 24) | 530 → 417 (24 → 24) | 535 → 424 (24 → 24) | 627 → 508 (24 → 23) | 656 → 522 (24 → 23) | 0 → 0 |
| P6-horn | standard GP (vertical lab) | 195 → 175 (24 → 24) | 339 → 248 (24 → 24) | 461 → 374 (24 → 24) | 471 → 389 (24 → 24) | 495 → 403 (24 → 24) | 503 → 410 (24 → 24) | 579 → 508 (24 → 24) | 594 → 527 (24 → 24) | 0 → 0 |
| P6-horn | conventional lab | 658 → 441 (23 → 24) | 1,073 → 620 (23 → 21) | 1,349 → 807 (23 → 21) | 1,370 → 835 (23 → 21) | 1,398 → 872 (23 → 21) | not reached → not reached (12 → 7) | not reached → not reached (11 → 6) | not reached → not reached (10 → 6) | 2 → 4 |

