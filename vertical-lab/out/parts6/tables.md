# Six parts on the twin: benchmark tables

Every number here is simulated. 288 campaigns: 12 seeds per arm and part, a 1,826-day horizon (five years), no stopping rule. Days count from the day the money arrives; the vertical lab's facility is ready between day 60 and day 100 (drawn per seed). A cell is the median seed in bold, then the 25th-75th percentile across seeds and how many seeds reached the gate; "not reached" means later than the horizon. Gates: D1 print window; D2 coupon screen; D3 first article (FT-1); G1 feedstock accepted; G2 process locked; G3 design values in hand; G4 part qualified; G5 approved for flight or service.

Values: DAL market/part_volumes.csv at DAL commit 8d87766 (branch `claude/issue-570-20261217-2131`, issue 570).
Gates: DAL qualification/test_matrix.csv at DAL commit a92010e (branch `claude/retry-issue-572-20261217-2207`, issue 572).

## Benchmark: days to G4 (part qualified) by part and arm

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| P1-injector | **814** (661-1,046; 12/12) | **955** (842-1,243; 11/12) | **985** (827-1,318; 10/12) | **not reached** (1,230-not reached; 5/12) |
| P2-tank | **642** (520-708; 12/12) | **564** (501-612; 12/12) | **620** (525-673; 12/12) | **728** (693-927; 11/12) |
| P3-fuelnozzle | **1,084** (859-1,460; 12/12) | **1,121** (813-not reached; 9/12) | **949** (796-1,134; 11/12) | **1,808** (1,625-not reached; 7/12) |
| P4-pylonbracket | **578** (492-615; 12/12) | **525** (463-670; 12/12) | **579** (499-697; 12/12) | **616** (569-656; 11/12) |
| P5-kickbracket | **541** (519-614; 12/12) | **475** (428-511; 12/12) | **528** (458-643; 12/12) | **600** (565-816; 11/12) |
| P6-horn | **506** (484-536; 12/12) | **606** (513-704; 12/12) | **592** (516-780; 12/12) | **not reached** (1,493-not reached; 6/12) |

## Benchmark: days to G5 (approved for flight or service) by part and arm

| Part | pKGFN (vertical lab) | BOFN (vertical lab) | standard GP (vertical lab) | conventional lab |
|---|---|---|---|---|
| P1-injector | **882** (703-1,112; 12/12) | **1,018** (905-1,283; 11/12) | **1,042** (881-1,395; 10/12) | **not reached** (1,264-not reached; 5/12) |
| P2-tank | **710** (572-784; 12/12) | **624** (559-691; 12/12) | **678** (563-741; 12/12) | **816** (742-978; 11/12) |
| P3-fuelnozzle | **1,178** (963-1,558; 10/12) | **1,239** (904-not reached; 9/12) | **1,058** (878-1,278; 10/12) | **not reached** (1,730-not reached; 5/12) |
| P4-pylonbracket | **639** (544-700; 12/12) | **578** (501-763; 12/12) | **640** (541-789; 12/12) | **685** (620-740; 11/12) |
| P5-kickbracket | **1,628** (1,195-not reached; 7/12) | **1,475** (1,120-not reached; 9/12) | **1,555** (1,152-not reached; 8/12) | **not reached** (1,473-not reached; 6/12) |
| P6-horn | **531** (501-563; 12/12) | **624** (545-719; 12/12) | **616** (529-804; 12/12) | **not reached** (1,515-not reached; 5/12) |

## Benchmark across arms: the median part at every gate

Each cell is the median over the six parts of each part's median-seed days, with a part whose median seed misses the horizon counted as later than every other (so a row never goes backward), then how many parts' median seeds reached the gate.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 103 (6/6) | 278 (6/6) | 355 (6/6) | 374 (6/6) | 506 (6/6) | 559 (6/6) | 610 (6/6) | 796 (6/6) |
| BOFN (vertical lab) | 123 (6/6) | 271 (6/6) | 364 (6/6) | 397 (6/6) | 502 (6/6) | 520 (6/6) | 585 (6/6) | 821 (6/6) |
| standard GP (vertical lab) | 140 (6/6) | 288 (6/6) | 367 (6/6) | 394 (6/6) | 510 (6/6) | 544 (6/6) | 606 (6/6) | 860 (6/6) |
| conventional lab | 180 (6/6) | 349 (6/6) | 517 (6/6) | 676 (6/6) | 823 (6/6) | 867 (5/6) | 1,268 (4/6) | not reached (2/6) |

## What the speed is worth

