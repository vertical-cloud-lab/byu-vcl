# Six parts on the twin: benchmark tables

Every number here is simulated. 576 campaigns: 24 seeds per arm and part, a 1,826-day horizon (five years), no stopping rule. Days count from the day the money arrives; the vertical lab's facility is ready between day 60 and day 100 (drawn per seed). A cell is the median seed in bold, then the 25th-75th percentile across seeds and how many seeds reached the gate; "not reached" means later than the horizon. Gates: D1 print window; D2 coupon screen; D3 first article (FT-1); G1 feedstock accepted; G2 process locked; G3 design values in hand; G4 part qualified; G5 approved for flight or service.

Values: DAL market/part_volumes.csv at DAL commit 8d87766 (branch `claude/issue-570-20261217-2131`, issue 570).
Gates: DAL qualification/test_matrix.csv at DAL commit a92010e (branch `claude/retry-issue-572-20261217-2207`, issue 572).

## Benchmark: days to G4 (part qualified) by part and arm

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| P1-injector | **797** (696-1,104; 24/24) | **833** (713-1,185; 22/24) | **870** (717-1,223; 21/24) | **1,502** (1,148-not reached; 14/24) |
| P2-tank | **608** (517-738; 24/24) | **538** (496-588; 24/24) | **592** (512-639; 24/24) | **716** (623-960; 22/24) |
| P3-fuelnozzle | **1,070** (808-1,400; 24/24) | **1,070** (720-not reached; 18/24) | **949** (766-1,225; 21/24) | **not reached** (1,594-not reached; 11/24) |
| P4-pylonbracket | **520** (482-600; 24/24) | **497** (445-608; 24/24) | **560** (492-632; 24/24) | **582** (537-642; 22/24) |
| P5-kickbracket | **520** (440-610; 24/24) | **472** (435-551; 24/24) | **511** (441-554; 24/24) | **562** (522-669; 22/24) |
| P6-horn | **505** (474-571; 24/24) | **627** (517-725; 24/24) | **579** (511-702; 24/24) | **not reached** (1,522-not reached; 11/24) |

## Benchmark: days to G5 (approved for flight or service) by part and arm

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| P1-injector | **866** (734-1,145; 24/24) | **894** (751-1,231; 22/24) | **915** (757-1,272; 21/24) | **1,543** (1,190-not reached; 14/24) |
| P2-tank | **667** (557-783; 24/24) | **577** (541-647; 24/24) | **642** (560-703; 24/24) | **792** (656-1,030; 22/24) |
| P3-fuelnozzle | **1,172** (893-1,470; 22/24) | **1,168** (791-not reached; 18/24) | **1,056** (840-1,356; 20/24) | **not reached** (1,663-not reached; 9/24) |
| P4-pylonbracket | **563** (519-652; 24/24) | **541** (485-653; 24/24) | **614** (526-673; 24/24) | **634** (572-715; 22/24) |
| P5-kickbracket | **1,310** (992-not reached; 18/24) | **1,247** (1,000-1,570; 20/24) | **1,249** (985-1,755; 19/24) | **1,417** (1,057-not reached; 16/24) |
| P6-horn | **527** (491-603; 24/24) | **656** (535-741; 24/24) | **594** (524-717; 24/24) | **not reached** (1,542-not reached; 10/24) |

## Benchmark across arms: the median part at every gate

Each cell is the median over the six parts of each part's median-seed days, with a part whose median seed misses the horizon counted as later than every other (so a row never goes backward), then how many parts' median seeds reached the gate.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 119 (6/6) | 272 (6/6) | 368 (6/6) | 386 (6/6) | 487 (6/6) | 538 (6/6) | 564 (6/6) | 766 (6/6) |
| BOFN (vertical lab) | 135 (6/6) | 271 (6/6) | 368 (6/6) | 396 (6/6) | 496 (6/6) | 513 (6/6) | 583 (6/6) | 775 (6/6) |
| standard GP (vertical lab) | 153 (6/6) | 290 (6/6) | 369 (6/6) | 394 (6/6) | 502 (6/6) | 529 (6/6) | 586 (6/6) | 779 (6/6) |
| conventional lab | 184 (6/6) | 300 (6/6) | 517 (6/6) | 676 (6/6) | 821 (6/6) | 864 (5/6) | 1,109 (4/6) | 1,480 (4/6) |

## What the speed is worth

