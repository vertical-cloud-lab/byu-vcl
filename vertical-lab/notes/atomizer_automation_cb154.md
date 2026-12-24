# Automating the atomizer in CB 154 with one fixed UR10e

*For [digital-alloy-lab issue 648](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/648). Written
2026-12-24 on byu-vcl PR 318. It follows the vertical lab's plan, [`atomizer_automation.md`](atomizer_automation.md),
step by step, and is meant to be read on its own.*

The atomizer in CB 154 is DAL's AMAZEMET rePowder, an ultrasonic atomizer. An induction furnace melts the charge in a
graphite crucible over a nozzle. The melt drops onto a vibrating plate, and the powder falls down a cone into a
collection cup. Sterling (2026-12-24): "The atomizer in CB 154 will have a fixed UR10e with no mobile base. Assume
one arm." So this note goes through every step of a run, in the order of DAL's SOPs, for one UR10e bolted down beside
the machine. The vertical lab is a simulated lab with two UR10e arms on MiR250 mobile bases, and its plan is the other
note.

The arm is assumed to have a Robotiq 2F-85 gripper and a wrist camera (an Intel RealSense D405), as the vertical lab's
arms do. CB 154's own choice may differ.

**Where the base goes isn't picked here.** A separate run on
[digital-alloy-lab PR 647](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/647) is working that out. Its
measuring sheet (`atomizer-collection-cup/robot/measuring_sheet.pdf`) has seven items for the base, F1-F7:

- free floor for a pedestal;
- the walls and the ceiling;
- the floor itself, and whether anchors may be drilled;
- power and a ground point;
- where the arm's other jobs are: the furnace lid's knob and its latch lever, the chamber door's handle and swing, the
  touchscreen, and the big red switch, which the arm must not block.

Steps marked **(base)** below are the ones whose answer depends on where the base goes. Mostly the question is whether
one position reaches both the cup under the cone (its flange is about 240 mm above the floor) and the furnace on top.

**The "Who" column**

- **Arm**: the arm can do it alone, with a tool it picks up from a rack in reach.
- **Fixture**: the arm can do it with the fixture named.
- **Second arm**: it needs two hands at once. With one arm, either a fixture stands in for the second hand (named
  where one is plausible) or a person keeps the step.
- **Person**: it stays a person's job, for the reason given.
- **Machine, sensor or interface**: no arm is needed.

## The collection cup is the new one

This note assumes the twist-collar cup that DAL PR 647 designed. It is a steel pot that hangs from an adapter on the
cone's KF-50 flange and locks by turning a bronze collar 45°. It has no valve and nothing sits in its bore, so one
arm can take it off.

1. PR 647's fingertips, made for the collar, go in open and 4.5 mm low.
2. They touch off upward into the collar's notches and close.
3. The arm turns the collar back 45°. That takes 3.7 N·m greased or 8.9 N·m dry, and the arm stops at 9 N·m.
4. It lowers the pot 18.5 mm and slides it 260 mm out to the front.

A lid, the adapter's twin, hangs in a lid fork. The arm pushes the pot up into it, and the same 45° turn of the collar
locks the lid on. Three interlocks go with it:

- a "vented" pressure switch on the chamber, before the collar turns;
- a "cool" thermocouple pair, reading the pot's bottom under 60 °C, also before the collar turns;
- an inductive "locked" sensor that sees a screw in the collar once a pot is on.

PR 647 has the dimensions, the hand procedure and the parts list.

With no valve, the pot is open from the moment it leaves the socket until its lid is on. Argon is 1.4 times as dense
as air, so the pot stays full of argon at first. PR 647 estimates that oxygen diffuses 2.5-3 cm in the 15-20 s of its
carry, with the powder 84 mm under the rim. Nobody has measured it; an O₂ sensor in a pot on the bench would.

Powders that can take no air (fine Al, Mg, Ti, Zr) need a lid station on the machine's front or the glovebox.
Measurement 23 on PR 647's list checks the room for a lid station. A fixed arm can have the lid fork close to the cone,
which keeps the carry short **(base)**.

## Every step, with one fixed arm

### Start-up (SOP "Start Up")

| Step | Who | What it needs |
| --- | --- | --- |
| Recording cameras on | Machine | The cameras run all day |
| Ground wire checked | Sensor | A fixed milliohm check on the bonding point, logged each start |
| Leaks, damaged wires, the machine clean inside and out | Person | A daily walk-round, as the manual asks; the cameras help |
| Pump oil in its sight glass; heat-exchanger water level | Sensor | A camera on the sight glass, a level switch |
| Argon: cylinder pressure noted, regulator at 8 bar | Sensor, person | A pressure transducer. Cylinder swaps stay a person's |
| Chilled water and compressed air on | Fixture | A motorized water valve and an air solenoid in place of the hand valves |
| The big red switch | Person | It is the machine's safety isolator. The arm must not block it (F7) |
| HMI login and program | Interface, or arm **(base)** | An interface from AMAZEMET is the sound route. Until then the arm presses the touchscreen with a capacitive stylus, and the screen has to be in reach (F7) |

