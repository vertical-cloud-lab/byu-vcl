# Ju Li's metal-matrix composite work, and where VCL fits

Background for students answering Ju Li's call for visiting students (Dec 14, 2026; quoted in the
[README](README.md#the-visiting-student-position-dec-14-2026)). Section 1 is what the group's videos show,
section 2 what it has published, section 3 our sketch of an autonomous make-and-test loop for these
materials, section 4 what the Vertical Cloud Lab (VCL) already has for that loop, and section 5 pitches a
student can make. Searched Dec 14, 2026.

## 1. What the group shows at li.mit.edu/video

<http://li.mit.edu/video> redirects to the group's YouTube channel,
[LiGroupMIT](https://www.youtube.com/user/LiGroupMIT/videos) (per a
[May 2026 archive copy](https://web.archive.org/web/20260516144709/http://li.mit.edu/video/); the live site
timed out on Dec 14). We read the titles and descriptions of the channel's 15 newest uploads
([feed](https://www.youtube.com/feeds/videos.xml?user=LiGroupMIT)) but didn't watch the videos. The newest
is from July 2024. They show the group's electrochemistry self-driving lab, not metallurgy hardware:

| Uploaded | Video | What it shows (quotes are from the descriptions) |
|---|---|---|
| Jul 2023 | "CRESt - Copilot for Real-world Experimental Scientists", and "CRESt part II" | "robots: Opentrons OT-2, uFactory xArm 6"; "active learning: Ax platform"; "lots of 3d printing designed with Fusion 360". The demo's test results are labeled synthetic, and "a safe-word is necessary to start the instruments that have real-world impact" |
| Nov 2023 | "AI's First Adventure into the Microscopic World - CRESt Autonomous SEM" | GPT-4V driving a Phenom Pharos desktop SEM with EDX mapping |
| Oct 2023 | "high-throughput battery electrolyte search" | An "autonomous battery electrolyte search" |
| Oct 2023 | "ChatGPT-4v + Meta smart glasses…" | Smart glasses and an xTool M1 laser cutter |
| Apr 2023 | Five short clips: "non uniformity in wetting", "consistent dropcasting", "carbon strip curvature problem", "tip too high", "tip too low" | No descriptions. These read as the failure modes of a robotic drop-casting step, which are mechanical problems |
| Apr 2022 | "Robotic synthesis and testing of nanocatalysts" | No description |

None of the descriptions mention an arc melter, furnace, metal printer or mechanical tester. So the
metallurgy self-driving lab in Ju's call looks newer than anything on the channel, and the Dropbox folder
that came with his call is the better guide to it. Two things carry over directly: CRESt is built from an
OT-2, a small arm, printed fixtures and cameras, which is the same kind of kit VCL runs; and the failure
clips are the sort of problem a mechanical engineer is there to fix.

## 2. What the group has published on particle-strengthened metals

From the group's own paper lists for 2022–2026 (archived copies of [2023](https://web.archive.org/web/20260516145854/http://li.mit.edu/Archive/Papers/23/),
[2024](https://web.archive.org/web/20260516135747/http://li.mit.edu/Archive/Papers/24/),
[2025](https://web.archive.org/web/20260516144414/http://li.mit.edu/Archive/Papers/25/) and
[2026](https://web.archive.org/web/20260809141844/http://li.mit.edu/Archive/Papers/26/)). Every paper in
the table was checked in Crossref, and Ju Li is on each author list. The
"finding" column is from the titles and short descriptions, not a full reading.

| Paper | Particles in which metal | How they got in | What it shows |
|---|---|---|---|
| Tekoğlu et al., "Metal matrix composite with superior ductility at 800 °C: 3D printed In718+ZrB2 by laser powder bed fusion," *Composites Part B* 268, 111052 (2024), [doi](https://doi.org/10.1016/j.compositesb.2023.111052) | ZrB2 (a boride) in Inconel 718 | Mixed into the powder, printed by LPBF | A printed composite that stays ductile at 800 °C |
| Tekoğlu et al., "Strengthening additively manufactured Inconel 718 through in-situ formation of nanocarbides and silicides," *Additive Manufacturing* 67, 103478 (2023), [doi](https://doi.org/10.1016/j.addma.2023.103478) | Carbides and silicides in Inconel 718 | Formed in situ during LPBF | Particles made by reaction during printing strengthen the alloy |
| Bae et al., "Additive manufacturing of strong and ductile In939+TiB2 by laser powder bed fusion," *Materials Science and Engineering A* 939, 148446 (2025), [doi](https://doi.org/10.1016/j.msea.2025.148446) | TiB2 (a boride) in Inconel 939 | LPBF | Strong and ductile; the preprint's title adds "crack-free", for an alloy that usually cracks when printed |
| Tekoğlu et al., "Rapid exploration of nanoparticle-modified alloys in metal additive manufacturing by combining inkjet printing and laser powder bed fusion," *Additive Manufacturing Letters* 14, 100315 (2025), [doi](https://doi.org/10.1016/j.addlet.2025.100315) | Nanoparticles in several alloys | Inkjet-printed onto the powder bed, then LPBF | A high-throughput way to screen particle additions, and the closest thing to an automated composite workflow |
| Alipour et al., "Strong and ductile additively manufactured Ti-6Al-4V through yttrium inoculation," *Materials Science and Engineering A* 960, 150075 (2026), [doi](https://doi.org/10.1016/j.msea.2026.150075) | Yttrium added to Ti-6Al-4V | Additive manufacturing | A small addition that makes a printed titanium alloy strong and ductile |
| Kim et al., "Machine learning of metal-ceramic wettability," *Journal of Materiomics* 8, 195 (2022), [doi](https://doi.org/10.1016/j.jmat.2021.03.014) | Metal–ceramic pairs | Machine learning | Predicts whether a melt wets a ceramic, which decides whether particles mix in or clump |
| Boztemur et al., "Mechanochemical synthesis and characterization of nanostructured ErB4 and NdB4 rare-earth tetraborides," *Advanced Engineering Materials* 27, 2400842 (2024), [doi](https://doi.org/10.1002/adem.202400842) | Rare-earth borides | Ball milling | Making the boride nanoparticles themselves |
| Cao et al., "Carbon nanotube (CNT) metal composites exhibit greatly reduced radiation damage," *Acta Materialia* 203, 116483 (2021), [doi](https://doi.org/10.1016/j.actamat.2020.116483) | Carbon nanotubes in metal | Not checked | Dispersed phases soak up radiation damage |
| Kim et al., "Demonstration of Helide formation for fusion structural materials as natural lattice sinks for helium," *Acta Materialia* 266, 119654 (2024), [doi](https://doi.org/10.1016/j.actamat.2024.119654) | Helium-absorbing phases in fusion structural alloys | Not checked | Particles can trap the helium that radiation makes |
| Doležal et al., "Atomistic mechanisms of oxidation and chlorine corrosion in Ni-based superalloys: the role of boron and light interstitial segregation," *Acta Materialia* 301, 121556 (2025), [doi](https://doi.org/10.1016/j.actamat.2025.121556) | Boron and light interstitials in Ni superalloys | Atomistic simulation | Why boron at grain boundaries changes oxidation and chloride corrosion |

**What this says about methods.** The published line is **laser powder bed fusion of nickel-superalloy
composites** (Inconel 718, 625 and 939 with borides, or with carbides formed during the print), tested at
high temperature. All four LPBF composite papers above have A. John Hart, of MIT Mechanical Engineering, as
a coauthor. **In-situ reactions**
appear twice: carbides and silicides formed during printing, and, in a 2026 *Microscopy and Microanalysis*
abstract ([doi](https://doi.org/10.1093/mam/ozag053.744)), borides in In625+TiB2 turning into carbides.
Radiation and corrosion show up mostly as simulation and mechanism papers. A keyword search of the
group's 2019–2026 titles found **nothing on stir casting, phosphide dispersions, oxide-dispersion-
strengthened (ODS) alloys, DED or wire-arc printing, or drilling and geothermal**. Those parts of the call,
and the autonomous metallurgy lab itself, look new. They are worth asking about rather than assuming. No
funding or company ties for the metallurgy work turned up either.

### Start here

1. **Zhang et al., *Nature* 647, 390 (2025)** ([doi](https://doi.org/10.1038/s41586-025-09640-5)): CRESt,
   the robot architecture a student would extend to metals.
2. **Tekoğlu et al., *Composites Part B* (2024)**: the clearest metal-matrix composite result, tested at 800 °C.
3. **Tekoğlu et al., *Additive Manufacturing Letters* (2025)**: already a high-throughput composite workflow,
   so the natural place to pitch automation.
4. **Kim et al., *Journal of Materiomics* (2022)**: wetting governs any liquid-metal route to these composites.
5. **Ren et al., "Autonomous experiments using active learning and AI," *Nature Reviews Materials* 8, 563
   (2023)** ([doi](https://doi.org/10.1038/s41578-023-00588-4)): two pages on how the group thinks about
   autonomous experiments.
6. For the nuclear angle, **Kim et al., *Acta Materialia* (2024)** on helium-trapping phases.

From outside the group, two papers show particles added to printed metals: Martin et al., *Nature* 549,
365 (2017) ([doi](https://doi.org/10.1038/nature23894)), and NASA's GRX-810, an ODS alloy made by LPBF,
Smith et al., *Nature* 617, 513 (2023) ([doi](https://doi.org/10.1038/s41586-023-05893-0)). For ODS
steels in reactors, Odette et al., *Annual Review of Materials Research* 38, 471 (2008)
([doi](https://doi.org/10.1146/annurev.matsci.38.060407.130315)).

## 3. What "autonomous fabrication and testing" could look like

Ju's call names the goal, not the machines, so this section is our sketch of a make-and-test loop for
particle-strengthened metals, built from standard metallurgy. Check it against what his postdocs say.

**The loop.** An agent or optimizer picks the next composite: matrix, particle type, particle fraction and
size, and process settings. Then:

1. **Weigh and dose** the matrix metal and the ceramic powder.
2. **Combine** them by one of the routes below.
3. **Solidify or consolidate** into a button, a casting, a printed block or a pressed pellet.
4. **Section and prepare**: cut, mount, grind, polish.
5. **Test**, fast measurements first.
6. **Image and analyze**: particle size, spacing and clustering, porosity, phases.
7. **Feed the results back**, and send the best few samples on to slow tests.

**Ways to get the particles in**

| Route | How the particles get in | What is hard to automate | Where a mechanical engineer helps |
|---|---|---|---|
| Stir casting | Ceramic powder is fed into a stirred melt, then cast | Particles that don't wet the melt float, clump or settle; dosing fine powder into a hot, stirred crucible | Powder feeders, stirrer and crucible handling, molds, an inert-gas enclosure |
| In-situ reaction | Particles form inside the melt or during printing from added elements or compounds (for example boron and titanium forming a boride) | Controlling the reaction and its by-products, and knowing what formed without a microscope on every sample | Feeding reactive additions at a set rate, temperature control, sampling |
| Arc melting | Small buttons melted from weighed pieces and powder pellets, flipped and remelted | Loading, flipping and unloading under argon | Hearths, grippers, flip mechanisms |
| Powder metallurgy | Matrix and ceramic powders milled together, then sintered or hot-pressed | Moving powders and dies between machines, safely | Powder handling, die loading, glovebox interfaces |
| Laser or arc additive manufacturing | Mixed or coated powder blown into a laser melt pool (DED), or a cored wire carrying particles (wire-arc); mixed powder in a powder bed (LPBF) | Each machine's own setup, and keeping particles from burning off, segregating or clumping in the melt pool | Feeders, mixing, build plates and fixtures, cameras on the melt pool |

A useful property of DED with two powder feeders is that it can grade the particle fraction along one
block, so one build covers a range of compositions.

**Tests, fastest first**

| Property | Fast proxy (minutes to hours) | Slow test (days to months) |
|---|---|---|
| Strength | Microhardness and hardness maps | Tensile bars |
| Creep | Hardness at temperature, indentation creep | Small-punch creep, then uniaxial creep |
| Corrosion | Open-circuit potential, polarization resistance (LPR), impedance | Weeks of immersion, molten-salt exposure |
| Radiation | Hardening after ion irradiation, measured by nanoindentation | Microscopy of the damage; neutron irradiation |

A self-driving loop runs the fast proxies on everything and spends the slow tests only on what the proxies
rank highest. The lab's own twin lists its 30-day corrosion test among its bottlenecks for the same reason. Ion
irradiation and neutron work happen at outside facilities, so radiation results are batch work, not part
of the daily loop.

**Where a mechanical engineer adds the most.** Most of the hard steps are mechanical: getting fine,
cohesive powders to flow at a known rate; moving hot crucibles and molds; holding small samples firmly
through cutting, grinding and polishing; sealing test cells; keeping argon in and oxygen out; and the
interlocks that make molten metal, lasers and arcs safe to leave running. This is the work Ju says
self-driving labs are short of people for.

## 4. What VCL already has, mapped onto that loop

Each row is tagged the way the [vertical lab page](https://vertical-cloud-lab.github.io/byu-vcl/) tags its
figures: **Real** (exists and has run), **Concept** (designed in CAD, not built) or **Design** (in the
vertical-lab model or twin, not bought). Be just as plain about this in a pitch.

| Step in the loop | VCL piece | Status | What it does today | Where it meets Ju's work |
|---|---|---|---|---|
| Choose the next experiment | Bayesian optimizers (BOFN, pKGFN) and the digital twin ([vertical lab page](https://vertical-cloud-lab.github.io/byu-vcl/)) | Real (software, so far run in the twin) | Optimize over a network of process steps; the twin compares an automated lab with a conventional one on the same seeds | Composite design is a multi-step network too: particle type and fraction, then processing, then several tests |
| Run instruments by agent | "Run from a comment": Claude Code sessions driven from GitHub threads, over the lab's tailnet, with people approving risky steps | Real | Runs the CubXL, the potentiostat's PC, the powder doser and the arm; Sterling's MRS 2026 talk counts about 6,000 agent sessions | Ju asks for "AI-driven design and agentic workflows"; this is the lab's daily practice |
| Weigh out powders | [Powder doser](https://github.com/vertical-cloud-lab/powder-doser): printed auger onto a 0.1 mg balance, closed loop | Real | 1 g doses within ±5 % on seven of 13 powders | Ceramic additions are weighed powders, often fine and cohesive: the hard cases for any doser |
| Handle liquids and inks | Opentrons OT-2 and the CubXL's pipettes ([#349](https://github.com/vertical-cloud-lab/byu-vcl/issues/349), [#133](https://github.com/vertical-cloud-lab/byu-vcl/issues/133)) | Real | Color-mixing and precipitation plates on the OT-2; pipetting, capping and stirring on the CubXL, all driven from comments | CRESt is built around an OT-2 too, and the group's inkjet-plus-LPBF screen is, at heart, dispensing nanoparticle inks in a pattern |
| Put particles into metal | [In-chamber doser](../../../modules/miniature-powder-doser/miniature-doser/README.md#where-it-was-first-drawn-inside-the-atomizer-chamber) ([PR 274](https://github.com/vertical-cloud-lab/byu-vcl/pull/274)): the doser folded to 80 × 85 × 61 mm, feeding granules into the atomizer's melt stream 8 mm above the plate, for oxide-dispersion-strengthened (ODS) powder for laser powder bed fusion | Concept | Not built. Drawn with a 316L printed auger, a vacuum-rated stepper, in-place calibration on a load cell in argon, and a camera counting granules; raising it 15 mm changes their time on the melt from about 4 to 13 ms | The most direct overlap: a way to make composite powder in small batches |
| Melt and make powder | AMAZEMET rePowder ultrasonic atomizer in CB 154 | Real | 10 runs between Oct 2 and Nov 13, 2026 ([DAL #286](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/286)), aluminum and bronze | Small-batch spherical powder, plain or composite, for laser or DED printing |
| Print | Agent-designed desktop LPBF machine ([DAL #260](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260), [DAL #435](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/435)); a powder DED (InssTek MX-Lab) and a wire-laser DED (Meltio M450) in the vertical-lab model | Design | No metal printer in the lab yet | Ju lists laser and arc AM as a plus. The twin's own caveat: DED blocks solidify at about 10²–10⁴ K/s against LPBF's ~10⁶ K/s, so DED screens can rank alloys meant for LPBF wrongly. That matters for particle size and distribution too |
| Cut and machine | A machining cell for the atomizer's charge cups ([#367](https://github.com/vertical-cloud-lab/byu-vcl/issues/367)) and a wire EDM cutting tensile bars off build plates ([#518](https://github.com/vertical-cloud-lab/byu-vcl/issues/518)), both in the vertical-lab model; BYU's own shops for one-off parts | Design | Fixtures and routes drawn and animated, nothing bought | Every cast or printed composite has to be sectioned before it can be tested; this is mechanical engineering work |
| Test corrosion | CubXL gantry plus a NuVant EZstat-Pro potentiostat ([runbook](../../../potentiostat/ezstat-pro/README.md#7-corrosion-checks-for-the-alloy-work), [#231](https://github.com/vertical-cloud-lab/byu-vcl/issues/231)) | Real, early | An agent runs the corrosion sequence over Remote Desktop: OCP 30 min, LPR ±10 mV at 0.167 mV/s, a hold at E_corr + 50 mV. Checked on resistors (Rp of a 10.00 kΩ load within 0.1 %); the first metal runs, nickel-aluminum bronze in 3.5 % NaCl, are the runbook's next step. No EIS on this unit | Corrosion resistance is one of Ju's three targets |
| Tend machines | PiPER six-axis arm cell ([robot-arms](https://github.com/vertical-cloud-lab/robot-arms)) | Real | Tends an A1 mini printer and rehearses instrument jobs | Loading crucibles, coupons and fixtures |

**What VCL doesn't have**, so don't pitch it as ours: creep testing, irradiation, high-temperature or
molten-salt corrosion, its own arc melter or stir caster (master alloys have been discussed with a
collaborator's arc melter at the University of Utah), a metal printer, or an electron microscope in the
room (a tabletop SEM is in the vertical-lab model only).

## 5. Pitches a student could make

Each is sized for a summer and builds on something VCL has already run or drawn. Pick the one that
matches what you have built before, and say plainly which parts exist.

1. **A ceramic-powder feeder for melts.** Extend the powder doser to meter fine ceramic powders (oxides,
   borides, carbides) at a set rate, under argon, with closed-loop mass feedback and a camera on the
   outlet, into a crucible, a stir caster or a melt stream. Deliverable: the feeder, its calibration
   curves for two or three powders, and a command-line interface an agent can drive. Builds on: the
   powder doser and the miniature module's capillary and vibration-motor outlet.
2. **In-flight dispersion during atomization.** Build the in-chamber doser concept and bench-test it on a
   water jet before any melt: dose rate, steadiness, and the camera count against a load cell. Deliverable:
   a tested module and a plan for the first composite-powder run. Builds on: PR 274's design for the
   rePowder.
3. **A robot-tended sample-prep cell.** Grippers and fixtures so one arm can move small cast or printed
   buttons through sectioning, grinding and polishing, and onto a hardness tester, with an image check of
   each polished face. Deliverable: the fixtures, a scripted cycle, and the cycle time per sample.
   Builds on: the machining-cell and wire-EDM designs and the PiPER arm.
4. **An agent-run corrosion screen for composite coupons.** A multi-coupon electrochemical cell with a fixed
   exposed area, the runbook's OCP → LPR sequence, and agent-written analysis, then a version for hot brine
   (deep boreholes are hot and salty). Deliverable: the cell, the protocol and a first dataset. Builds on:
   the CubXL and EZstat runs.
5. **Eyes on the melt pool.** A camera and filter rig that watches laser or arc deposition and an agent
   that flags defects as they form, the way CRESt's cameras and vision-language models watch its runs.
   Deliverable: the rig, labeled footage, and a detector with its error rates. Builds on: the lab's stream
   cameras and the printer-plate checks the agents already make.

6. **Liquid-handled particle screens for LPBF.** The group already screens nanoparticle additions by
   inkjet-printing them onto a powder bed before laser melting (Tekoğlu et al. 2025). A pipetting gantry
   can do a coarser version: dispense a grid of nanoparticle suspensions at known loadings onto powder
   layers or plates, dry them, and image the deposits before they go to a printer at MIT. Deliverable: a
   deck layout, dispensing and drying protocols, and deposit-uniformity data an agent can read. Builds on:
   the CubXL and OT-2, which VCL already drives from comments.

In every pitch, the mechanical part (feeders, fixtures, cells, grippers, enclosures) is what Ju asked for,
and the agent part (driving it from a command line and reading what it produces) is what makes it a
self-driving lab rather than a machine.