Speed-up: the conventional lab's median days over the arm's, geometric mean over the parts where both reached the gate. Value: months earlier than the conventional lab at the median seed times the part's value per month, summed over parts; where the conventional lab's median seed misses the horizon the months are counted to day 1,826 only (a lower bound, marked >=).

| Arm | seeds reaching G4 | seeds reaching G5 | speed-up to G4 | speed-up to G5 | value of reaching G4 sooner | value of reaching G5 sooner | spend to G5 (median part) | qualification programs, all five years (median part) |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | 72/72 | 65/72 | 1.22x (n=4) | 1.11x (n=2) | >= $34.6M | >= $34.8M | $1,258k | $669k |
| BOFN (vertical lab) | 68/72 | 65/72 | 1.33x (n=4) | 1.24x (n=2) | >= $32.8M | >= $34.4M | $1,173k | $611k |
| standard GP (vertical lab) | 69/72 | 64/72 | 1.28x (n=4) | 1.13x (n=2) | >= $33.3M | >= $34.6M | $1,159k | $618k |
| conventional lab | 51/72 | 43/72 | - | - | - | - | $668k | $579k |

## P1-injector: NASA 1.2K LOX/GH2 shear-coax injector PC020 (Inconel 625)

Value: $591k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 900 a year at $52k each (main injectors built a year (one per engine), Western launch industry, any route; 40-70% printed today (est.)). FT-1 piece: face core, 36 mm, D40 plate (PRINT_FIRST #5).

Qualification program (thread 3): 29 rows, $354k-$1,848k; 5 powder lot(s) for G1; design values from 100 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **99** (68-224; 12/12) | **253** (146-287; 12/12) | **346** (308-531; 12/12) | **366** (337-557; 12/12) | **545** (474-768; 12/12) | **581** (498-807; 12/12) | **814** (661-1,046; 12/12) | **882** (703-1,112; 12/12) | $2,283k | 0 / 0 / 0 | >= 31.0 | 3 (G5) |
| BOFN (vertical lab) | **186** (92-232; 12/12) | **264** (219-292; 12/12) | **461** (339-788; 12/12) | **489** (364-812; 12/12) | **686** (568-970; 12/12) | **723** (616-997; 12/12) | **955** (842-1,243; 11/12) | **1,018** (905-1,283; 11/12) | $2,350k | 2 / 0 / 0 | >= 26.6 | 3 (G5) |
| standard GP (vertical lab) | **209** (157-228; 12/12) | **256** (222-322; 12/12) | **481** (365-564; 12/12) | **503** (384-595; 12/12) | **655** (559-792; 12/12) | **681** (595-835; 12/12) | **985** (827-1,318; 10/12) | **1,042** (881-1,395; 10/12) | $2,089k | 1 / 0 / 0 | >= 25.8 | 11 (G5) |
| conventional lab | **195** (188-206; 12/12) | **596** (547-628; 12/12) | **690** (634-771; 12/12) | **855** (759-935; 12/12) | **1,022** (976-1,092; 12/12) | **1,065** (1,005-1,117; 12/12) | **not reached** (1,230-not reached; 5/12) | **not reached** (1,264-not reached; 5/12) | $865k | 2 / 0 / 0 | - | 3 (G3) |

## P2-tank: SDL / Velo3D half-ESPA propellant tank (Ti-6Al-4V)

Value: $163k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 85 a year at $40k each (liquid-propellant tanks a year for ESPA-class and smaller spacecraft (CubeSats to about 180 kg), any route). FT-1 piece: wall and vane coupon, T3 plate (PRINT_FIRST #6).

Qualification program (thread 3): 28 rows, $258k-$1,193k; 3 powder lot(s) for G1; design values from 30 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **103** (70-122; 12/12) | **278** (251-294; 12/12) | **350** (303-479; 12/12) | **374** (323-504; 12/12) | **525** (453-609; 12/12) | **576** (477-644; 12/12) | **642** (520-708; 12/12) | **710** (572-784; 12/12) | $1,305k | 0 / 0 / 0 | 3.5 | 4 (G5) |
| BOFN (vertical lab) | **108** (78-149; 12/12) | **271** (243-301; 12/12) | **317** (297-354; 12/12) | **345** (318-377; 12/12) | **474** (434-507; 12/12) | **504** (457-546; 12/12) | **564** (501-612; 12/12) | **624** (559-691; 12/12) | $1,097k | 0 / 0 / 0 | 6.3 | 7 (G5) |
| standard GP (vertical lab) | **112** (78-178; 12/12) | **288** (269-313; 12/12) | **356** (335-408; 12/12) | **375** (355-430; 12/12) | **525** (461-594; 12/12) | **560** (485-625; 12/12) | **620** (525-673; 12/12) | **678** (563-741; 12/12) | $1,165k | 0 / 0 / 0 | 4.5 | 10 (G5) |
| conventional lab | **165** (157-175; 12/12) | **228** (226-280; 11/12) | **337** (294-574; 11/12) | **493** (448-715; 11/12) | **625** (564-836; 11/12) | **668** (615-872; 11/12) | **728** (693-927; 11/12) | **816** (742-978; 11/12) | $849k | 0 / 0 / 0 | - | 3 (G5) |

## P3-fuelnozzle: GE LEAP fuel nozzle tip (print proxy: Delavan nozzle tip exit end) (CoCr (Co-28Cr-6Mo))

Value: $428k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 42,000 a year at $2k each (LEAP fuel nozzle tips made a year (new engines plus spares and work in progress); all printed). FT-1 piece: Delavan exit end, 34 x 34 x 15 mm on D40 (or the LEAP tip at 0.395x).

Qualification program (thread 3): 25 rows, $2,870k-$24,289k; 5 powder lot(s) for G1; design values from 300 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **95** (51-229; 12/12) | **290** (270-308; 12/12) | **419** (389-856; 12/12) | **454** (414-895; 12/12) | **682** (539-1,103; 12/12) | **728** (565-1,140; 12/12) | **1,084** (859-1,460; 12/12) | **1,178** (963-1,558; 10/12) | $14,666k | 1 / 0 / 0 | >= 21.3 | 5 (G5) |
| BOFN (vertical lab) | **188** (95-234; 12/12) | **291** (253-301; 12/12) | **397** (315-496; 11/12) | **440** (359-531; 11/12) | **658** (501-740; 11/12) | **703** (532-781; 11/12) | **1,121** (813-not reached; 9/12) | **1,239** (904-not reached; 9/12) | $13,299k | 2 / 0 / 0 | >= 19.3 | 4 (G5) |
| standard GP (vertical lab) | **205** (145-225; 12/12) | **284** (261-314; 12/12) | **362** (342-435; 12/12) | **393** (372-471; 12/12) | **576** (530-669; 12/12) | **612** (554-707; 12/12) | **949** (796-1,134; 11/12) | **1,058** (878-1,278; 10/12) | $12,856k | 1 / 0 / 0 | >= 25.2 | 11 (G5) |
| conventional lab | **200** (190-212; 12/12) | **471** (346-593; 12/12) | **884** (624-991; 12/12) | **1,013** (758-1,121; 12/12) | **1,153** (958-1,299; 12/12) | **1,288** (1,146-1,460; 10/12) | **1,808** (1,625-not reached; 7/12) | **not reached** (1,730-not reached; 5/12) | $12,594k | 1 / 1 / 0 | - | 0 (G4) |

## P4-pylonbracket: Arconic A350 XWB pylon bracket (Ti-6Al-4V)

Value: $69k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 530 a year at $2k each (printed titanium brackets and fittings installed a year on the A350 and 787 (documented part types only)). FT-1 piece: 0.292x on D40, or a full-size section.

Qualification program (thread 3): 17 rows, $120k-$843k; 3 powder lot(s) for G1; design values from 90 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **103** (70-122; 12/12) | **278** (251-294; 12/12) | **330** (308-371; 12/12) | **348** (327-398; 12/12) | **462** (421-519; 12/12) | **513** (452-567; 12/12) | **578** (492-615; 12/12) | **639** (544-700; 12/12) | $929k | 0 / 0 / 0 | 1.5 | 4 (G5) |
| BOFN (vertical lab) | **108** (78-149; 12/12) | **271** (243-301; 12/12) | **330** (280-397; 12/12) | **354** (312-417; 12/12) | **443** (393-543; 12/12) | **480** (428-597; 12/12) | **525** (463-670; 12/12) | **578** (501-763; 12/12) | $796k | 0 / 0 / 0 | 3.5 | 2 (G5) |
| standard GP (vertical lab) | **112** (78-178; 12/12) | **288** (269-313; 12/12) | **349** (341-393; 12/12) | **371** (356-417; 12/12) | **486** (432-562; 12/12) | **528** (463-619; 12/12) | **579** (499-697; 12/12) | **640** (541-789; 12/12) | $895k | 0 / 0 / 0 | 1.5 | 7 (G5) |
| conventional lab | **165** (157-175; 12/12) | **228** (226-280; 11/12) | **306** (291-349; 11/12) | **434** (429-475; 11/12) | **521** (482-548; 11/12) | **564** (525-592; 11/12) | **616** (569-656; 11/12) | **685** (620-740; 11/12) | $486k | 0 / 0 / 0 | - | 1 (G5) |

## P5-kickbracket: F-22 cockpit kick-panel bracket (Ti-6Al-4V (was aluminum))

Value: $547k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 5,000 a year at $2k each (printed metal spare parts a year for US military aircraft (est.)). FT-1 piece: whole part at 0.6x, T3 (PRINT_FIRST #10).

Qualification program (thread 3): 15 rows, $83k-$497k; 3 powder lot(s) for G1; design values from 30 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **103** (70-122; 12/12) | **278** (251-294; 12/12) | **371** (330-448; 12/12) | **397** (351-472; 12/12) | **488** (450-562; 12/12) | **541** (519-614; 12/12) | **541** (519-614; 12/12) | **1,628** (1,195-not reached; 7/12) | $1,212k | 0 / 0 / 0 | >= 6.5 | 11 (G5) |
| BOFN (vertical lab) | **108** (78-149; 12/12) | **271** (243-301; 12/12) | **322** (299-358; 12/12) | **350** (319-381; 12/12) | **427** (393-454; 12/12) | **475** (428-511; 12/12) | **475** (428-511; 12/12) | **1,475** (1,120-not reached; 9/12) | $1,248k | 0 / 0 / 0 | >= 11.5 | 11 (G5) |
| standard GP (vertical lab) | **112** (78-178; 12/12) | **288** (269-313; 12/12) | **371** (347-460; 12/12) | **395** (369-477; 12/12) | **477** (422-571; 12/12) | **528** (458-643; 12/12) | **528** (458-643; 12/12) | **1,555** (1,152-not reached; 8/12) | $1,154k | 0 / 0 / 0 | >= 8.9 | 7 (G5) |
| conventional lab | **165** (157-175; 12/12) | **228** (226-280; 11/12) | **343** (299-568; 11/12) | **497** (462-722; 11/12) | **543** (506-764; 11/12) | **600** (565-816; 11/12) | **600** (565-816; 11/12) | **not reached** (1,473-not reached; 6/12) | $316k | 0 / 0 / 0 | - | 7 (G5) |

## P6-horn: PolarCube 118.75 GHz corrugated feed horn (AlSi10Mg (toward the 319 family, DAL issue 279))

Value: $73k a month earlier (thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)); 2,440 a year at $4k each (feed horns built a year for satellites, any route (Starlink-type phased arrays excluded)). FT-1 piece: aperture end, 17 x 17 x 14 mm on D40 (PRINT_FIRST #1).

Qualification program (thread 3): 17 rows, $51k-$188k; 1 powder lot(s) for G1; design values from 12 specimens.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service | spend to G5 (median) | first articles / design values / qualifications failed (median) | months sooner than conventional, G5 | median seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **154** (56-215; 12/12) | **273** (267-322; 12/12) | **360** (325-407; 12/12) | **375** (342-416; 12/12) | **406** (377-433; 12/12) | **414** (389-437; 12/12) | **506** (484-536; 12/12) | **531** (501-563; 12/12) | $413k | 1 / 0 / 0 | >= 42.6 | 5 (G5) |
| BOFN (vertical lab) | **138** (63-183; 12/12) | **299** (277-309; 12/12) | **486** (364-608; 12/12) | **501** (375-618; 12/12) | **530** (397-638; 12/12) | **535** (404-642; 12/12) | **606** (513-704; 12/12) | **624** (545-719; 12/12) | $595k | 0 / 0 / 0 | >= 39.5 | 6 (G5) |
| standard GP (vertical lab) | **167** (98-222; 12/12) | **314** (247-371; 12/12) | **460** (427-637; 12/12) | **469** (440-651; 12/12) | **495** (460-681; 12/12) | **503** (463-689; 12/12) | **592** (516-780; 12/12) | **616** (529-804; 12/12) | $551k | 0 / 0 / 0 | >= 39.8 | 7 (G5) |
| conventional lab | **643** (447-750; 12/12) | **913** (784-1,077; 12/12) | **1,238** (1,145-1,385; 12/12) | **1,255** (1,162-1,406; 12/12) | **1,278** (1,188-1,429; 12/12) | **not reached** (1,398-not reached; 6/12) | **not reached** (1,493-not reached; 6/12) | **not reached** (1,515-not reached; 5/12) | $243k | 1 / 2 / 0 | - | 9 (G4) |