### The ultrasonic tower (SOP "Configuring the Ultrasonic Tower")

| Step | Who | What it needs |
| --- | --- | --- |
| Booster, transducer and sonotrode put together at 65 and 60 N·m; the stack into its housing | Person | Rare, and a slip costs $5-10k (DAL issue 161) |
| Plate on, upper sonotrode on at 50 N·m, height set with the gauge plate, rescan, wet test | Arm **(base)** | A torque-limited stack wrench that takes the 50 N·m reaction inside itself, so the arm only positions it, and a gauge plate, both in a rack. The work is through the chamber's door, so the door's side has to be in reach |

### Loading the furnace (SOP "Loading the Furnace")

| Step | Who | What it needs |
| --- | --- | --- |
| Nozzle: light through the bore, globs off with tweezers | Arm, fixture | Tweezer fingers, and a backlit camera to see the bore. Drilling out a closed nozzle stays a person's |
| Crucible BN-coated the night before | Arm, fixture | A spray-can tool and a ventilated spray booth in reach; or a person |
| Crucible rebuilt: nozzle in its holder, crucible snug and never forced, seal, insulation, the graphite nut on from below, the thermocouple hole lined up | Second arm **(base)** | One hand holds the crucible from above while the other turns the nut from inside the chamber. With one arm, a holder dropped in from the top could stop the crucible turning while the arm reaches the nut through the door, if one base reaches both. Otherwise a person keeps it |
| Side and top insulation; thermocouple bent close | Arm **(base)** | From the top of the furnace |
| Sealing rod stood on the nozzle, lever down, safety pin in | Arm **(base)** | From the top |
| Clean cup on | Arm, fixtures **(base)** | PR 647's rest stand holding a clean pot, fixed in reach. PR 647's fingertips, swapped from a stand or on a second 2F-85 behind a tool changer (PR 647's optional lines T6-T8). The "locked" sensor |
| Charge cleaned and weighed (250-300 g) | Person, or arm with a fixture | A balance in reach |
| Furnace seal wiped; lid closed; latch adjusted until nothing hisses | Arm **(base)** | One after the other: the lid by its knob, then the latch's loop and lever. The vertical lab's clip uses two arms here, but neither holds anything while the other works. The pump-down's rate of rise stands in for "nothing hisses" |

### The run (SOP "Atomizer Trial")

| Step | Who | What it needs |
| --- | --- | --- |
| Purges, washes, melt, hold, ultrasonics, pour, end of run | Machine; interface, or arm **(base)** | Keys on the HMI: an interface from AMAZEMET, or the stylus |
| Watching the plate through the pour; the O₂ reading; the generator's display | Sensor, person | The viewport cameras, and a camera on the HMI and the generator. A person watches the first runs and every new alloy family |
| Steering the plate during the pour (ours, not in DAL's SOPs) | Second arm, or fixture | The vertical lab's idea has two arms turn two knobs on a stage under the plate. With one arm, a motorized two-axis stage, or no steering |

### Cooldown and shut-down (SOP "Cooldown and Shut Down")

| Step | Who | What it needs |
| --- | --- | --- |
| Wait to about 400 °C; vent | Machine | |
| Argon cylinder closed | Fixture | A solenoid on the regulator's outlet |
| Chamber door opened: two clamps, then the door | Arm **(base)** | The door's handle and swing in reach (F7); only after the HMI reads atmosphere |
| Furnace lid opened, then closed against dust | Arm **(base)** | As at loading |

### Powder collection and cleaning (SOP "Powder Collection and Cleaning")

| Step | Who | What it needs |
| --- | --- | --- |
| Paper under the door's opening | Fixture | A tray under the door, put in once |
| Powder brushed off the plate, cone, view port and bowl into the cup, in a circle | Arm **(base)** | A brush the gripper can't drop (a square grip between two collars), a rest it lies in one way only, a disposable head per run from a magazine, and a grounded can to strip the used head into. All in reach, and the inside of the chamber in reach through the door |
| Dust settles, a minute | Machine | A timer |
| Cup off: collar turned back 45°, the pot lowered and slid out | Arm, fixtures **(base)** | The "vented" and "cool" interlocks; PR 647's fingertips; force-mode touch-off |
| Lid on: the open pot carried upright to the lid fork, pushed up into the lid, collar turned to lock | Arm, fixture **(base)** | PR 647's lid fork with a clean lid on a fixed stand, as close to the cone as the room allows: the pot is open until this step ends |
| Argon into the lidded pot through the lid's check valve | Person | The purge fitting isn't designed |
| Lidded pot taken to the sieve | Person | No mobile base. A person carries it (3-5 kg), or a cart |
| Powder into a jar, pot cleaned, splashes and leftovers weighed | Person | At the sieve. A fixed arm could weigh with a balance in reach |
| Door, sonotrode and plate cleaned; plate off if cracked | Arm **(base)** | As for the plate above |
| Chamber vacuumed with the ATEX vacuum, then wiped | Arm, fixture **(base)** | The vacuum's wand in a holder in reach. Sealing and carrying the vacuum's liner stays a person's |
| Slag out, nozzle checked, furnace rebuilt | Second arm **(base)** | As at loading |
| Every seal wiped with IPA | Arm, fixture | Pre-saturated 70 % IPA wipes in a dispenser in reach |
| Clean pot on, from the rest stand | Arm, fixtures **(base)** | As above, with the "locked" sensor |
| Floor swept; full liners to the bucket; jar to the closet | Person | |

### Maintenance (SOP "Maintenance")

Daily looks by camera. Weekly and longer jobs stay with a person or AMAZEMET: the pump's oil and filters, the KF
clamps, the safety filter and flapper seals, the HEPA into sand, the hinges.

## The order to automate them in

Simplest useful step first. Each step is useful before the next exists.

1. **The interlocks, with no arm yet.** Fit the "vented" pressure switch, the "cool" thermocouples and the "locked"
   sensor, plus the ground check and a camera on the HMI and the generator.
   - Why first: they make a person's cup change safer straight away, and they are the go and no-go signals every
     later arm step uses.
   - Needs: PR 647's parts for them and its measurements 26-28 (a free chamber port, and mounting points behind the
     pot and beside the collar).
2. **The new cup, used by hand.** Make PR 647's adapter, pots, collar, lids, lid fork and rest stand, and change the
   cup by PR 647's hand procedure.
   - Commission it as PR 647 says: with the PETG pot, then the steel pot empty, then after a powder run.
   - Why: it is useful by itself (one person, no valve to work), and every arm step for the cup needs it.
3. **The cup change by the arm**: unlock, slide out, lid on at the fork, clean pot on.
   - Why third: it is the simplest arm job that matters. It needs one arm, no tool beyond the fingertips, and one set
     of fixtures, and PR 647 has already designed it and checked its reach.
   - Needs: the base settled (F1-F7 and PR 647's reach study), the arm installed and grounded, PR 647's fingertips
     (fitted for good at first, since nothing else uses the gripper yet), the fork and rest stand on fixed mounts, a
     force-mode touch-off, and step 1's interlocks wired to the UR's inputs.
4. **Opening and closing the chamber door and the furnace lid**, with the lid's latch.
   - Needs: F7's positions in reach **(base)**, grips for the door's clamp knobs and the latch's loop and lever, and
     the rate of rise as the leak check.
   - With steps 3 and 4 the arm can do the whole end of a run except the brushing.
5. **Brushing the powder into the cup.**
   - Needs: the brush with its rest, magazine and waste can in reach, the inside of the chamber in reach through the
     door **(base)**, and a way to swap between the brush's grip and PR 647's fingertips: a fingertip stand, or PR 647's
     tool changer with a second 2F-85.
6. **Vacuuming the chamber.**
   - Needs: the ATEX vacuum's wand in a holder, and the same reach as step 5. The liner stays a person's.
7. **The HMI.**
   - Needs: an interface from AMAZEMET (ask first; their newer units have a PLC with an API), or a stylus and the
     screen in reach.
8. **The plate.**
   - Needs: the stack wrench that takes its own reaction, the gauge plate, and AMAZEMET's agreement on the plate and
     the sonotrode's torque.
9. **The crucible and the furnace rebuild.** The hardest.
   - Two hands at once: the nut from below while the crucible is held.
   - The graphite cracks if forced, so torque limits come from bench trials with spare graphite.
   - Needs a crucible holder to stand in for the second hand, and **(base)** both the furnace's top and the chamber's
     inside in reach. Expect a person to keep it for a long time.
10. **Steering the plate during the pour.** Optional: a motorized stage, not a second arm.

**What changes with no mobile base.**

- Everything the arm uses has to be in reach of one spot: the lid fork, the rest stand, the brush and its magazine
  and can, the fingertip stand, and a rack for the tools.
- A person (or a cart) takes the lidded pot to the sieve, and loads clean pots and lids into the rest stand and the
  fork.
- The vertical lab's clip `atom_container` shows the same cup cycle with these fixtures on a MiR250. It is a picture of
  the cycle, not of CB 154: see [`atom_latch_container.md`](atom_latch_container.md).
