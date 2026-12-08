# Every point Sterling has raised on #303 and PR #318, and where it stands

Sterling, 2026-11-07: "You probably still have a lot to do if you carefully comb through all my feedback here and do
some careful thinking, considering that this is meant to help us simulate as realistically as possible in order to
make things more seamless in an actual implementation."

This ledger is the comb-through. It covers every comment Sterling wrote on issue #303 (Oct 27 – Nov 3) and on PR #318
(Nov 3 – Nov 13). Each point is checked against this branch: the code, the notes and the committed renders, as of
round 10's start (`813e74e`). Status:

- ✅ done
- 🟡 partly done
- ❌ not done
- ↪ superseded by a later ask
- 💬 a question, answered

Round 10's outcome for each open point is in the last column.

## What is still open, and what round 10 does about it

| From | Point | Status before round 10 | Round 10's plan | Outcome (2026-11-07/08) |
|---|---|---|---|---|
| #303, Nov 3 | Three each of the OT-2, CubXL, H2D, A2L and A1 mini | ❌ Built only on the unmerged side branch `claude/issue-303-20261103-1726` (`39db74a`). The current lab has one OT-2, one CubXL, one H2D, one A1 mini and no A2L | lab stream: what adding them takes (trays, a third Shuttle, docks), as a plan for Sterling to decide | ✅ a plan, not a render: [`three_each.md`](three_each.md). 4-5 new trays and a third Shuttle either way, so the Aconity and the packaging station would move; for Sterling to decide |
| #303, Nov 3 | Scaling to 50 ft, an array of VLMs serviced by a rail | 🟡 On the same side branch: eight 15.15 m Shuttles and a UR10e on a rail. The rail was dropped on Nov 4 ("Just stick with the mobile manipulator setup"), and the array isn't in the long-form | open: a mobile-base version of the array | ❌ not started |
| #303, Oct 27 | "Design and build our own [VLM], including making sure it meets ASHRAE requirements" | ❌ never answered | vendors PR: `procurement/build_our_own_vlm.md` | ✅ #331 (merged here in round 21): [`build_our_own_vlm.md`](../procurement/build_our_own_vlm.md): buy the lift, build what sits on and around the trays |
| PR, Nov 3 19:45 | Real data in every visualization "wherever possible" | 🟡 The only measured data on screen are the c3k0n5 SEM images and the particle count from them. Every other panel is badged computed or illustrative | open: needs the lab's own measurements | 🟡 unchanged |
| PR, Nov 3 19:49 | The PCB line | 🟡 It has no reflow oven; tray H's right end was left free for one | lab stream, if cheap | ✅ a Puhui T-962A reflow oven on tray H (`e860058`) |
| PR, Nov 4 04:11 | Refit every model to footage, piece by piece | 🟡 Done so far: ten models, the rePowder (#327, first pass) and the 68FM-100 (AT6 footage, round 8). Not refitted: the nanoindenter, sieve shaker, glovebox, wire EDM, MX400 and the round-4 lab models. The VibroMet 2 is only a caption | repowder stream continues #327: clamps, fittings, door, viewport | 🟡 #327's second pass: the chamber door hinged at the back, the swing-bolt clamps, the viewport, a second held-out frame |
| PR, Nov 4 18:26 | A sideways tensile tester on a tray | 🟡 The zwickiLine Z5.0 TN fits, but at 5 kN it can't pull the route's 14.8 kN E8 bar. No horizontal frame with a published size reaches 15 kN | vendors PR asks Tinius Olsen, ADMET and ZwickRoell | 🟡 #331 drafts the question to all three makers ([`procurement/characterization.md`](../procurement/characterization.md), sections 10 and 11); no answer yet |
| PR, Nov 5 00:37 | "Are there other things like that [the catch shelf], that you didn't address yet?" | 🟡 Round 9 left collisions: chapter 6 at 456 frames, chapter 4 at 19, chapter 3 at 7, chapter 7 at 1; chapter 5 and the MiR bodies weren't audited | prep stream (chapter 6) and checks stream (chapters 3, 4, 5 and 7, and the MiR bodies) | ✅ chapter 6: 456 → 0 frames, re-rendered; chapter 4: 19 → 0 of 1,028, re-rendered; chapters 3 and 7: 0 in the changed sub-steps, fixed in code, their renders older. The MiR bodies still aren't audited |
| PR, Nov 5 00:37 | "Self-inconsistency" (9:09) | 🟡 Fixed for 9:09 in round 8. Round 9 didn't re-render the set-up, services, hookups, bay-camera or finale clips, so they show round 8's coloured lids, the v2 doser and the bay without its floor | lab stream re-renders them; upkeep-model re-renders the finale | ✅ the set-up movie, services, hookups and bay-camera clips re-rendered on round 9's lab, and the finale. The set-up's first render showed tinted jars on trays N and O: fixed (`54c3bdb`) and re-rendered |
| PR, Nov 5 22:56 | The rePowder model faithful to the real machine (hinges, clamps) | 🟡 #327's first pass: the lid hinges at the back, the latch and the bolt. Chapter 2 still opens the lid about the old hinge | repowder stream continues #327; chapter 2 adopts it once #327 is merged | 🟡 as #327 stands; chapter 2 adopts it once #327 is merged |
| PR, Nov 5 22:56 | Tensile bars at several orientations through the EDM | 🟡 #328 has flat, vertical and 45° bars as figures. Chapter 5 animates flat and vertical bars; 45° isn't animated | open | 🟡 unchanged |
| PR, Nov 7 | Maintenance over the long term, in the workflows | ❌ new | upkeep-model and upkeep-clip streams | ✅ [`upkeep.md`](upkeep.md), the upkeep clip, and the finale with maintenance on screen |
| PR, Nov 7 | The doser cup raised close to the nozzle on a platform, or a funnel | ❌ new: the vessel's mouth is still 153-156 mm under the exit, as in v5 | doser stream | 💬 a block can't work in v5: the parked carriage is 12.6 mm over the HR-202i. The vial needs no funnel; the cups should have one per powder, designed and checked, not yet in chapter 1 ([`multidoser.md`](multidoser.md)) |
| PR, Nov 7 | Contacts, specs and RFQ answers for every part | ❌ new | vendors PR | ✅ #331, first and second pass: of 88 contacts, 45 verified, 27 partly, 16 unverified. Merged here in round 21: [`procurement/`](../procurement/) |

## Issue #303

| Date | Point | Status | Where |
|---|---|---|---|
| Oct 27 17:44 | An animated visualization like the org page's, in the repo's style: GIF and MP4, assembly and disassembly, real equipment models | ✅ | `animate.py`, `out/mp4/vlm_*.mp4` |
| Oct 27 18:09 | Could we design and build our own VLM to ASHRAE, given the safety risks? | ❌ never answered | round 10: vendors PR, `procurement/build_our_own_vlm.md` |
| Oct 27 18:32 | The arm should do an actual workflow, not move side to side | ✅ | every chapter since round 2 |
| Oct 27 18:32 | The latest multi-doser CAD from powder-doser | ✅ chain carousel v5 at `353dae7`, which is still PR #185's head | `carousel.py`, `multidoser/`, `notes/multidoser.md` |
| Oct 27 18:32 | The large bay opening; fine-tune against Kardex's images | ✅ 996 mm since round 7 | `vlm.py`, `notes/kardex_opening.md` |
| Oct 27 18:32 | Equipment loaded onto the trays one at a time before any workflow | ✅ | `animate.py loading`, `setup_lab.py` |
| Oct 27 18:32 | A UR10e (or UR7e or UR3e) instead of the PiPER, chosen for clearance | ✅ UR10e | `README.md` "The arm: why a UR10e", `reach.py` |
| Oct 27 18:33 | Show the clad VLM before the see-through one; upload to YouTube | ✅ | `vlm_assembly`; `out/youtube.md` |
| Oct 27 18:36 | The rePowder from DAL's best model | ✅ refined further in #327 | `repowder/model.py` |
| Nov 3 17:25 | Three OT-2s, three CubXLs, three H2Ds, three A2Ls, three A1 minis | ❌ only on the unmerged side branch `claude/issue-303-20261103-1726` | above |
| Nov 3 17:25 | Atomizer just off to the left, Aconity MIDI just off to the right, both facing inward | 🟡 left and right are kept. Since round 7 both face the aisle, where the MiR250s dock (`setup_lab.FLOOR_PLAN`), not each other | `setup_lab.py` |
| Nov 3 17:25 | Is the vial oriented correctly for the doser? | ✅ upright since round 9 | `notes/multidoser.md` |
| Nov 3 17:25 | Scaling to 50 ft with an array of VLMs on a rail | 🟡 side branch only | above |
| Nov 3 17:35 | OpenFlexure (delta and v7, reflectance) | ↪ built in rounds 3-5, then dropped at Sterling's request (Nov 5) | `openflexure.py` |
| Nov 3 17:35 | PIP with sample placement; desktop XRD opening and closing; desktop SEM with EDS and EBSD; gloveboxes; polishing; nanoindenter; furnace; small and full-size Instron; laser diffraction; wire EDM | ✅ all modelled and in the chapters | `instruments*.py`, `r8_*.py`, chapters 4-7 |
| Nov 3 17:35 | A rail as a backup, using Vention's CAD through the Pi | ↪ built (`instruments.RAIL`), then removed (Nov 4 18:26) | `notes/maintenance.md` |

## PR #318

### Nov 3 19:45: tray services, set-up, DAL's workflow, more instruments

| Point | Status | Where |
|---|---|---|
| Quick disconnects on the trays for gas, liquid and power; connect automatically in the bay | ✅ Stäubli CombiTac at each tray's back-right corner, mating sideways in each slot and in the bay | `services.py`, `notes/services.md` |
| Retractable cabling (a tether) | ↪ modelled in round 4, removed Nov 4 ("overcomplicates things") | |
| UPS as the alternative; an N₂ generator; self-contained chilled water; heat | ✅ a UPS on every tray; N₂ and the chiller beside the VLM; about 7 kW of heat worked out | `notes/services.md` |
| The whole lab set up from scratch: arms installed, every tray loaded | ✅ re-rendered each round. Round 9's version wasn't rendered | `setup_lab.py`; round 10: lab stream |
| Go through DAL for every workflow step | ✅ 17 steps mapped | `notes/dal_workflow.md` |
| Sieving the powder: an automated module, or the arm | ✅ a sieving cell with a tipper, plus the wash module (round 9) | `alloy_print.py`, `sieve_station.py` |
| A VHX with the LIBS module | ✅ VHX-7000 + EA-300, refitted | `instruments_char.py`, `notes/refine_vhx.md` |
| Desktop XRF | ✅ Bruker S2 PUMA | |
| A sixth OpenFlexure, in an array on a sub-tray | ↪ done, then dropped (Nov 5) | |
| Rail low on a pedestal versus a mobile manipulator; a warehouse version | ✅ studied (`out/rail_vs_amr.json`). Mobile base only since Nov 4 | `warehouse.py` |
| Find the real-VLM video | ✅ ck8QJhVqPiY, the long-form's opening | `out/footage/` |
| Upload the videos | ✅ | `out/youtube.md` |
| Plate out of the MIDI → wire EDM → tensile tester | ✅ chapter 5 | `alloy_workflow.py` |
| An automated packaging station with labels and fixturing | ✅ | `instruments_lab.py` (packaging) |
| The stream cameras: on the modules or the trays? An overhead one at the bay; several per tray | ✅ on the trays, plus one over the bay with its own sequence | `services.py`, `notes/services.md` |
| Cabling: tidy wired power | ✅ | `vlm_cabling` |
| The CubXL set up for corrosion, per DAL | ✅ DAL PR #180's deck | `cubxl_rig.py`, `notes/cubxl_corrosion.md` |
| Each machine shown at work inside, the rest faded, with real data such as SEM images | 🟡 cutaways throughout; the real data are only the c3k0n5 SEM images and the particle count | `data_panels.py` |
| Could a HIP fit on the VLM? | 💬 no: 1300 mm tall and 1100 kg | `README.md` |
| A freestanding DED machine | ✅ InssTek MX-Lab | |
| Stacked PRs for sub-agents | ✅ #320, #321, #327, #328 | |

### Nov 3 19:49: fabrication

| Point | Status | Where |
|---|---|---|
| Desktop LPBF on the VLM | ✅ SnowX SnowPod (tray I) | `fab_metal.py` |
| Any DED on a tray? | 💬 none fits at 727.5 mm. At 996 mm the MX-Lab fits by height, but its load per area is 2.3× the tray's rating | `notes/kardex_opening.md` |
| Resin printers | ✅ Form 4 ×2, Form Wash, Form Cure (tray G) | `fab_resin.py` |
| Automatic pick-and-place (open source) and a PCB stencil printer | 🟡 Opulo LumenPnP and DDM Novastar (tray H); no reflow oven yet | `fab_pcb.py` |

### Nov 3 21:08 – 21:16: charge cups, no disassembly, render style

| Point | Status | Where |
|---|---|---|
| Charge cups (Al and Cu), with the plugs going in, instead of a vial; the full alloy workflow | ✅ chapter 1 onwards | `alloy_charge.py`, `charge.py` |
| No need to take the equipment off at the end | ✅ | |
| Too much sheen | ✅ | `scene.py` |
| Furnace door swings the wrong way; OpenFlexure legs don't follow the stage; PIP platen distorted; grey bar through the disc | ✅ all four | round-4 fixes |

### Nov 4 04:04 – 04:34: bigger bay, refits, round 5, maintenance access

| Point | Status | Where |
|---|---|---|
| Does Kardex have a larger bay? | 💬 Kardex publishes only 727.5 mm. Sterling found Modula's Bay M (895 mm) and XL (1,295 mm); the model uses a used unit's 996 mm | `notes/kardex_opening.md`, `notes/lab_r8.md` |
| Refine the equipment from the SOP videos and others; register models to frames; use the Pi | 🟡 see the summary | `register.py`, `notes/refine_*.md` |
| "We can atomize far more than 80 grams": four charges, and the 400 cm³ crucible | ✅ | `notes/alloy_atomize.md` |
| Find Kardex's extended brochures | ✅ searched; only 727.5 mm is published | `notes/kardex_opening.md` |
| With a taller opening, what's enabled, e.g. the MX-Lab? | 💬 | `kardex_tall.py` |
| MuJoCo for the collisions | ✅ `interference.py`, plus FCL in `collide.py` | |
| The robot takes the sieve stack apart and depowders, with a second arm or clever hardware if needed | ✅ tipper, wash module, depowdering box | |
| Funnels allowed, but one per material | ✅ in round 5. v5 has no funnel; round 10 revisits it | doser stream |
| The rail's cable chain | ↪ done, then the rail went | |
| Stream cameras from real parts (robot-arms' Pi 5 models), adjustable | ✅ | `services.py` |
| A real balance, not a load cell (an A&D 0.1 mg) | ✅ HR-202i | |
| Cut to the lab's own atomizer footage: rods melting, the stream hitting the plate, the powders; the sieved Cu image | ✅ chapter 2's footage, and Gage's sieved NAB jars in chapter 3 | `out/footage/` |
| The press needs a sliding nest and an ejector | ✅ shuttle, ejector pin and catch ring | `vacuum_press.py` |
| How trays come out for maintenance, given the rail | 💬 Kardex's full tray extraction at the front, once the MiR drives off | `maintenance.py`; round 10 animates it (upkeep-clip) |

### Nov 4 05:03 – 06:55: arm collisions, the press, uploads, the long-form

| Point | Status | Where |
|---|---|---|
| The arm ignored collisions: through the MiR and the vial holder | ✅ FCL checks, IK branch choice and RRT-Connect; every chapter audited | `collide.py`, `notes/arm_collisions.md` |
| The plug pressed home to a tonnage, in a vacuum press: find a model and a video | ✅ Specac Atlas Autotouch 15T, 3.2 t under vacuum | `vacuum_press.py`, `notes/vacuum_press.md` |
| Upload every video | ✅ | `youtube_upload.py` |
| One long-form with chapters | ✅ each round since | `longform.py` |

### Nov 4 18:26: round 7's list

| Point | Status |
|---|---|
| Keyence monitor interference; remote in with a Windows x86 SBC | ✅ The controller *is* the monitor, so it stands sideways, with a PiKVM for remote use |
| AprilTags only facing up → cubes | ✅ |
| Show the UPSs and automatic hookups in storage and in the bay; layout effects | ✅ `vlm_hookups`; the tray plan includes the UPSs |
| The overhead bay camera: its own sequence, operator's view and its own view | ✅ `bay_camera` |
| Storage trays for samples, vials, cups and plugs | ✅ tray J |
| What are the yellow boxes? | 💬 power and network drops; now grey and labelled |
| Assume the 996 mm opening | ✅ |
| A glovebox on a tray | ✅ our design (tray K) |
| A tensile tester on its side on a tray | 🟡 zwickiLine Z5.0 TN, 5 kN |
| Trays used in real workflows, not just presented | ✅ chapters 4-7 |
| The atomizer interfered with the rail | ↪ the rail is gone |
| Why the OT-2? | ✅ tray A's liquid station for the corrosion screen (digital-wetlab PR #83) |
| CubXL volumes to real pipettes; DAL #180's configuration | ✅ |
| Why dose salt? Dose alloy precursors into charge cups and atomized powder for the CubXL | ✅ |
| Do the docks interfere with the lift? | 💬 no, `dock_lift_clearance` |
| Tray A's camera captures the room | ✅ moved |
| Remove the retractable line | ✅ |
| DAL's DAG, introduced gradually | ✅ `route_dag.py` |
| An autonomous CNC | ✅ Makera Carvera |
| A hardness tester | ✅ Mitutoyo HM-220 |
| The vacuum press appearing out of nowhere | ✅ loaded in the set-up |
| MiR storage: no insertion gap, too high | ✅ low pockets with lead-ins |
| The pressed cup unstable on the ejector | ✅ catch ring |
| Mobile manipulator only | ✅ |
| The atomizer lid's clamp; is the base heavy enough? | ✅ latch and bolt; ballast; two arms since round 9 |
| Gripper versus the sealing rod; dropping cups from height; a custom end effector | ✅ the slim tong |
| A camera on the gripper | ✅ RealSense D405 |
| Speed up the melt footage | ✅ 2× |
| Crucible automation is very hard | ✅ written up: `notes/crucible_automation.md`. The crucible stays a person's job |
| Fume hoods | ✅ Labconco ducted (floor) and Sentry Air ductless (tray M) |

### Nov 5 00:37: round 8's list

| Point | Status |
|---|---|
| 9:09 self-inconsistency | ✅ there, 🟡 elsewhere (see the summary) |
| Vibrant service-line flow over the top | ✅ muted in round 8 |
| The whole lab at speed: hour, day, week, month, with dataset sizes and alloys tested | ✅ `timelapse.py`. Round 10 adds maintenance to it |
| The Al 6063 melt-stream "dud" | ✅ replaced by the MS&T 2026 stream |
| Unsieved jar first, then sieved results after the sieving | ✅ |
| Candy-coloured powder | ✅ grey, then a legend, then grey |
| SEM of the Al the lab actually atomized | ✅ c3k0n5, DAL #157 |
| Bars would bounce off the catch shelf | ✅ comb with walled slots |
| Other things like that not yet addressed? | 🟡 this ledger |
| IPA rinse capped first | ✅ |
| Instron's automated loading from their videos; refit the model | ✅ AT6-style |
| An EOS-class printer, aerospace parts, ship-part repair | ✅ EOS M 400-4, Meltio cell |
| The mounting press and its full procedure; machining steps; a metal mount | ✅ MX400, steel mount faced on the Carvera |
| Elevated-temperature tensile tests | ✅ 200 °C |
| Swapping grits with the retaining ring | ✅ pre-loaded discs from a magazine; 🟡 the swaps collide (round 10 fixes) |
| What's the box right of the SEM? | 💬 Oxford AZtecOne, labelled |
| A conductive path from the mount to the SEM stage, mounted on the stage | ✅ grounded holder cup with a spring plunger |
| PIP and nanoindentation need a rigid backing | ✅ steel mount |
| The puck's weird self-motion; what's inside the indenter | ✅ |
| Laser diffraction too quick; show each technique's data | ✅ cutaway and PSD; data panels after each technique |
| MiniFlex angle, door, data, in line with a tray | ✅ |
| Powder XRD sample prep (Edison) | ✅ back-loading, no grinding |
| VHX alignment | ✅ |
| How the XRF sample moves inside | ✅ the S2 PUMA's own lift |
| Why OpenFlexures, and why both kinds? | ↪ dropped |
| Heat treat tensile specimens, not bars | ✅ E8 subsize dogbones |
| What was the CNC for? | ✅ facing the steel mount |
| No HF | ✅ Weck's reagent; ICP-MS sent out |
| Hundreds of powder jars | ✅ 581 |
| One long video, not many uploads | ✅ |

### Nov 5 15:29 – 15:35: the failed runs

| Point | Status |
|---|---|
| Why did it fail again? | 💬 The runner was shut down for overload, not by the token |
| At most three renders at once; pick up the other PRs; check for new comments every 30 min | ✅ `runner_guard.py`, improved again in round 10 |

### Nov 5 22:56: round 9's list

| Point | Status |
|---|---|
| The new multi-doser in vial and cup dosing, the balance underneath | ✅ v5 + HR-202i |
| 8:37 vial lying flat | ✅ upright |
| The CubXL magnet holds one cap: where's the other? | ✅ parked on an empty vial |
| Technicolor jars | ✅ in the clips re-rendered in round 9; 🟡 the set-up, services and finale (round 10: lab, upkeep-model) |
| A real floor under the tray in the bay | ✅ in the model and round 9's renders; 🟡 the same four older clips |
| Both arms to open the atomizer; heavy, low bases | ✅ |
| A PR to make the rePowder faithful | 🟡 #327, first pass |
| Automated sieve-stack cleaning | ✅ wash module |
| Is glass OK for powder jars? | 💬 yes for small lots, with PTFE-lined caps and grounded racks; metal for fines |
| MIDI door swings the wrong way | ✅ lifts about its top edge (from photos of the MIDI+; worth checking on the machine) |
| Mastersizer view | ✅ |
| 27:13: the S2 PUMA goes transparent too late | ✅ |
| 28:08: the vacuuming hits the machine | ✅ 400 mm lance |
| How the depowdering box holds the plate | ✅ zero-point chuck and swing clamps (our design) |
| Tensile bars at several orientations, and a PR for it | 🟡 #328; chapter 5 animates two of three |
| 32:20: can't see the tensile test | ✅ cutaway |
| The polishing holder holds nothing; the pistons press | ✅ |

### Nov 6 06:40: the org README GIF

| Point | Status |
|---|---|
| A GIF to replace the org page's | ✅ #329 |

### Nov 7 03:36: round 10's list

| Point | Round 10 |
|---|---|
| How goes it; comb through everything | this ledger |
| A separate PR: contacts, specs, requests and answers to quote questions for every part, via the Pi | vendors PR |
| Maintenance over the long term, in the workflows | upkeep streams |
| The latest multi-doser with the scale; the cup raised on a platform closer to the nozzle, or a funnel | doser stream |

### Nov 8 06:44: bottlenecks

| Point | Status |
|---|---|
| A PR on the workflow's bottlenecks: from about one alloy a day to ten | ✅ #332 (`bottleneck.py`, `notes/bottleneck.md`), stacked on this branch |

### Nov 13 23:35: round 11's list

| Point | Round 11 |
|---|---|
| 2:14: cameras by the jars and a UPS at the back waste vertical space; do the jars need cameras at all? | ✅ no: trays J, N and O are passive (no UPS, dock plate, lines or cameras); slots 325, 225 and 150 mm (were 475, 475, 500); jar racks the full width, 753 jars (were 581); the bay camera and the wrist D405 inventory them at the opening |
| Can't see the overhead camera: change the angle, make things opaque again | ✅ the set-up's bay-camera step and the services clip's last shot, from an operator's eyes with the cladding solid |
| Why the OT-2 and not the CubXL for the corrosion work | 💬 digital-wetlab PR #83 gives the OT-2 the stock and the ICP-MS dilutions (P300, P20); the CubXL's pipette moves at most 20 µL. Left as is ("fine for now") |
| 32:57: the arm through a camera | ✅ camera F1 moved behind the quench tank; chapter 5 re-audited under the stricter rules (1 of 2089 frames: the tongs 3 mm into a bar) and re-rendered |
| Inserting and removing the tensile bars and halves collides; the gripper's clearance | ✅ specimen fingers for the 2F-85 from a stand on the MiR; the bars straight down into jawed grips; the halves out straight after a back-off |
| A cringy human | ✅ `people.py`: MakeHuman's CC0 base mesh, skinned in numpy, dressed; in the maintenance clip and the finale |
| The maintenance step collides; probably other collisions and interferences | ✅ the maintenance clip's person, table and tray checked and fixed (a removable service panel on the iMicro, camera E1 moved); the stricter audit (depth-limited allowances, a movers check of everything that moves) on every arm clip, chapters 1, 2, 3, 5 and 7 re-rendered; see `notes/arm_collisions.md` and `out/collisions/round11_summary.json` |

### Nov 18 21:22: real UPSs

| Point | Status |
|---|---|
| Identify real UPSs rather than a placeholder; several types, sized by each tray's needs | ✅ `ups.py`, [`ups.md`](ups.md): every powered tray split into a backed branch (through its UPS) and an unbacked one (straight from the dock), and given the smallest real unit that carries its backed branch at rating and runs 10 min at its typical draw. Three Vertiv Liebert lithium units: PSI5-800SRT2ULIN (B, C, F, G, H, I), GXT5LI-1500LVRT2UXLN (A, E, K, L, M), GXT5LI-3000LVRT2UXLN (D); each drawn from the maker's photos and size, in a bolted cradle. Not yet in the set-up movie or the chapters, which aren't re-rendered |

### Nov 18 21:20: the transfer modules

| Point | Status |
|---|---|
| "Something more real and high-fidelity for the liquid, gas, and power transfer modules (quick disconnect, etc.) for the VLM" | ✅ `coupling.py` ([`coupling.md`](coupling.md)): Stäubli CombiTac frames, electrical over fluid, align 4 pins and cones, SCT03 and LCT06 couplings that shut off on both sides, PE first and LMFB last, part by part from the catalogue; a floating dock on MGN12 guides with a self-locking slider-crank, an energy chain and a valve bank (ours); in every VLM dock (`services.py`), the lift check re-run; the close-up `vlm_coupling` |

### Nov 20 18:00: round 12's video, the charge chapter and the doser (run B)

| Point | Status |
|---|---|
| "The dose is still going from way too high up ... a custom breeze break that extends higher up ... reverse the orientation of the balance to free up space" (9:22-11:13, 11:45, 16:13) | ✅ `carousel.py` (`STATION = "r14"`), [`multidoser.md`](multidoser.md#round-14-a-dose-post-a-nest-that-holds-the-vessel-our-draft-shield-pr-318-2026-11-20), `doser_shield.py`: the limit is v5's electronics carriage, which parks over the stream's axis, not the balance. A carbon-fibre dose post on the pan with a nest; a vessel is on it only while a module is docked and tilted; a clear draft shield to 405 mm round it. Falls 153.4 → 45.4 mm (cup), 155.9 → 49.9 mm (vial); the turned-round balance hits v5's front hatch |
| "When it's actually on the pedestal, it still looks relatively unsecure" (9:54) | ✅ the nest's 4 mm ring holds the vessel's foot all round (0.25 mm a side, a lead-in), a nest for the cup and one for the vial; the fork's tines drop into its grooves |
| The die and punch need cleaning between presses; cross-contamination run to run | ✅ `alloy_press.Cleaner`, [`vacuum_press.md`](vacuum_press.md#round-14-cleaning-the-die-and-the-punch-between-presses-pr-318-2026-11-20): the punch through a brush cup, the bore by a vacuum wand, after every press; an IPA swab at a run change (not animated); target ≤ 10 ppm of the next charge (0.43 mg Al cup, 1.46 mg Cu cup), shown by validation swabs and ICP-MS |
| Weigh each cup again after the press fit | ✅ chapter 1: back to the HR-202i, read against its weight before pressing plus its plug (±1.0 mg), recorded in the clip's JSON |
| (follow-on) the maintenance clip's balance check on the same station | ✅ `upkeep_clip.py`: the check weight onto the vial's nest, the carriage docked, no module tilted |

### Nov 20 18:00: round 12's video, the narration, footage, cards, ICP-MS and the arm's name (run D)

| Point | Status |
|---|---|
| "Potentiostat is mispronounced in the narration. Look for other hiccups like that ... 'MiR' should be pronounced 'meer'" | ✅ `longform.SAY` / `IPA`: every line written as it reads and spoken from phonemes (potentiostat, MiR as "meer", doser, Vertiv); all 56 lines spoken and heard back by faster-whisper (`longform.py narration-check`, [`narration.md`](narration.md), `out/narration/check.json`, `lines.ogg`) |
| 11:43, "most by hand" is dissatisfying and misleading | ✅ the 17-step card redrawn per step: 15 automated and shown, 2 with no station, and what still takes a person ([`dal_workflow.md`](dal_workflow.md)); its line rewritten |
| 11:46, a simplified version of the tray setups? More trays? | 💬 yes: chapter 1 is still staged in round 2's one-Shuttle lab with trays A-C (`alloy_charge.py` builds `animate.Lab`), where chapters 2-7 use `setup_lab.build`'s two Shuttles and every tray. Run B's file; not changed here |
| 20:05, "that's not my video. That's from AMAZEMET" | ✅ the MS&T 2026 clip is out of chapter 2; the lab's own Oct 27 pour stays ([`footage.md`](footage.md)) |
| 20:26, "that's aluminum slag/scrap ... a better jar photo for the Al atomizer runs" | ✅ a jar of the lab's own atomized Al, lot 4yghtr, cropped from DAL #159 ([`footage.md`](footage.md)) |
| ICP-MS as a module; the OT-2 and acids; a standalone fume hood with a harsh-chemicals liquid handler (Hamilton?); a sleeve for the arms | ✅ `icpms.py`, [`icpms.md`](icpms.md): a polypropylene trace-metals hood with an acid-rated dilutor (Hamilton's own table rates its STAR head unsuitable for nitric acid) and a hot block; an Agilent 7850 + SPS 4 beside it; the arm in a PTFE-laminate cover; a clip; where it goes on the floor, for run A |
| UR10e replaced by the UR12e? Rename everywhere? | ✅ a pure rename (June 2025), mechanically unchanged ([`ur12e.md`](ur12e.md)): every frame drawn from now on says UR12e (`scene.ON_SCREEN`), the cards and description too; code, notes and old records keep UR10e |

### Nov 25 01:03: every prompt behind the visualizations, as a PDF (PR #385)

The request: [PR #318, 2026-11-25](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7149166326):
"open a new PR that makes a PDF with every single comment and prompt I've written in relation to the building up of
this visualization with links to the outputs, the original comments ... and links to related prompts and comments
from DAL".

| Point | Status |
|---|---|
| The PDF, each comment with its reply, run, videos and PRs | ✅ [PR #385](https://github.com/vertical-cloud-lab/byu-vcl/pull/385): [`vertical-lab-prompts.pdf`](https://github.com/vertical-cloud-lab/byu-vcl/blob/e45e7e6/docs/vertical-lab-prompts/vertical-lab-prompts.pdf), 130 pages, 12.6 MB. It is based on `main`, not on this branch, and is not merged |
| Links to DAL's related prompts and comments, with 5-7 word labels | ✅ 56 links in seven groups, at the end of the PDF |
| Kept current | 🟡 the first build stopped at 24 November (44 pages, 83 comments). PR #385's own run of 2026-12-05 brought it to 5 December: 206 comments and prompts in 55 threads. Each later round needs its `fetch.py` and `build.py` run again |

### Nov 25 – Dec 2: the highlights and the overviews (PR #390); superseded on Dec 6 (round 21, part 4, below)

The first request: [PR #318, 2026-11-25](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7175729752):
"Cut a 2 to 3 minute highlight of round 15's long-form: one shot from each chapter of the alloy route ..., then the
whole lab at speed, with short captions naming each instrument." The later editions were asked for on
[PR #390](https://github.com/vertical-cloud-lab/byu-vcl/pull/390), which was merged here in round 21. Details:
[`highlight.md`](highlight.md); every upload is in [`out/youtube.md`](../out/youtube.md).

| Point | Status |
|---|---|
| Nov 25: a 2 to 3 minute highlight of round 15's long-form, unlisted | ✅ [lnpVq8JvnJM](https://www.youtube.com/watch?v=lnpVq8JvnJM) (2:42, eight shots, the last the whole lab at speed), after a first upload, [Br2IlDjcysY](https://www.youtube.com/watch?v=Br2IlDjcysY); both unlisted |
| Nov 28: the alloy route, what's new and the digital twin | ✅ [b3kamYpyCpo](https://www.youtube.com/watch?v=b3kamYpyCpo) (3:38), cut from round 16's long-form. It is **public**; until Dec 6 it was the newest public highlight |
| Nov 30: an overview only, 60 to 90 seconds, no numbers | ✅ [Wv_pjhXhscs](https://www.youtube.com/watch?v=Wv_pjhXhscs) (1:14, ten shots), with the closing shot rendered again after a first upload, [-TYKu-9WcVo](https://www.youtube.com/watch?v=-TYKu-9WcVo); both unlisted |
| Dec 1: the highlight recut from round 18's long-form, with the safety batch | ✅ [q08kX-WFmWQ](https://www.youtube.com/watch?v=q08kX-WFmWQ) (3:46, 19 shots), unlisted. Every shot was checked frame against frame. It was the current highlight until Dec 6 (ka0Jadq1s9I) |
| Dec 2: the overview recut from round 19's long-form, with a safety shot | ✅ [RR4JHfYZnk0](https://www.youtube.com/watch?v=RR4JHfYZnk0) (1:21, eleven shots), unlisted. It was the current overview until Dec 6 (hhlSLno8VHI) |
| A highlight cut from round 19 | ❌ not asked for: "don't make a new highlight edition. Its round-18 cut stays unless a shot in it is wrong" |
| The superseded cuts taken down | ❌ November's highlight is still public and the earlier uploads are still unlisted. The upload token can't change a video's privacy: that takes `@claude-youtube` or YouTube Studio |
| The overview's closing shot with the safety batch's props | ❌ it is still the 30 November render, on round 16's scene ([`highlight.md`](highlight.md), "Not done") |

### Nov 26: "address [PR #371's check] in full and rerender and get on YouTube" (round 16)

The check: [#371, 2026-11-26](https://github.com/vertical-cloud-lab/byu-vcl/pull/371#issuecomment-7184403979). The video:
[YWbplBXPC84](https://www.youtube.com/watch?v=YWbplBXPC84), unlisted. Details: README's round-16 section.

| Point | Status |
|---|---|
| #371's waste station is in the lab but never on screen | ✅ `waste_clip.py` (the bottle trip to the intake tray, the cabinets see-through, the powder point, where waste waits); the set-up movie shows the hood from the aisle |
| Nothing about waste handling is animated: the bottle trip, the powder waste at the atomizer (pails, *Solid Material* bucket, sand cans), the vacuum liners | ✅ all in the waste clip, the liner change by a person; the powder point on the floor (`powder_point.py`) |
| Waste person-time not booked in `upkeep.TASKS` | ✅ `waste`, 1 h a week (31 → 32 h; the year's 309 alloys unchanged) |
| The kept clips (services, base cameras, safety, floor cleaning, scale-up, seven fabrication clips) predate the merges | ✅ all re-rendered on the current lab; the night pass re-run |
| `out/setup_lab.gif` is round 14's | ✅ remade from round 16's set-up render (`r16_gifs.py`) |
| The machining cell has no place on the floor | ✅ south of the south row, its own route ([`lab_r16.md`](lab_r16.md)); 🟡 the route isn't animated |
| #369's 118EXPs not on the floor | ✅ at the powder point |
| #372: the 9:22 clip's ten P20 transfers | ✅ one P300 transfer |
| #374, #379: their clips predate the merges; the control box through the Class D unit | ✅ re-rendered; the box goes on before the cabinet |
| #376 names, #377 colours need a decision | 🟡 #377's blue and orange (okayed 2026-11-22) at the powder point; the neutral for "ours" not done (needs ~40 min of video re-rendered); #376 waits for a decision |
| README overstates where the merged PRs appear | ✅ corrected |

### Dec 1: "round 19: finish the safety batch's last pieces" (round 19)

The request: [PR #318, 2026-12-01](https://github.com/vertical-cloud-lab/byu-vcl/pull/318), from round 18's summary, PR
#489's comment and PR #331's per-tray pass. Details: [`round19.md`](round19.md).

| Point | Status |
|---|---|
| `lab_props` in `atom_base.build`; the turnaround's eight clips drawn again, its MiR parks checked against the props | ✅ the props round the rePowder (the vacuum clip less the powder point, which its own station stands in for); all eight at 0 arm and 0 moving-part frames; the parks measured in plan (`atom_parks_check.py`): the crucible clips' MiR250 2 stood 10 mm from the rePowder's B570, moved 100 mm forward and both clips drawn again |
| The same for floor cleaning, ICP-MS, the machining cell and the scale-up, wherever the lab's floor is in frame | ✅ floor cleaning (the person's clip, and the night pass's floor model: 51 spots, 40 studs, 85 min), the machining cell (its AirGradient on the fence); 💬 ICP-MS and the scale-up stand on studio floors of their own, so no lab prop is in their frame |
| Chapter 5's GIF is still round 15's | ✅ from round 18's render, cut from its video |
| PR #489: the 3,000 ft² SDS station in the gas bank's run; exit W's leaf over the grade-level door; `visitors.tsv`'s gallery glass | ✅ all three, and a fourth the new check found (the gas bank's first cylinder in the door's opening); `safety/small_layout_check.py`; #318's own checks re-run unchanged |
| Hydrogen heads: one count per layout | ✅ 5 / 7 / 9, the glovebox's head firm; `safety/handoffs.md`'s round-19 block for #344, #489 and #331 |
| PR #331: the GXT5s' N bundles; Eaton's 9PX3000RTN-L against tray D; 28 cameras; Kardex question 7 and the 75 mm stroke | ✅ all four ([`procurement/infrastructure.md`](../procurement/infrastructure.md), sections 1, 7, 8 and 15, merged here in round 21) |
| The long-form rebuilt, unlisted, what it supersedes; #390's table | ✅ [IGm5YZ55c0I](https://www.youtube.com/watch?v=IGm5YZ55c0I) (1:32:55, 73 chapters), superseding round 18's ivSOQAFFWHM; `safety/handoffs.md`'s #390 section has every shot's time in it |

### Dec 2: "round 20: tidy-ups after round 19" (round 20)

The request: [PR #318, 2026-12-02](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7361400215),
four short fixes. Nothing was rendered. Details: the README's "Round 20" section.

| Point | Status |
|---|---|
| The prep shot's time in PR #390's recut | ✅ 4001.4-4013.6 s in round 18's video, 2.4 s later than the recipe had it; round 19's follows, 4002.04-4014.24 s ([`out/r18_highlight_map.json`](../out/r18_highlight_map.json), [`out/r19_highlight_map.json`](../out/r19_highlight_map.json)) |
| Chapters 3 and 5's audits, re-run with the bond plates read as floor | ✅ chapter 3: 0 of 3,410 frames (192 as rendered); chapter 5: 3 (35 as rendered). With the plates back on `sb_steel`, chapter 3 gave its 192 again frame for frame. 🟡 chapter 5's `sb_steel` check and its re-run MiR250 report were left for round 21 (below) |
| The gallery glazing's price | ✅ $5,125 ($3,690-6,560) for 61 ft² of glass and the 21 ft² staff door ([`safety/price_r20.py`](../safety/price_r20.py)). 💬 two questions are still unanswered: whether the staff door is priced at the glass rate, and whether $45-80/ft² is too high |
| The turnaround's `PARK['left']` | ✅ deleted from `atom_base.py` and `atom_ground.ATOMIZER_SPOTS`; [`atom_parks_check.py`](../atom_parks_check.py) re-run: 18 parks, the nearest 110 mm from a prop |

### Dec 5: "Round 21, part 1: documents and merges only" (round 21, part 1)

The request: [PR #318, 2026-12-05](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7442367060),
eleven points from [`integration-plan-2026-12-05.md`](integration-plan-2026-12-05.md), section 4. Nothing was rendered
or uploaded. Details: the README's "Round 21, part 1" section.

| Point | Status |
|---|---|
| 1. Merge PRs #328, #331 and #390; merge #332 with its counting bug fixed and its figures re-made | ✅ all four. R11 is 40 pieces of equipment. 🟡 the hours quoted, 207.7 a week, are what the fix gives on #332's own inputs; on this branch's upkeep model the re-made figures say 220.6 (5.5 FTE). Both are in [`bottleneck.md`](bottleneck.md) |
| 2. From #321: `audit_mir.py`, `audit_baycam.py`, the scannable QR; run the two audits; comment on #320 and #321 | ✅ ported and run on chapters 1 to 7 and the 9:22 clip. No MiR250 body goes into anything (chapter 6: a touch at zero depth on a dock target's foot plate, 833 frames; stopping 20 mm further east clears it, tested without rendering and not applied); nothing touches a bay camera, the arm's nearest approach 22.9 mm (chapter 4). Both comments posted; neither PR closed |
| 3. #331's UPS prices into `ups.md` and `ups.py`; its links re-pointed | ✅ the GXT5LI-3000 and the PSI5-800; 🟡 the GXT5LI-1500 is still an estimate |
| 4. `safety/handoffs.md`: PR #489 is a PR | ✅ four places, not two |
| 5. README: "What the side studies found" | ✅ six paragraphs, each read from its branch that day; four of the six had runs in progress |
| 6. `out/youtube.json`: `superseded_by`, the highlights and overviews; the newest public long-form is round 15's | ✅ and 13 videos that no file on this branch stands behind, ten of them #320's uploads of 4 November |
| 7. The ledger: round 20, #385, the highlights | ✅ above |
| 8. Chapter 5's `sb_steel` check; the re-run `alloy_workflow_mir.json` | ✅ 35 frames, round 18's as rendered, frame for frame; 0 of 5,249. It also found a cache that kept the old plates for later runs, fixed in `point_of_use.py` |
| 9. This PR's "Open" list rewritten; #385's prompt log linked | ✅ |
| 10. Issues #363 to #368: one line each naming the PR | ✅ all six pairs checked by the PR's branch name; none closed |
| 11. The clips not on today's scene, with commands and times, in three groups | ✅ [`render_r21.py`](../render_r21.py) (`python3 render_r21.py list`): 45 jobs on frames older than round 19's, in three groups of 186, 190 and 183 minutes of one slot (about 1.5 h each at two at a time), from sampled timing runs of every job; round 19's own eleven listed apart. 🟡 only three things would look different on today's code (the label's QR, the Aconity's gas panel, the machining cell's AirGradient); the rest are old files. Part 2's own scene changes touch every whole-lab clip, so those are best drawn after the changes are merged: the README's "The render list for part 2", and the plan's section 4.4, which has the groups against its three runs |
| Left from the two PRs | ❌ #320's H2D and A1 mini cutaways (for Sterling: still wanted?); #321's 3 × 1 mm bar for the 68SC-2 and its two rows of the cabling clip's table; the VHX-S750E's refit to Keyence's outline |

### Dec 5: "Vertical lab, round 21 renders, group C: new animation" (round 21, V4)

The request: [#518](https://github.com/vertical-cloud-lab/byu-vcl/issues/518), V4 of
[`integration-plan-2026-12-05.md`](integration-plan-2026-12-05.md), way 1: the changes checked by their audits and
short renders, the clips left to the render after the merge. Pull request
[#526](https://github.com/vertical-cloud-lab/byu-vcl/pull/526). Details: the README's "Round 21, part 2, V4" section.

| Point | Status |
|---|---|
| 1. PR 328's 45° bars through the wire EDM, in chapter 5 | ✅ a second plate of four, one pass of the wire, each bar lifted along its own axis onto a stand: 504 frames in section 5 (`CH5_45=0` leaves them out). Audits: the same 2 arm and 1 moving-part frames as before, MiR250 0, bay cameras 0. 🟡 sections 6 and 7 come out 52 frames shorter (their joint moves planned again; traced in `alloy_workflow.md`); taking off the supports and testing the 45° bars are not drawn |
| 2. The machining cell's route driven by the MiR | ✅ a new 64 s clip on the lab's floor, `mcell_route.py`: in along the aisle, the lane and the corridor, backed onto the dock, the cassette through the window, out towards tray J. 0 of 911 frames in every audit; unlisted [VskChD1ObQU](https://www.youtube.com/watch?v=VskChD1ObQU). 🟡 the cassette tilts up to 11° (the lid assumed to latch); the arm drives with its base turned 25° to clear the cell's AirGradient |
| 3. The cups' funnel in the charge clip | ✅ one funnel per powder (Si, AlSi10Mg, Ni, Cu), white with a band in its alloy family's colour, standing in a stand of ours on tray B; it rides on the shuttle's upper tine, its tip 4 mm over the cup while the cup is dosed, and the shuttle backs out with it before the balance reads. The arm swaps it by its band before the first cup of each powder (three swaps); chapter 1 is 137 frames longer (3,572 audited). Check render: the cup in under its funnel, the dose, the first swap. ✅ its one new arm frame (3820: the right fingertip, on the punch's flange, 3 mm into the bore wand's handle as the punch leaves its rest for the die) fixed: the punch is lifted 80 mm off its rest first, not 20; 4 arm frames left, part 1's |
| 4. The multi-doser on powder-doser's current version instead of v5; say which commit | ✅ v12 at powder-doser `831f0cb`, the head of powder-doser PR #185 and its newest version (v7 carried on), its 13 files copied byte for byte into `multidoser/chain-carousel-v12/` with their SHA-256s; `carousel_v5.py` keeps v5 for the scripts that measure it. Ours round it in the neutral (the dose post, a shuttle through the -y panel, a shutter on the balance's door). The clips that hand over at the shuttle re-staged and audited clean: the 9:22 clip (0 arm frames), upkeep's weight check (0, was 109 on v12 before the gripper was tilted), the bay-camera clip and the VLM base cameras (0). upkeep's captions re-worded for v12 and its weight check rendered short (the arm at the shuttle, the weight into the balance) |
| 5. PR 377's neutral for "ours" everywhere it's still blue or teal | ✅ `colour_coding.OURS_RGB` and `OURS_DK_RGB` in `atom_brush`, `atom_ground`, `atom_nilfisk`, chapter 2's landing stage, `charge.PRINT` and `carousel.py`. 🟡 `lab_models`' `petg_teal` left, since the other two render runs were drawing it that day: one line after the merge |
| 6. Part 1's findings: chapter 6's MiR250 20 mm further east; chapter 4's arm more than 23 mm from the bay camera | ✅ `X_PRESS = -780`: MiR250 bodies 0 of 3,564 frames (was 833). ✅ the park after the XRF retraces its approach: the nearest approach in the chapter is 63.8 mm (was 22.9) |
| 7. Check each with the audits and short renders; leave the full renders of chapters 1, 2 and 5, the 9:22 clip and the waste clip | ✅ `scene.py`'s `VIZ3D_ONLY`; 7 short renders and the audits of 11 clips; no chapter drawn whole |
| 8. Own branch from PR 318's branch; a PR with that base; never push to PR 318's branch | ✅ `claude/issue-518-20261205-2200` from `b9d49e4`; [#526](https://github.com/vertical-cloud-lab/byu-vcl/pull/526) |
| 9. The collision and prop audits for every clip rendered, with counts | ✅ the README's table: arm, moving parts, MiR250 bodies, bay cameras (and the waste clip's person) |
| 10. Each finished clip unlisted, and its file kept where the long-form build can fetch it; path and sha256 in its JSON | ✅ the private dataset `byu-vcl/vertical-lab-renders`, `r21/v4/` (`keep_r21.py`); the route clip and the joined checks unlisted |
| 11. The README's render table and `out/youtube.json` | ✅ and `out/youtube.md` (a section for round 21's render runs) |
| 12. Every whole-lab job whose picture changes | ✅ all eleven and the finale, and every one of round 19's eleven; `render_r21.py list` says what for each |

### Dec 6: "Round 21: merge the three render pull requests into this branch" (round 21's merge)

The request: [PR #318, 2026-12-06](https://github.com/vertical-cloud-lab/byu-vcl/pull/318), four points. No clip was
rendered in full. Details: the README's "Round 21's merge" section.

| Point | Status |
|---|---|
| 1. Merge PRs 520, 521 and 526, in that order; keep both changes where two change the same file; re-run each PR's check on the merged result | ✅ `d9fd5ee`, `6f67d15`, `e265c4d`; every conflict kept both sides. The batch, place, fit, route and parks checks re-run on the merged floor. None of the three PRs is closed |
| 2. Check the merged scene: `setup_lab.py fit`, `safety_other.py`, `point_of_use.py`, `point_of_use_batch.py`, the collision and prop audits on every whole-lab clip with each PR's own counts beside them, a short check render where two runs' changes meet; fix what turns up | ✅ 20 clips audited (`*_r21m*.json`): every count is the run's own, once eight clashes between the runs were fixed. Two of them were found by the check renders: chapter 5's drive camera, and the scale-up's EOS camera behind V3's scissor lift. The others were V3's DustTrak in V2's ICP-MS lane, V4's doser in tray B's lip, V3's lift bay and cabinet in V4's MiR turn, V3's cabinet in V2's plate-cart run, V2's cart starting inside V3's bay, and V4's MiR over V3's bay tape. 🟡 the finale can't be audited (no steps) |
| 3. Two balanced render queues: the 21 jobs of A, B and C not drawn on the merged scene and round 19's eleven; both commands in the plan and the README; what each job supersedes | ✅ `Q1` (11 jobs, 306 min) and `Q2` (21 jobs, 304 min) in [`render_r21.py`](../render_r21.py), with `python3 render_r21.py supersedes`. 🟡 `safety` (drawn by V3) is swapped for V4's `machining_route` |
| 4. The README, this ledger, the PR body; `out/youtube.json` with V2 to V4's uploads once each | ✅ the README section, the plan's addition, this entry and the PR body; `out/youtube.json` was done in the V4 merge (`e265c4d`): 40 uploads, each listed once with what it supersedes |

### Dec 6: "Vertical lab, round 21: render queue Q1 on the merged scene" (round 21, Q1)

The request: [#537](https://github.com/vertical-cloud-lab/byu-vcl/issues/537), four points. This is the first of the
two render runs the merge set up; queue Q2 is [#538](https://github.com/vertical-cloud-lab/byu-vcl/issues/538). Pull
request [#539](https://github.com/vertical-cloud-lab/byu-vcl/pull/539), into PR 318's branch at `a4b8534`. No scene,
floor or prop file changed. Details: the README's "Round 21's merged-scene renders, queue Q1" section.

| Point | Status |
|---|---|
| 1. Render Q1 with the merge run's command, `gifsicle` installed first | ✅ all 11 jobs, 08:27 to 10:44 UTC, two at a time: 266 min of one slot against `render_r21.py`'s 306. 🟡 the command was run a step at a time. `queue` returns at once, so the `collect`, `hf Q1` and `youtube Q1` after it would have kept and uploaded the committed chapter 2 instead of this run's. Chapter 1's first start died on the runner's empty mesh cache (two renders writing the same `.part` file in `ur_arm._fetch`) and was started again |
| 2. The collision and prop audits on every clip rendered, beside the merge run's counts | ✅ all 11, each the merge run's `r21m` count frame for frame, except chapter 2's 76 arm frames in its render. Those are the checker artifact of rounds 15 to 18 (the held cup against its render-only cutaway copy), which round 18's render has too. The prop audits (MiR250 bodies, bay cameras) were run again without rendering, as `r21m1`: 0 frames everywhere, and the nearest approaches are the merge run's to the 0.1 mm |
| 3. Keep every file: unlisted on YouTube, the encoded file in the HF dataset, its path and sha256 in the clip's JSON; no earlier upload's privacy changed | ✅ 11 files in `byu-vcl/vertical-lab-renders` under `r21/m1/`, each recorded in its `out/clean/<clip>.json` (`kept`), in `out/r21m1.json` and in `out/youtube.json`. 11 uploads, unlisted, with subscribers not notified. No earlier upload was touched (the upload token can't) |
| 4. The README's render table and `out/youtube.json`, with what each upload supersedes | ✅ the README section's render, supersedes and audit tables. `superseded_by` is set on the six uploads replaced (chapters 1, 2, 3, 5 and 7, and V4's route), and the README's table names V4's `r21/v4/machining_route.mp4` as the dataset file the route supersedes (its upload's record, which carries that `hf` path, is the one marked). `out/youtube.md` was written again from the record |
| Seen in the renders | 🟡 left to the long-form run, as asked. The safety walk's move from the DustTrak to the fume hood (frames about 1,165 to 1,210) flies at bench height past the black cabinets. The route's dock camera shows the cable tray (frames about 470 to 520 and 740 to 790) |
| The GIFs and stills (not asked, but V3 left chapter 5's for "the merged render") | ✅ the 10 clips that have them, from these renders (`GIFS_DIR=r21 python3 r16_gifs.py`, as rounds 16 to 19 did). Chapter 2's still is the committed one's moment (frame 3,517), since 85 % of the way through its collected clip is a real photo. 🟡 chapter 5's GIF is 9.7 MB and chapter 2's 8.0 MB at the script's smallest step |
| Left | ❌ the superseded uploads are still up (the upload-only token can't remove them) |

### Dec 6: "Vertical lab, round 21: render queue Q2 on the merged scene" (round 21, Q2)

The request: [#538, 2026-12-06](https://github.com/vertical-cloud-lab/byu-vcl/issues/538), four points, in one of two
runs side by side (the other draws Q1). Details: the README's "Round 21's merged scene, queue Q2" section. No scene,
floor or prop file changed.

| Point | Status |
|---|---|
| 1. Render Q2 with the merge run's command, `gifsicle` installed first, two heavy renders at most | ✅ All 21 jobs and the base cameras' join, 08:28-10:51 UTC on `a4b8534`, two at a time: 277 min of one slot (`est()`: 304). The set-up's first try lacked `manifold3d` and was drawn again whole |
| 2. Audit every clip rendered (collision and prop audits), the counts beside the merge run's | ✅ Every inline audit gives the merge run's `r21m` count, or the committed one for the eleven it didn't audit. The MiR250 and bay-camera audits (`r21m2`) on all 20 clips that step give the merge run's counts for its nine, and nothing for the other eleven but `atom_container`'s 23 MiR250 frames: its designed head strip (frames 419-446), noted for the long-form run. 🟡 the finale has no steps to audit |
| 3. Keep every file: unlisted upload, the encoded file in the HF dataset, path and sha256 in the clip's JSON; no earlier upload's privacy changed | ✅ 22 files in `byu-vcl/vertical-lab-renders` under `r21/m2/` (all matching their sha256 at 10:55), 22 unlisted uploads, `out/r21m2.json`; no privacy changed. 🟡 eleven titles are the file's name (the upload-only token can't rename them) |
| 4. The README's render table and `out/youtube.json`, with what each upload supersedes | ✅ the README section's three tables; `superseded_by` on the 7 uploads replaced (`t7svXAHr5Lo`, `nn0HSinPe3E`, `255o9IVEOEs`, `_wtloR5FxIo`, `QOtSLMDGElA`, `60EEvdaVir4`, `HE3rKBqXDlU`) |

### Dec 6: "Round 21, part 3: the long-form" (round 21, V5)

The request: [PR 318, 2026-12-06](https://github.com/vertical-cloud-lab/byu-vcl/pull/318), five points, after queues
Q1 ([#539](https://github.com/vertical-cloud-lab/byu-vcl/pull/539)) and Q2
([#540](https://github.com/vertical-cloud-lab/byu-vcl/pull/540)). Details: the README's "Round 21, part 3: the
long-form" section.

| Point | Status |
|---|---|
| 1. Merge PRs 539 and 540, in that order, keeping both sides; every round 21 upload in `out/youtube.json` once, with its `hf` key and what it supersedes | ✅ `17f419c` (539) and `23df22d` (540). `out/youtube.json` merged record by record: 73 round 21 records (V2 6, V3 32, V4 2, Q1 11, Q2 22), each once, each with `hf` and `replaces` where it replaced one |
| 2a. The safety walk's move from the DustTrak to the fume hood: a higher via point, `safety_batch` re-rendered and audited | ✅ `139c9e2`: the move bends through a via point 7.5 m up, aimed at the hood (a quadratic Bézier on the eye and the target), the stop 1 s longer. Re-rendered (1,691 frames), inline audit 0 of 962 moving frames, MiR250 bodies 0, bay cameras 0. Kept as `r21/v5/safety_batch.mp4`, uploaded unlisted as K8-an125CDk, superseding Q1's UQpwsU-9_V8 |
| 2b. `atom_container`'s 23 MiR250 frames: a narrow, named allowance if they are the designed strip | ✅ `bd3ecfc`: they are the designed strip (the used brush head stripped into MiR250 1's waste can by the bar across its mouth, once the arm has let go of it). `audit_mir.py`'s allowance "atom_container's stripper" covers that clip, that step, that unit and those two pairs only, and only while the head is free and the contact is 1.5 mm deep or less. Re-run: 0 of 722 frames, 23 allowed (the bar 1.5 mm at most, the can 0.3 mm) |
| 2c. `ur_arm._fetch`'s temporary file, per process | ✅ `46128ca`: `<name>.<pid>.part`, renamed into place and removed on a failure; the same in `people.py` and `carousel.py`. No frame changes, so nothing was re-rendered |
| 3. Build the long-form from this round's kept files, fetched from the dataset, never cut from a YouTube copy; say part by part which round and which file each part's frames come from | ✅ 54 of the 58 video parts (84.9 of 89.0 min) are round 21 files fetched from `byu-vcl/vertical-lab-renders`, their sha256 checked. The other four have no round 21 version: PR #406's cut, round 19's night pass, the real VLM footage and powder-doser's render. No part is cut from a YouTube copy. Part by part: `out/longform_provenance.md` and the README's table (`longform.py provenance`) |
| 3. A floor-space chapter from PR 406's current cut, and a card with PR 410's verdict | ✅ chapter 22. It is PR #406's text-free cut, the file behind q-FbOyCOH5g, which PR #406 lists as current; it was read from PR #406's head `6246a38` and its sha256 checked. Its own ten narration lines come from its committed FLACs. PR #410's verdict card follows (`f930ec5`), with three lines |
| 3. Every safety topic of the batch named in a caption | ✅ 18 of 18 (`out/longform_safety_topics.json`). #471 and #473 were named nowhere; now the top view names #471 and the walk's door stop names #473 |
| 4. Audits on the assembled cut, and its contact sheet | ✅ The clips' audits (`round21_table.png`): 46 of 47 clips audited this round; 82 arm frames in three clips, as in Q1; MiR250 bodies 0, with 23 allowed. The cut's own audit (`longform_cut_audit.py`): all 58 video parts match their kept source; no black; holds only where the source file holds too; -16.4 LUFS and -1.3 dBTP; 97 subtitles. The sheet has a frame from each of the 23 chapters |
| 4. Upload public, subscribers not notified, with chapters; keep the file in the dataset; it supersedes IGm5YZ55c0I and every earlier long-form; change no earlier upload's privacy | ✅ [x6InOLb7cOE](https://www.youtube.com/watch?v=x6InOLb7cOE): `videos().insert(..., notifySubscribers=False)`, 75 chapters in its description. Kept as `r21/v5/vertical_lab_longform.mp4` @ `44ca6a2`, the dataset's sha256 the file's. `replaces` lists all 15 earlier long-forms. No privacy changed: 211 videos read back at 14:21, each as recorded |
| 5. The README, `out/youtube.json`, this ledger, the PR body; one table of every upload this round superseded, with its current privacy, and the Q2 uploads titled with only the file's name, each with a proposed title | ✅ The README's "Round 21, part 3" section. Its table has 47 uploads: 15 long-forms, Q1's 6, Q2's 7, V2's 3, V3's 15 and V5's 1; 2 are public, 45 unlisted. V4's one upload is among Q1's six. There are 16 proposed titles: Q2 said eleven, but there are sixteen |
| (not asked) The changed narration lines, heard back | ✅ 15 lines, with faster-whisper base.en and small.en: homophones only, except PR #406's own "Two Kardex Shuttles", heard as "cardiac" when the line is heard alone (PR #406's check of its whole cut heard it right). It ran after the upload, because faster-whisper had to be installed first |
| Left | ❌ The superseded uploads are still up, two of them public, and the sixteen titles are still the file's name. Both need a `@claude-youtube` run, because the upload token can't change privacy or titles. The machining route's cable tray (Q1's note) wasn't one of the three fixes |

### Dec 6: "Round 21, part 4: the highlight and the overview" (round 21, V8)

The request: [PR 318, 2026-12-06](https://github.com/vertical-cloud-lab/byu-vcl/pull/318), three points. Details: the
README's "Round 21, part 4" section.

| Point | Status |
|---|---|
| 1. Cut both from the kept files, never from a YouTube copy, preferring each shot's own round 21 clip file over the joined long-form; use `safety/handoffs.md`'s shot map, check every time against the new long-form and `out/longform_provenance.md`, and say per shot which file and frames | ✅ Every moving shot but three comes from the round 21 clip file x6InOLb7cOE plays: 15 of the highlight's, 10 of the overview's, from `r21/m1/`, `r21/m2/`, `r21/v3/` and `r21/v5/`. Each was fetched with its sha256 checked and cut by frame number. The three exceptions are PR #406's cut (from git at `6246a38`), the real-lab footage and the overview's committed closing render. The parts are lossless and there is one final encode. Per shot (file, frames, time in x6InOLb7cOE): the README's tables and `safety/handoffs.md` § PR #390. Every time was checked against the long-form: all 25 shots within two frames, 44.9 dB or better (`out/r21_highlight_check.json`) |
| 2. Check both cuts: every part matches its source, no black stretches, about -16 LUFS, captions not overlapping; hear back every changed narration line with faster-whisper; a contact sheet of each | ✅ 20 of 20 and 12 of 12 parts match their sources (36.4 dB at the lowest). There is no black. Every hold is in its source too. Both are -16.1 LUFS and -1.4 dBTP, with 19 and 8 subtitles and no overlaps. All 27 lines are new, and all were heard back by base.en and small.en from their WAVs, and by small.en from the MP4: homophones and spelling only, plus small.en's "class de-extinguisher" for "Class D" (base.en hears it right). The contact sheets are `check/contact_sheet.png` |
| 3. Upload both public without notifying subscribers; keep both under `r21/v8/`; both IDs in the README and `out/youtube.json`; they supersede seven uploads; change no earlier upload's privacy; add these to the README's YouTube-admin table with their current privacy | ✅ [ka0Jadq1s9I](https://www.youtube.com/watch?v=ka0Jadq1s9I) and [hhlSLno8VHI](https://www.youtube.com/watch?v=hhlSLno8VHI), both uploaded with `notifySubscribers=False` and read back as public. Kept as `r21/v8/` @ `9e2f742` and `4016720`, each read back with its sha256 (`out/r21v8.json`). `out/youtube.json` has both, with `superseded_by` on all seven. No privacy changed: 213 videos read back at 15:22. The YouTube-admin table has seven new rows: b3kamYpyCpo public, six unlisted |
| Left | ❌ The seven are still up, b3kamYpyCpo public (a `@claude-youtube` run). The overview's closing shot is still round 16's scene (`speed_render.mp4`, not redrawn). The SRT files aren't on YouTube as captions (the upload token can't add them) |

### Dec 7-8: "Vertical lab: recycling across the whole alloy workflow" (issue 542)

The request: [#542, 2026-12-07](https://github.com/vertical-cloud-lab/byu-vcl/issues/542), six items, restarted from
its updated body (item 5 new). Pull request [#544](https://github.com/vertical-cloud-lab/byu-vcl/pull/544), into PR
318's branch. No scene, floor or prop file changed, and no clip was rendered. Details: [`recycling.md`](recycling.md)
and the README's "Recycling across the whole alloy workflow" section.

| Point | Status |
|---|---|
| 1. Map every material stream from charge to tested part, with masses per campaign from the twin and `waste.py`'s rates | ✅ Section 1's table: 21 streams (the atomizer's split, LPBF, post-processing, consumables), each a run, a two-year twin campaign (round 6's 192 event logs) and a year at one and ten a day. The largest was never booked: the machining chips, 229 kg a year at one a day and 2.8 t at ten. 🟡 The cut shares use an assumed size distribution, and the printer's sieve oversize, condensate and supports are our figures |
| 2. Each stream's route and what it needs: chemistry check and limits with sources, reuse cycles and blends, cleaning and safety, cross-alloy contamination, traceability as small MongoDB records | ✅ Section 2's table and 2.1-2.5. Reused metal is checked against its own virgin lot (ICP-MS in house; O, N and H outside, priced). Reuse cycles come from Al, 316L and Cu studies and from MSFC-SPEC-3717 and NASA-STD-6030 and 6033, read from their PDFs. Each composition gets its own revert jar, and each container one small record pointing to files. 🟡 There is no reuse study for the lab's Cu alloys, and the oxygen margins are ours |
| 3. Feed bought per composition, cost and time; how much less in-loop reuse helps a composition search; a twin parameter with a small sensitivity on the main grid's settings, defaults unchanged, as a proposal for PR #427 | ✅ Section 3. In-loop reuse gets 61-86 % of production's saving, because metal goes back only into the same composition: solid revert replaces 8-10 % of an Al composition's metal against 13.5 % in production, and 10-11 % of a Cu composition's against 12.9 %. Feed, money and time are in section 3.3. The twin's parameter is a revert switch (`opts['revert']`: off, solid, coarse, or a dict), off by default, in a patch for PR #427 that applies to `8abda27`; with the switch off it gives #427's event log. 24 two-year runs on round 6c's grid settings, both labs, seeds 0 and 1: the first grid and the final patch's, 12 each. Revert is 7-11 % of the charges solid and 11-30 % with the coarse cut, and about half of it is never used. A person cleaning between a lot's runs costs the vertical lab's Cu campaign 25-32 % of its runs; with no person between runs the gaps close. The patch's own tests and the twin's suite pass on the final patch (85 tests in six files). 🟡 One run per cell, so outcome differences are within noise until PR #427's grid runs the switch with more seeds. The conventional lab's solid revert ran on the first patch only |
| 4. The floor: stations, where, cost; `waste.py` split into in-loop reuse and outside recycling; the checks if anything is placed; a material-flow diagram | ✅ Section 4. No new station: revert goes in a jar per composition in the jar store, powder back through the sieve cell, and chips in the machining cell's two bins back to the supplier. A briquetter isn't worth it, and a press pilot is optional and not placed. `waste.py` now has "reused in the loop" and "sent out", and the flow diagram has masses on its arrows. 🟡 Nothing was placed, so there was no check render and `safety_other.py` and `point_of_use.py` weren't run. `setup_lab.py fit` was run anyway and matches |
| 5. A sustainability measure, kept small: one or two numbers a campaign, measured from existing records, against published figures; a few lines in the twin's report | ✅ Section 6: **A**, new metal per composition tested, and **B**, the share of it in tested parts (its inverse is a buy-to-test ratio). Each is measured from the bar heats, charge, test and build records. Against published figures: one charge of Ames Lab's smallest gas atomizer is 2-2.5 kg of Al, against about 0.6 kg a composition here; conventionally made aircraft parts run 12:1-25:1 buy-to-fly, against 31-34:1 here. The twin reports both in every run's row (`revert.metal_report`) and per arm on its round 6 page (`tables6.md`, unchanged for older rows). No LCA. 🟡 What counts as metal in a tested part is assumed: the twin's 12 g a screening build against `waste.py`'s 4 g, and B halves on the latter. No published metal-per-composition figure for conventional alloy development was found. In the twin, A moves more with a campaign's failures and funnel than with its recycling |
| 6. Write it up with sources, link it from the README, this entry; say where the literature is thin or a number is ours | ✅ `notes/recycling.md` (65 sources, each marked by kind: peer-reviewed, abstract only, conference, standard, government, vendor or trade, or one of the lab's own models) and its README section. "Where the literature is thin" covers what was never studied (ultrasonic atomization of Al scrap, revert limits for Cu or a 150 g melt, reuse of the lab's Cu alloys, a published metal-per-composition figure) and lists which numbers are ours |
| Process: own branch from the base, a PR against it, never PR 318's branch; the plan in the tracking comment; tokens re-minted; US spelling | ✅ PR #544 into `claude/issue-303-20261103-1736`; nothing pushed to #318's or #543's branch; the plan kept current in the tracking comment; the token re-minted before minute 55. 🟡 The restart's premise was wrong: the first run went 2 h 12 min and left six commits (PR #543). They were carried over by fast-forward after the reset, with the same hashes, rather than thrown away. #543 can be closed |
| Left | ❌ The switch isn't on PR #427 (it is a proposal) and hasn't run on PR #427's grid with more seeds, which the outcome effects and the too-cold-melt detour (4 of 10 revert-on runs) need. ❌ No mass in the note is measured; weighing a run's skull, splats and specimens would replace the largest assumptions. ❌ The chip-puck pilot isn't done, and the chips' take-back is part of the bar quote still open in `machining.md` (item 5). ❌ The Cu charge is rod in the twin and cups in `machining.py`; PR #427 or the machining cell should decide. ❌ #543 is still open |
