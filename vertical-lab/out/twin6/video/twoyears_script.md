# The two-year cut's script, round 6

> **Baseline, not results.** A test cut built on tier 1's rows (`like6.json` basis: tier 1) to prove the pipeline. Every number below is a baseline figure that tier 1b's rows replace; every frame of the video carries the same mark.

Every line as spoken in `twoyears.mp4`, at its time (83 lines). Written by `python -m twin.video.cut5 script` from the templates, filled from the round's tables; edit the templates, not this file. Templates by part:

- Two simulated years of alloy discovery: round 6: `twin/video/narration5.json`
- What is simulated: the lab and two search spaces: `twin/video/narration5.json`
- Round 6: what changed in the twin: `twin/video/narration5_intro.json`
- The function networks: each experiment beside its data: `twin/video/narration_exp5.json`
- The counters, and how to read the replay's plots: `twin/video/narration5_intro.json`
- The atomizer: a design target, next to the lab's record: `twin/video/narration5_intro.json`
- The replay: two years on one seed: `twin/video/narration5.json`
- The lab comparison, like for like: `twin/video/narration5_labs.json`
- Floor space: four labs, the same equipment and the same capacity: `twin/video/narration_floorspace.json`
- The takeaway: `twin/video/narration5_labs.json`
- Notes: real, assumed, simulated: `twin/video/narration5_intro.json`

## 0:00 Two simulated years of alloy discovery: round 6

- **0:01** (open1) This is a simulated benchmark, in round 6: two alloy discovery campaigns, replayed for two years in a digital twin of our planned automated lab, from the day the money arrives.

## 0:13 What is simulated: the lab and two search spaces

- **0:14** (open2) Some of it comes from real sources: the lab's design and its 3-D model, footage from our own atomizer, the search spaces in the two proposals, and published prices. Everything else is simulated: every alloy, every measurement, and every result.

## 0:59 Round 6: what changed in the twin

- **1:00** (chg1) Round six starts the clock on the day the money arrives, and runs for two years. Money is tracked, not limited: in both labs, every rule that stopped spending is gone. Used equipment is priced from real listings, the atomizer's crucibles come in pre-coated pools, and the HPC stream gives the policies 64 times as many candidates a day.
- **1:23** (chg2) Then the changes from watching the last cut. A failed atomizer run is redone once with a new cup, or the lot is stopped and another experiment started. A campaign on a new alloy family begins with a literature search. EBSD gets its own set-up, at 70 degrees. Noise is added where it was missing, and nothing is admitted while a station it needs is booked more than 28 days ahead. The baseline runs replayed in this test cut have none of them; tier 1b's runs have all of them. Every lead time, price and decision window here is a stand-in.

## 1:58 The function networks: each experiment beside its data

