# Ju Li's metal-matrix composite work, and where VCL fits

Background for students answering Ju Li's call for visiting students (Dec 14, 2026; quoted in the
[README](README.md#the-visiting-student-position-dec-14-2026)). Sections 1–3 summarize what his group has
published and built; section 4 maps it onto what the Vertical Cloud Lab (VCL) already has; section 5 turns
that into pitches a student can make.

<!-- SECTIONS-1-3 -->

## 4. What VCL already has, mapped onto that loop

Each row is tagged the way the [vertical lab page](https://vertical-cloud-lab.github.io/byu-vcl/) tags its
figures: **Real** (exists and has run), **Concept** (designed in CAD, not built) or **Design** (in the
vertical-lab model or twin, not bought). Be just as plain about this in a pitch.

| Step in the loop | VCL piece | Status | What it does today | Where it meets Ju's work |
|---|---|---|---|---|
| Choose the next experiment | Bayesian optimizers (BOFN, pKGFN) and the digital twin ([vertical lab page](https://vertical-cloud-lab.github.io/byu-vcl/)) | Real (software, so far run in the twin) | Optimize over a network of process steps; the twin compares an automated lab with a conventional one on the same seeds | Composite design is a multi-step network too: particle type and fraction, then processing, then several tests |
| Run instruments by agent | "Run from a comment": Claude Code sessions driven from GitHub threads, over the lab's tailnet, with people approving risky steps | Real | Runs the CubXL, the potentiostat's PC, the powder doser and the arm; Sterling's MRS 2026 talk counts about 6,000 agent sessions | Ju asks for "AI-driven design and agentic workflows"; this is the lab's daily practice |
| Weigh out powders | [Powder doser](https://github.com/vertical-cloud-lab/powder-doser): printed auger onto a 0.1 mg balance, closed loop | Real | 1 g doses within ±5 % on seven of 13 powders | Ceramic additions are weighed powders, often fine and cohesive: the hard cases for any doser |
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

In every pitch, the mechanical part (feeders, fixtures, cells, grippers, enclosures) is what Ju asked for,
and the agent part (driving it from a command line and reading what it produces) is what makes it a
self-driving lab rather than a machine.