Speed-up: the conventional lab's median days over the arm's, geometric mean over the parts where both reached the gate. Value: months earlier than the conventional lab at the median seed times the part's value per month, summed over parts; where the conventional lab's median seed misses the horizon the months are counted to day 1,826 only (a lower bound, marked >=).

| Arm | seeds reaching G4 | seeds reaching G5 | speed-up to G4 | speed-up to G5 | value of reaching G4 sooner | value of reaching G5 sooner | spend to G5 (median part) | qualification programs, all five years (median part) |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 144/144 | 136/144 | 1.28x (n=4) | 1.27x (n=4) | >= $29.0M | >= $28.2M | $1,118k | $542k |
| BOFN (vertical lab) | 136/144 | 132/144 | 1.35x (n=4) | 1.33x (n=4) | >= $29.3M | >= $29.1M | $900k | $465k |
| standard GP (vertical lab) | 138/144 | 132/144 | 1.24x (n=4) | 1.25x (n=4) | >= $29.2M | >= $29.8M | $1,034k | $483k |
| conventional lab | 102/144 | 93/144 | - | - | - | - | $539k | $477k |

## P1-injector: NASA 1.2K LOX/GH2 shear-coax injector PC020 (Inconel 625)

Value: $591k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 900 a year at $52k each (main injectors built a year (one per engine), Western launch industry, any route; 40-70% printed today (est.)). FT-1 piece: face core, 36 mm, D40 plate (PRINT_FIRST #5).

Qualification program (thread 3): 29 rows, $354k-$1,848k; 5 powder lot(s) for G1; design values from 100 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **132** (86-224; 24/24) | **256** (220-284; 24/24) | **428** (340-756; 24/24) | **444** (363-776; 24/24) | **585** (501-916; 24/24) | **609** (525-938; 24/24) | **797** (696-1,104; 24/24) | **866** (734-1,145; 24/24) | $2,082k | 1 / 0 / 0 | 22.3 | 5 (G5) |
| BOFN (vertical lab) | **186** (92-225; 24/24) | **257** (237-287; 24/24) | **404** (339-627; 24/24) | **426** (364-654; 24/24) | **583** (537-827; 24/24) | **620** (559-854; 24/24) | **833** (713-1,185; 22/24) | **894** (751-1,231; 22/24) | $2,023k | 2 / 0 / 0 | 21.3 | 5 (G5) |
| standard GP (vertical lab) | **202** (106-227; 24/24) | **256** (212-306; 24/24) | **475** (369-612; 24/24) | **492** (390-649; 24/24) | **617** (521-817; 24/24) | **636** (551-846; 24/24) | **870** (717-1,223; 21/24) | **915** (757-1,272; 21/24) | $1,643k | 1 / 0 / 0 | 20.6 | 10 (G5) |
| conventional lab | **203** (192-211; 24/24) | **562** (532-609; 24/24) | **690** (624-990; 23/24) | **855** (734-1,100; 23/24) | **1,022** (869-1,243; 23/24) | **1,065** (888-1,268; 23/24) | **1,502** (1,148-not reached; 14/24) | **1,543** (1,190-not reached; 14/24) | $955k | 1 / 0 / 0 | - | 21 (G5) |

## P2-tank: SDL / Velo3D half-ESPA propellant tank (Ti-6Al-4V)

Value: $163k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 85 a year at $40k each (liquid-propellant tanks a year for ESPA-class and smaller spacecraft (CubeSats to about 180 kg), any route). FT-1 piece: wall and vane coupon, T3 plate (PRINT_FIRST #6).

Qualification program (thread 3): 28 rows, $258k-$1,193k; 3 powder lot(s) for G1; design values from 30 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **107** (70-199; 24/24) | **272** (256-297; 24/24) | **362** (312-537; 24/24) | **384** (333-555; 24/24) | **512** (439-664; 24/24) | **556** (466-692; 24/24) | **608** (517-738; 24/24) | **667** (557-783; 24/24) | $1,125k | 0 / 0 / 0 | 4.1 | 16 (G5) |
| BOFN (vertical lab) | **99** (59-138; 24/24) | **271** (246-294; 24/24) | **321** (297-343; 24/24) | **345** (318-368; 24/24) | **462** (429-486; 24/24) | **491** (456-525; 24/24) | **538** (496-588; 24/24) | **577** (541-647; 24/24) | $874k | 0 / 0 / 0 | 7.0 | 2 (G5) |
| standard GP (vertical lab) | **112** (72-163; 24/24) | **290** (255-314; 24/24) | **356** (320-387; 24/24) | **375** (339-411; 24/24) | **509** (442-557; 24/24) | **542** (469-586; 24/24) | **592** (512-639; 24/24) | **642** (560-703; 24/24) | $1,012k | 0 / 0 / 0 | 4.9 | 12 (G5) |
| conventional lab | **164** (157-175; 24/24) | **227** (218-280; 22/24) | **344** (295-669; 22/24) | **497** (452-769; 22/24) | **620** (553-869; 22/24) | **664** (582-896; 22/24) | **716** (623-960; 22/24) | **792** (656-1,030; 22/24) | $712k | 0 / 0 / 0 | - | 11 (G5) |

## P3-fuelnozzle: GE LEAP fuel nozzle tip (print proxy: Delavan nozzle tip exit end) (CoCr (Co-28Cr-6Mo))

Value: $428k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 42,000 a year at $2k each (LEAP fuel nozzle tips made a year (new engines plus spares and work in progress); all printed). FT-1 piece: Delavan exit end, 34 x 34 x 15 mm on D40 (or the LEAP tip at 0.395x).

Qualification program (thread 3): 25 rows, $2,870k-$24,289k; 5 powder lot(s) for G1; design values from 300 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **204** (87-226; 24/24) | **278** (259-298; 24/24) | **406** (335-856; 24/24) | **437** (362-895; 24/24) | **625** (507-1,103; 24/24) | **668** (538-1,140; 24/24) | **1,070** (808-1,400; 24/24) | **1,172** (893-1,470; 22/24) | $11,361k | 1 / 0 / 0 | >= 21.5 | 5 (G5) |
| BOFN (vertical lab) | **202** (91-235; 24/24) | **290** (252-308; 24/24) | **397** (311-500; 23/24) | **440** (343-539; 23/24) | **615** (485-759; 23/24) | **648** (510-798; 23/24) | **1,070** (720-not reached; 18/24) | **1,168** (791-not reached; 18/24) | $11,029k | 1 / 0 / 0 | >= 21.6 | 21 (G5) |
| standard GP (vertical lab) | **201** (106-228; 24/24) | **289** (261-325; 24/24) | **362** (334-448; 24/24) | **393** (363-482; 24/24) | **553** (497-679; 24/24) | **585** (523-718; 24/24) | **949** (766-1,225; 21/24) | **1,056** (840-1,356; 20/24) | $9,877k | 1 / 0 / 0 | >= 25.3 | 11 (G5) |
| conventional lab | **204** (192-213; 24/24) | **372** (332-530; 24/24) | **873** (601-991; 23/24) | **996** (759-1,121; 23/24) | **1,133** (896-1,299; 23/24) | **1,356** (1,135-not reached; 16/24) | **not reached** (1,594-not reached; 11/24) | **not reached** (1,663-not reached; 9/24) | $8,822k | 2 / 1 / 0 | - | 4 (G3) |

## P4-pylonbracket: Arconic A350 XWB pylon bracket (Ti-6Al-4V)

Value: $69k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 530 a year at $2k each (printed titanium brackets and fittings installed a year on the A350 and 787 (documented part types only)). FT-1 piece: 0.292x on D40, or a full-size section.

Qualification program (thread 3): 17 rows, $120k-$843k; 3 powder lot(s) for G1; design values from 90 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **107** (70-199; 24/24) | **272** (256-297; 24/24) | **330** (304-378; 24/24) | **348** (319-397; 24/24) | **447** (413-513; 24/24) | **484** (447-552; 24/24) | **520** (482-600; 24/24) | **563** (519-652; 24/24) | $727k | 0 / 0 / 0 | 2.4 | 17 (G5) |
| BOFN (vertical lab) | **99** (59-138; 24/24) | **271** (246-294; 24/24) | **327** (292-366; 24/24) | **351** (316-385; 24/24) | **422** (384-504; 24/24) | **456** (413-559; 24/24) | **497** (445-608; 24/24) | **541** (485-653; 24/24) | $652k | 0 / 0 / 0 | 3.1 | 17 (G5) |
| standard GP (vertical lab) | **112** (72-163; 24/24) | **290** (255-314; 24/24) | **364** (342-385; 24/24) | **389** (357-406; 24/24) | **481** (432-541; 24/24) | **516** (461-592; 24/24) | **560** (492-632; 24/24) | **614** (526-673; 24/24) | $727k | 0 / 0 / 0 | 0.7 | 11 (G5) |
| conventional lab | **164** (157-175; 24/24) | **227** (218-280; 22/24) | **299** (291-349; 22/24) | **431** (424-470; 22/24) | **491** (472-545; 22/24) | **532** (503-591; 22/24) | **582** (537-642; 22/24) | **634** (572-715; 22/24) | $366k | 0 / 0 / 0 | - | 7 (G5) |

## P5-kickbracket: F-22 cockpit kick-panel bracket (Ti-6Al-4V (was aluminum))

Value: $547k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 5,000 a year at $2k each (printed metal spare parts a year for US military aircraft (est.)). FT-1 piece: whole part at 0.6x, T3 (PRINT_FIRST #10).

Qualification program (thread 3): 15 rows, $83k-$497k; 3 powder lot(s) for G1; design values from 30 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **107** (70-199; 24/24) | **272** (256-297; 24/24) | **366** (322-448; 24/24) | **389** (341-472; 24/24) | **462** (400-562; 24/24) | **520** (440-610; 24/24) | **520** (440-610; 24/24) | **1,310** (992-not reached; 18/24) | $1,111k | 0 / 0 / 0 | 3.5 | 17 (G5) |
| BOFN (vertical lab) | **99** (59-138; 24/24) | **271** (246-294; 24/24) | **338** (306-387; 24/24) | **367** (329-407; 24/24) | **426** (396-487; 24/24) | **472** (435-551; 24/24) | **472** (435-551; 24/24) | **1,247** (1,000-1,570; 20/24) | $927k | 0 / 0 / 0 | 5.6 | 12 (G5) |
| standard GP (vertical lab) | **112** (72-163; 24/24) | **290** (255-314; 24/24) | **373** (323-405; 24/24) | **394** (342-423; 24/24) | **466** (400-504; 24/24) | **511** (441-554; 24/24) | **511** (441-554; 24/24) | **1,249** (985-1,755; 19/24) | $1,056k | 0 / 0 / 0 | 5.5 | 21 (G5) |
| conventional lab | **164** (157-175; 24/24) | **227** (218-280; 22/24) | **315** (297-431; 22/24) | **466** (451-582; 22/24) | **512** (484-621; 22/24) | **562** (522-669; 22/24) | **562** (522-669; 22/24) | **1,417** (1,057-not reached; 16/24) | $233k | 0 / 0 / 0 | - | 22 (G5) |

## P6-horn: PolarCube 118.75 GHz corrugated feed horn (AlSi10Mg (toward the 319 family, DAL issue 279))

Value: $73k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 2,440 a year at $4k each (feed horns built a year for satellites, any route (Starlink-type phased arrays excluded)). FT-1 piece: aperture end, 17 x 17 x 14 mm on D40 (PRINT_FIRST #1).

Qualification program (thread 3): 17 rows, $51k-$188k; 1 powder lot(s) for G1; design values from 12 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **171** (81-212; 24/24) | **277** (260-318; 24/24) | **370** (346-438; 24/24) | **384** (362-450; 24/24) | **411** (389-483; 24/24) | **422** (394-493; 24/24) | **505** (474-571; 24/24) | **527** (491-603; 24/24) | $413k | 1 / 0 / 0 | >= 42.7 | 0 (G5) |
| BOFN (vertical lab) | **171** (113-220; 24/24) | **307** (287-332; 24/24) | **486** (399-624; 24/24) | **501** (411-635; 24/24) | **530** (439-655; 24/24) | **535** (447-660; 24/24) | **627** (517-725; 24/24) | **656** (535-741; 24/24) | $616k | 2 / 0 / 0 | >= 38.5 | 4 (G5) |
| standard GP (vertical lab) | **195** (85-257; 24/24) | **339** (252-386; 24/24) | **461** (415-614; 24/24) | **471** (426-625; 24/24) | **495** (446-642; 24/24) | **503** (451-645; 24/24) | **579** (511-702; 24/24) | **594** (524-717; 24/24) | $509k | 0 / 0 / 0 | >= 40.5 | 13 (G5) |
| conventional lab | **658** (496-825; 23/24) | **1,073** (858-1,376; 23/24) | **1,349** (1,145-1,544; 23/24) | **1,370** (1,162-1,561; 23/24) | **1,398** (1,188-1,576; 23/24) | **not reached** (1,444-not reached; 12/24) | **not reached** (1,522-not reached; 11/24) | **not reached** (1,542-not reached; 10/24) | $236k | 1 / 2 / 0 | - | 23 (G3) |