- **1:59** (dag1) Each campaign is a function network: a chain of steps, where each step's results feed the next. BOFN, Bayesian optimization over function networks, models every step, not just the final score.
- **2:14** (exp1) Here is each step itself, for one alloy from each campaign: the experiment, and the data it makes. Everything is simulated by the twin, unless a label says otherwise.
- **2:26** (see1) A campaign on a new alloy family now starts by reading: a literature search, about 4 weeks of half a graduate student's time, before its first experiment.
- **2:36** (see2) Until it ends, the optimizer proposes nothing, while the rest of the lab carries on. These baseline runs leave the search out.
- **2:48** (comp1) The aluminium alloy is design number 745553: aluminium with five additions, cerium the largest.
- **2:58** (comp2) On this map, it is one of 1307 designs in this run's log. The HPC stream's 89.7 million candidates are counted, not drawn.
- **3:09** (comp3) The copper alloy is design number 823567: a nickel aluminium bronze, with manganese and a little titanium.
- **3:21** (sch1) CALPHAD comes first. As the melt cools, a Scheil model follows how much of it has frozen. This curve is the one the optimizer sees.
- **3:31** (sch2) The twin's hidden truth differs from the node's curve, as a real alloy would.
- **3:41** (sch3) From its curve, the network takes two numbers: the liquidus, and a hot-cracking index.
- **3:47** (sch4) Every run in round six used this open node. The Thermo-Calc stand-in was never bought.
- **3:55** (am1) The twin stands in for the AM module with a moving point source of heat. It gives the melt pool's width and depth, and how fast the metal cools.
- **4:11** (am2) This is not Thermo-Calc output, and no run bought this node. But the same model decides the porosity of every simulated build.
- **4:22** (dag2) For aluminium, the lab makes each alloy's powder itself. Then each alloy is printed, and every build is checked.
- **4:29** (atm1) This footage is real: our own atomizer, running aluminium. The size distribution beside it is the twin's, for this alloy.
- **4:38** (atm2) Here, one of three runs failed, and 13 percent of the charge ended up in the printer's size range.
- **4:46** (fai1) When an atomizer run fails, its camera and the weighed collection cup show it, and the lab reads the cause: right 80 percent of the time, by assumption.
- **4:57** (fai2) Read as chance, the run is redone once, with a new charge cup. Read as its inputs, or failed twice, the lot stops, and the optimizer starts another experiment.
- **5:08** (fai3) These baseline runs leave this routine out.
- **5:14** (prt1) One build is nine cubes, each at its own laser power and speed.
- **5:24** (prt2) Each cube's density and crack reading goes on the map. Too little energy leaves lack of fusion. Too much makes keyhole pores.
- **5:34** (prt3) One build gives the network's print node nine data points.
- **5:40** (ded1) Copper is deposited, not printed: a laser melts metal powder blown into its focus, track on track.
- **5:48** (ded2) Each new alloy gets small deposits at four settings. A larger block waits for one at least 98 percent dense and nearly crack-free.
- **5:57** (ded3) These are example settings, not the campaign's: at them, this deposit is 95.2 percent dense.
- **6:05** (sem1) In the SEM, one electron beam scans the sample line by line. With the sample flat, three detectors each catch a different signal.
- **6:14** (sem2) Secondary electrons show the powder's surface. Backscattered electrons show the section's pores and cracks. X-rays give the elements.
- **6:23** (sem2b) Diffraction needs a second setup: the section is tilted to 70 degrees, toward the EBSD camera, and scanned again. That gives each grain's orientation.
- **6:34** (sem3) Every image here is simulated by the twin, for this alloy.
- **6:38** (sem4) The network uses three of them: satellites on the powder, the section's pores and cracks, and the grain size. EDS only checks the composition.
- **6:50** (pip1) PIP presses a 1 millimetre ball into the polished part, then profiles the dent it leaves.
- **6:58** (pip2) A model of the test is fitted to that profile. The law it finds is a stress-strain curve, with no bars machined.
- **7:06** (pip3) Here it reads a yield of 494 megapascals, against 454 from the bars. It can't see fracture, so it gives no elongation at break.
- **7:18** (mec1) Bars are aged straight from the as-built state, then pulled. The furnace profile here is only illustrative: the twin models the strength it leaves.
- **7:28** (mec2) The curve is the twin's simulated record of the test, up to fracture.
- **7:39** (mec3) Yield strength, 454 megapascals, and elongation, 6.3 percent, are the two numbers the network keeps.
- **7:49** (dag3) For copper, a one-hour corrosion screen ranks the DED deposits, and thirty days in seawater come before a utility is known.
- **7:57** (cor1) After an hour at rest, two quick scans give an early corrosion rate and a breakdown potential.
- **8:05** (cor2) In immersion, the coupon is weighed on days 1, 3, 7 and 14. After any reading, the policy may stop it.
- **8:16** (cor3) On day 30 it is cleaned and weighed: 15.8 micrometres a year.
- **8:30** (dag4) Both campaigns share one lab. From here on, each step is an icon that lights up while it runs.

## 8:40 The counters, and how to read the replay's plots

- **8:40** (cnt1) Three counters run through the replay. Designed means computed candidates: a stream on the HPC evaluates 122,880 a day, at full capacity and outside the experiments' cost. The policy sees 4096 new ones a day.
- **8:59** (cnt2) Made means powder lots, or alloys made. Tested means alloys through the full chain: in the replayed run, 41 aluminium alloys and 64 copper alloys.
- **9:11** (cnt3) Early stopping means only promising alloys finish every step.
- **9:17** (cnt4) In the replay's plots, the solid curve is the best new alloy tested so far in the automated lab, and the dashed curve is the conventional lab, on the same seed and policy. The dotted lines are the two targets.
- **9:31** (cnt5) Money is shown as cumulative spend in each lab, not as a budget bar. And when best so far goes flat, the replay says why.

## 9:41 The atomizer: a design target, next to the lab's record

- **9:42** (atm1) Once its cell is integrated, the automated lab's atomizer runs around the clock at a derived cycle: about 2.2 hours per aluminium composition, or 76 a week. That is a design target, not a demonstrated rate.
- **9:57** (atm2) It needs 6 to 8 pre-coated crucibles per alloy family in rotation. The lab has one today, and the twin buys pools of 8 and 6 on day zero. The lab's record so far is 10 runs in 43 days, about 1.6 a week. Before the cell, and in the conventional lab, the twin assumes 8 a week.

## 10:19 The replay: two years on one seed

- **10:20** (rep1b) The replay starts on the day the money arrives, and every station is ordered. Money is tracked, not limited: no budget stops either lab. There is no lab yet.
- **10:31** (rep2) This is seed 6 of 16, with time-aware BOFN in the stocked automated lab: the median seed for both campaigns together. It stays the same seed to the end.
- **10:42** (rep3) Day 65. The space is ready, and equipment comes in. A station is see-through until it is online, and until the cell is integrated, people run each of them.
- **10:53** (rep3b) Meanwhile the first alloys are made on the existing atomizer and printed at the partners: the panel on the left lists what runs outside the new lab. Under each plot, a line says why its curve is not moving yet.
- **11:07** (rep4) Day 194. The Shuttles and the mobile units are integrated. From here, the run's own bookings move the 3-D model: trays to the openings and units to the docks, round the clock.
- **14:58** (rep7b) Now both curves are flat, but neither lab stops. Nothing tells the automated lab to stop, and money is tracked, not limited: it keeps spending, about 4 thousand dollars a week, and still starts about 47 new designs a week. It waits on busy stations and immersions, never on money. The conventional lab keeps spending too: by day 700 it has spent 268 thousand dollars. Both of its campaigns have passed both targets.
- **15:26** (rep8) In this seed, the automated lab's best new alloys end at 0.80 for aluminium and 0.75 for copper, and the conventional lab's at 0.78 and 0.68. One seed is an example, not a result. The comparison over all 16 seeds comes next.

## 15:49 The lab comparison, like for like

- **15:51** (lab1) Now the lab comparison, like for like: the same policy in both labs, on the same 16 seeds. Each cell is the conventional lab's median day over the automated lab's, with its interval. Above one, the automated lab got there sooner.
- **16:07** (lab2) With both labs stocked, the automated lab is clearly sooner in zero of the twelve cells for the first two targets, and in five of six for the third.
- **16:17** (lab3) With both ordering metal as they go: ten of twelve, and five of six. Where it isn't clearly sooner, the interval includes one; in the grey cells neither lab got there in half its seeds.
- **16:29** (sh1) The two labs share more than the atomizer: twenty-six station roles, from the partners' sessions to the SEM, the immersion tanks and the people, and the automated lab's robot cell besides. A role binds when its busiest quarter is over 70 percent busy.
- **16:47** (sh2) With BOFN and both stocked, the automated lab is bound by the MX-Lab DED, the atomizer and the operators. The conventional lab is bound by Mines' X2 sessions, the MX-Lab DED and the atomizer.
- **17:04** (mon1) Money is tracked, not limited, in both labs, and nothing tells a lab to stop. By day 730, with BOFN and both stocked, the automated lab's campaigns have spent 4.7 million dollars, and the lab itself 5.9 million dollars, most of it equipment. The conventional lab's campaigns spent 348 thousand dollars.
- **17:28** (mon2) With fixed costs from the day each item is online, a new aluminium alloy costs about 19 thousand dollars in the automated lab and 27 thousand dollars in the conventional lab. A copper alloy, 104 thousand dollars and 51 thousand dollars.
- **17:46** (why1) Why each lab waits. At its pacing stations, the automated lab's idle days are mostly a busy station, person or crucible, the limit on work in progress and a person's sign-off; the conventional lab's, a busy station, person or crucible and the limit on work in progress. Neither ever waits for money.
- **18:08** (later1) Two parts are placeholders until later tiers. How much the people's decision windows matter: not run yet; it needs a later tier's arms with longer and shorter windows. And the purchasing look-back: with BOFN and both stocked, about 193 item-weeks of shortage in the automated lab could not be avoided by any order placed on day zero, and 194 in the conventional lab.

## 18:35 Floor space: four labs, the same equipment and the same capacity

- **18:36** (f1) Forty-three instruments, laid out four ways. These are design layouts, not built labs.
- **18:42** (f2) First, a conventional materials lab, grouped by workflow: rooms for powder, the metal printers, the machine shop, the furnace and the SEM, and open benches for the rest.
- **18:54** (f3) Benches are thirty inches deep and aisles five feet wide, with service space behind every floor machine. Measured to its walls, it comes to 4,280 square feet.
- **19:07** (f4) Next, the same floor plan, automated. Mobile robots drive the routes people walked, with fixed arms, docking targets and sample racks at the stations.
- **19:19** (f5) The floor area stays the same. And a robot docked in a five-foot aisle leaves too little room for another to pass.
- **19:27** (f6) The vertical lab. Two Kardex Shuttles come in, and every benchtop instrument moves onto a tray.
- **19:41** (f7) The floor machines rearrange along one robot aisle, and the floor area falls to 3,145 square feet, with room for the safety rules: working space behind each Shuttle, and at least two meters wherever robots and people share an aisle.
- **20:01** (f8) Side by side, the vertical lab needs 27 percent less floor: 13.7 instruments per thousand square feet, against 10.0.
- **20:11** (f11) Laid out so robots can dock and pass, a flat lab needs 4,290 square feet. And by capacity, the Shuttles hold 45 trays: 14.3 tray positions per thousand square feet, against 7.1 laid out flat.
- **20:28** (f9) In the vertical lab, most of the floor goes to the floor machines, their clearances and the robot aisle, the same as in the flat layouts for robots. And the Shuttles stand 9.15 meters tall, so it needs a high bay.
- **20:43** (f10) For scale, Emerald Cloud Lab in South San Francisco held more than a hundred items of equipment in about 15,000 square feet.

## 21:02 The takeaway

- **21:03** (take1) So, from tier 1's baseline, which tier 1b replaces. Like for like and both stocked, the automated lab was clearly sooner in zero of twelve cells to the first two targets, and five of six to the third.
- **21:17** (take2) What binds is stations and people: in the automated lab, the MX-Lab DED, the atomizer and the operators. Neither ever waits for money.
- **21:27** (take3) Money is tracked, not limited. Per new aluminium alloy, with fixed costs, about 19 thousand dollars in the automated lab and 27 thousand dollars in the conventional lab.

## 21:41 Notes: real, assumed, simulated

- **21:42** (note1) Everything here is simulated: the alloys, the results, and every measurement, with modelled noise not yet calibrated on the lab's instruments. The facility window, every lead time, the decision windows, the HPC allocation, and the atomizer's design cycle are assumptions and stand-ins; used-equipment prices come from listings, not quotes. It shows how two lab designs and their policies interact in a model, not what the real lab will find.
