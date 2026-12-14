# MIT *How to Make (Almost) Anything* (MAS.863) and what the lab already has

Issue [#554](https://github.com/vertical-cloud-lab/byu-vcl/issues/554), 2026-12-09. The question: go through
MIT OpenCourseWare's [MAS.863, Fall 2002](https://ocw.mit.edu/courses/mas-863-how-to-make-almost-anything-fall-2002/)
and set what the course teaches against what the Vertical Cloud Lab already uses or has considered (tools, machines,
simulations) across all of its repos, issues and pull requests.

## Where the materials are (not in this repo)

The course was fetched from the CubXL Pi (residential IP), as asked. OCW also answered a GitHub runner directly, so a
datacenter IP is not blocked today. The materials are **not committed here**. They are licensed
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

| What | Where | Size, checksum |
| --- | --- | --- |
| OCW's full-course download, [`mas.863-fall-2002.zip`](https://ocw.mit.edu/courses/mas-863-how-to-make-almost-anything-fall-2002/mas.863-fall-2002.zip) | CubXL Pi, `~/course-materials/mit-mas863-htmaa-fall-2002/` | 12,991,018 bytes, 269 files (16 PDFs); sha256 `1c5b2529cfdfd86eaa44f39f3d8326978a5b528a4237d3f99ca869068261fd6c` |
| HTML of the HTMAA 2026 and 2025 schedules, the "earlier years" roster and the 23 [academy.cba.mit.edu](http://academy.cba.mit.edu/classes/) topic pages the 2026 schedule links to | same folder, `related.tgz` (URL list in `related-urls.txt`) | 80,462 bytes; sha256 `050ea0586e1023155dd6aa0d09cccd7555f5bca10dfc0fc1ec748807a8adfdba` |

The folder has a `README.txt` saying the same. It is the only change made on the Pi.

## 1. The 2002 course, as OCW has it

Graduate, Media Arts and Sciences, taught by Neil Gershenfeld and Isaac Chuang. One 3-hour session a week, each led
by Gershenfeld or a guest (Bakhtiar Mikhak, Joe Paradiso, Chris Csikszentmihalyi) with two or three TAs, shop staff
and students, who wrote most of the surviving tutorials. Sixteen students in 2002, among them Axel Kilian, David Merrill,
Hayes Raffle, Kyle Steinfeld, Michael Sung and Russ Tedrake
([roster](https://fab.cba.mit.edu/classes/863.25/file/earlier.html)).

**What OCW kept and what it didn't.** The package is small: five pages (syllabus, calendar, lecture notes,
assignments, related resources) and 16 PDFs, about 7,000 words in all. No lecture videos or slides. Most syllabus
entries (the Cobalt tutorial, Modela and 3D-printer instructions, the Protel 99 notes, Paradiso's electronics primer,
the networking schematics and ORCAD files) were links to the class's own website, which OCW did not archive and which
is no longer online: [fab.cba.mit.edu/classes](https://fab.cba.mit.edu/classes/) starts at 2003. The assignment PDFs are
also numbered differently from the lectures (OCW's "Assignment 7" is a second copy of the laser cutter tutorial, and
"Assignment 10" is an FPGA exercise).

| # | Unit (lecturers) | Tools, machines and software named in the OCW materials |
| --- | --- | --- |
| 1 | Design tools (Gershenfeld, Sawhney, Direkova) | Cobalt (solid modeler), Rhino (NURBS surfaces), Autodesk Inventor (mentioned), trueSpace (rendering, fly-throughs); meshes, STL and DXF for interchange; "folding" polyhedra from flat polygons |
| 2 | Laser, waterjet, NC knife cutting (Gershenfeld, DiFrancesco, Mohan) | 100 W laser cutter, 18 × 32 in bed, driven from CorelDRAW 9 through the "X100" printer driver (0.004 in lines cut, wider lines raster; line color sets power, speed and PPI); OMAX abrasive waterjet (DXF into OMAX Layout, then the `.ORD` path to the cutter by floppy; quality 1 to 5, machinability and thickness set at the machine); NC knife (vinyl) cutter; rasterizing images; Gerber to HPGL |
| 3 | Microcontroller programming (Mikhak, Lyon, Merrill) | PIC microcontrollers and PicBasic Pro (Tom Igoe's MIDI code), driving solenoids, stepper motors from a PIC |
| 4 | Machining (Gershenfeld, DiFrancesco, Miller) | Cutting glass on the waterjet, the Roland Modela, the 3D printer, John DiFrancesco's fab lab tutorials |
| 5 | Circuit design (Paradiso, Ma, Benbasat, Sung) | Joe Paradiso's electronics primer, parts and circuits sheets, a pseudo-random sound generator, stepper drivers, resistor color codes; Findchips, Digi-Key, TI; *Practical Electronics for Inventors* |
| 6 | 3D printing, NC machining (Gershenfeld, DiFrancesco, Steinfeld) | Roland Modela desktop mill, the Media Lab's 3D printer (model not named), gear generators for printers or cutters |
| 7 | PCB design and fabrication (Mikhak, Lyon, Ananian) | Protel 99 (schematic and footprint), PCBs milled on the Roland Modela, a PCB fixture bed |
| 8 | Forming and joining (Csikszentmihalyi, McKinley, Raffle) | Brazing and soldering; injection molding, with the advice to avoid it unless you need many parts, a particular material or in-molding; alternatives: CNC, 3D printing, stereolithography, casting in soft molds (plastics) or hard molds (metal), hand forming in epoxy clays and Sculpey |
| 9 | Sensors, actuators and displays (Paradiso, Ma, Vora) | Paradiso's sensor notes ("Joe P revisited") |
| 10 | 3D input (Gershenfeld, DiFrancesco, Parkes) | 3D scanning (no detail survives) |
| 11 | Wired and wireless communications (Gershenfeld, Krikorian, Kilian) | Networking standards, networking hardware schematics, assembly code and ORCAD files; MIDI; Shannon's *A Mathematical Theory of Communication* |
| 12 | Project presentations | |

The assignments, as OCW numbers them (they don't follow the lecture topics):

- **1.** Design, model and render a computer interface usable by a large animal of your choosing, not a human. (The
  syllabus adds "design and model a solution to a problem from ThinkCycle".)
- **2.** Render a threaded part with dimensions and machine it in aluminum. Extra credit: a fly-through in trueSpace, and
  **model its fundamental mode in ANSYS and find the resonant frequency**.
- **3.** Machine a self-inverting top with your name engraved.
- **4.** Learn the laser cutter, the 3D printer and the waterjet, and make something with them, "ideally: a mockup of your
  machine-that-makes-a-machine".
- **5.** Work with some cool materials and make packaging, pushing what "packaging" means.
- **6.** A web page for the semester project, "drawing on as many of the semester's units as possible".
- **7.** (The PDF is a second copy of the laser cutter tutorial.)
- **8.** Logistics for the wireless lab, plus Shannon's paper.
- **10.** FPGA: Pong or Breakout on an XESS XSA-100 board driving a VGA monitor, built in Xilinx WebPACK.

Three things in the PDFs are still worth reading for us:

- **The laser cutter tutorial** (Brygg Ullmer). Never cut PVC or other chlorinated plastics (chlorine gas), and be
  wary of Lexan and PCB stock. Never leave a cut unattended: a mirror fell off mid-cut and the beam set the head's
  rollers alight. Kerf is wider at the top surface than lower down, which matters for press fits. Cut inner features
  before the outline, because a freed part shifts. Starting settings: 1/8 in acrylic vector cut at power 50 and speed
  2 in one pass, raster at 30 and 70; 1/8 in cherry in three passes; corrugated cardboard at 80 and 16.
- **Waterjet procedure** for the OMAX: DXF to tool path to machinability and thickness, and glass on a plywood
  sacrificial sheet with a low-pressure pierce so it doesn't crack along the grate.
- **"3D modeling: things I've learned"** (Hayes Raffle): solids versus NURBS versus meshes, why STL and DXF are the
  common ground, and saving native files alongside every export.

## 2. The same course in 2026, for comparison

HTMAA still runs every fall, now as MAS.863/4.140/6.9020 ([2026 schedule](https://pub.cba.mit.edu/863.26/site/);
the topic pages are shared with Fab Academy at [academy.cba.mit.edu](http://academy.cba.mit.edu/classes/)). The 2026
units: computer-aided design; project management; computer-controlled cutting; embedded programming; 3D scanning and
printing; electronics design; electronics production; computer-controlled machining; input devices; output devices;
mechanical and machine design (machine week); wildcard week; molding and casting; networking and communications;
interface and application programming; system integration; applications and implications; project development and
presentation. Recitations in 2026 include *AI agents*, *Edge AI*, EDA and motor control, and the interface unit now
lists Claude Code, Codex and Copilot among its tools.

What changed since 2002: Protel 99 and ORCAD became KiCad (and Fusion, EasyEDA and others); the Modela became Roland
SRM-20-class mills and fiber or UV lasers for PCBs, or a board house (JLCPCB, PCBWay, OSH Park); PIC and PicBasic became
tinyAVR 1-series, SAMD11/21, RP2040/RP2350 and ESP32-C3 in C, Arduino or MicroPython; Cobalt and trueSpace became
FreeCAD, Onshape, Fusion, Rhino/Grasshopper, Blender and OpenSCAD; the FPGA exercise became an optional topic
(IceStorm, TinyFPGA). New units that 2002 did not have: project management (git, websites), molding and casting as a
unit of its own, machine design with a group-built machine, system integration and a wildcard week (multi-axis
machining, EDM, welding, robotics, biology, textiles).

## 3. Crosswalk: each 2002 unit against what the lab has used or considered

Built from every issue, pull request and comment in the 24 `vertical-cloud-lab` repositories (about 1,580 issues and
PRs and 12,000 comments, read on 2026-12-09) plus the files on each default branch. The full tables, about 520 rows
with evidence links, are in [`inventory/`](inventory/). **Used** means bought, built, run, printed or flashed;
**considered** means proposed, quoted, designed or evaluated without being done; **rejected** says so.

### 1. Design tools (CAD/CAM/CAE)

2002: Cobalt, Rhino, Inventor, trueSpace.

- **Used.** Onshape is the main CAD, with a lab account and REST API; since the API ran out of calls on 2026-10-29,
  exports go through a browser
  ([byu-vcl#187](https://github.com/vertical-cloud-lab/byu-vcl/issues/187)), and FeatureScript has been generated for
  the doser ([powder-doser#178](https://github.com/vertical-cloud-lab/powder-doser/pull/178)). The first doser parts
  were in Fusion 360 and were moved into Onshape
  ([powder-doser#97](https://github.com/vertical-cloud-lab/powder-doser/pull/97#issuecomment-7245422280)). Code CAD:
  CadQuery (the atomizer collection cup, the desktop LPBF machine, the OT-2 lid camera mount and vial holder:
  [digital-wetlab#84](https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-6804352742)),
  build123d (atomizer charge cups), OpenSCAD (the tensegrity prism and joints,
  [tensegrity-optimization#35](https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/35)). AI CAD:
  [CADSmith](https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4435498756) (the lab's fork; Sterling's
  verdict was "very simplified kind of blocky geometries") and Zoo Text-to-CAD
  ([powder-doser#110](https://github.com/vertical-cloud-lab/powder-doser/pull/110)). Rendering: PyVista/VTK, a
  three.js model of CB 154 ([byu-vcl#441](https://github.com/vertical-cloud-lab/byu-vcl/pull/441)), Unreal Engine on
  BYU's supercomputer (see simulation below).
- **Considered or rejected.** Rhino/Grasshopper and nTop were rejected (not headless on Linux, or paid only); SolidWorks,
  Blender, AdamCAD and Frontier3D-style generative CAD were only looked at.

### 2. Laser, waterjet and NC knife cutting

2002: a 100 W laser cutter, an OMAX waterjet, a vinyl cutter.

- **Used.** Nothing. No laser, waterjet, vinyl or plasma cut appears anywhere.
- **Considered.** The HBLL library makerspace's laser cutter (24 × 18 in bed) for the OT-2 lid window, and BYU's
  staff-run waterjet in CTB 108, turned down for the same job
  ([byu-vcl#234](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5843062048)). Laser-cut tabs and
  waterjet steel for the doser carousel that was never built
  ([powder-doser#185](https://github.com/vertical-cloud-lab/powder-doser/pull/185#issuecomment-6271740887)). SendCutSend
  quotes for 36 sheet and CNC parts of the desktop LPBF machine
  ([digital-alloy-lab#266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7074633142)).

### 3. Microcontroller programming

2002: PIC microcontrollers in PicBasic Pro. (OCW's "Assignment 10" adds an FPGA exercise.)

- **Used.** Raspberry Pi Pico W (RP2040) in MicroPython 1.29 for the AS7341 color sensor
  ([byu-vcl#88](https://github.com/vertical-cloud-lab/byu-vcl/pull/88)) and the powder doser's actuators
  ([`firmware/main.py`](https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/hardware/test-module/firmware/main.py)).
  An Arduino Uno R3 running patched PANDA firmware, flashed with avrdude, drives the CubXL's capper, pipette plunger and
  stirrer ([`cubos/firmware`](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/cubos/firmware/README.md)).
  Raspberry Pi 5 and Zero 2 W are the embedded Linux hosts for cameras, the doser runner and the arm. The ESP32-C3 in
  the AirGradient ONE runs stock firmware.
- **Considered.** A Seeed XIAO RP2040 stand-alone stirrer controller; per-module RP2040 satellites with PIO step trains
  over USB or CAN; Pico 2 WH for the 25 planned dosers; a forked AirGradient firmware for eduroam. CircuitPython was
  rejected.
- **Not yet.** FPGAs, and bare-metal C below the Arduino layer.

### 4. Machining

2002: machine a threaded aluminum part and a self-inverting top.

- **Used.** Students turned aluminum charge cups and plugs for the atomizer on a manual lathe in BYU's ME Prototyping Lab
  and the CTB machine shop, from 20 mm bar cut on a bandsaw
  ([byu-vcl#277](https://github.com/vertical-cloud-lab/byu-vcl/pull/277#issuecomment-6226354437),
  [digital-alloy-lab#156](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/156)). A two-piece graphite
  crucible was machined in-house for the induction furnace
  ([`graphite-crucible`](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/docs/graphite-crucible/README.md)).
  Metallographic grinding and polishing ([caliber#12](https://github.com/vertical-cloud-lab/caliber/issues/12#issuecomment-5640004550)).
  A drill and bit kits ([`lab-drill-and-bits.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/docs/lab-drill-and-bits.md)).
  FreeCAD 1.0.2 CAM wrote G-code for 35 desktop LPBF pieces, checked in CAMotics, as software only
  ([digital-alloy-lab#294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294)).
- **Considered.** A Haas ST-10 bar-fed CNC lathe cell with cleaning and drying, to make cups automatically
  ([byu-vcl#373](https://github.com/vertical-cloud-lab/byu-vcl/pull/373)); a Makera Carvera desktop CNC mill on a
  vertical lift module tray ([byu-vcl#318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6638666913));
  an automated wire EDM for cutting tensile bars off LPBF builds
  ([byu-vcl#328](https://github.com/vertical-cloud-lab/byu-vcl/pull/328)); a Genmitsu 3018 GRBL router as the first
  doser gantry ([powder-doser#3](https://github.com/vertical-cloud-lab/powder-doser/issues/3)); a 316L collection
  cup turned from bar and TIG-welded.
- **Not yet.** CNC milling or routing of our own parts. (The CubXL itself is a G-code gantry under CubOS.)

### 5. Circuit design and analog instrumentation

2002: Paradiso's primer, stepper and solenoid drivers.

- **Used.** Stepper drivers: TMC2209, which replaced the Pololu Tic T500 on the CubXL pipette
  ([byu-vcl#260](https://github.com/vertical-cloud-lab/byu-vcl/pull/260)), and the Tic T500 on the doser. A DRV8871
  H-bridge for the doser's solenoid, a DRV2605L for its vibration motor, a 5 V buck and a shunt regulator
  ([powder-doser#172](https://github.com/vertical-cloud-lab/powder-doser/issues/172#issuecomment-5972185279)).
  Low-side MOSFET drivers with flyback diodes for the capper electromagnet and stirrer fan
  ([byu-vcl#147](https://github.com/vertical-cloud-lab/byu-vcl/issues/147#issuecomment-4869190492)). A relay and
  E-stop on the PiPER's power ([robot-arms#60](https://github.com/vertical-cloud-lab/robot-arms/pull/60)). NI DAQs with
  LabVIEW for the induction furnace ([custom-induction-furnace#8](https://github.com/vertical-cloud-lab/custom-induction-furnace/issues/8)).
  A borrowed NuVant EZstat Pro potentiostat over Remote Desktop
  ([`potentiostat/ezstat-pro`](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/potentiostat/ezstat-pro/README.md)).
  A multimeter and a soldering station ([`lab-supplies.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/docs/lab-supplies.md)).
- **Considered.** A Squidstat Plus (an auction win was cancelled, then the purchase was put on hold,
  [byu-vcl#26](https://github.com/vertical-cloud-lab/byu-vcl/issues/26#issuecomment-4226577353)); the open-source
  Rodeostat HC and MYSTAT potentiostats ([byu-vcl#231](https://github.com/vertical-cloud-lab/byu-vcl/issues/231#issuecomment-6129319404));
  a PicoScope 4824A for acoustic emission on the desktop LPBF machine. HX711 and DRV8825 boards were rejected.
- **Not yet.** An oscilloscope, and analog front ends designed rather than bought as modules.

### 6. 3D printing (and NC machining)

2002: the Media Lab's 3D printer and the Roland Modela.

- **Used.** The lab's strongest unit. A Bambu Lab H2D (AMS 2 Pro, two nozzles, PLA with TPU) and two A1 minis, with
  Bambu Studio's GUI and command line and an approval-gated `@claude-print` workflow
  ([byu-vcl#280](https://github.com/vertical-cloud-lab/byu-vcl/pull/280)). The lab patched a Bambu Studio CLI crash on
  two-material prints and sent the fix upstream as bambulab/BambuStudio#10912
  ([BambuStudio#2](https://github.com/vertical-cloud-lab/BambuStudio/pull/2)). PrusaSlicer's CLI. Formlabs SLA in
  Clear resin at the BYU Prototyping Lab for a 384-well plate and an electrochemistry cell
  ([byu-vcl#98](https://github.com/vertical-cloud-lab/byu-vcl/pull/98)). Metal through collaborators: AlSi10Mg tensile
  bars on the University of Utah's Aconity MIDI
  ([digital-alloy-lab#169](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/169)) and copper DED at the
  Colorado School of Mines ([digital-alloy-lab#213](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/213)).
- **Considered.** A single-track pilot on BYU's Concept Laser M2
  ([digital-alloy-lab#243](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/243)); a lab-built desktop LPBF
  machine, designed and simulated at $25–50k ([digital-alloy-lab#266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266));
  a metal printer survey, InssTek DED, a Bambu A2L and Ultem
  ([byu-vcl#62](https://github.com/vertical-cloud-lab/byu-vcl/pull/62)).

### 7. PCB design and fabrication

2002: Protel 99, boards milled on the Modela.

- **Used.** One board so far, for the powder doser. An AI pipeline (netlist, generated KiCad, Quilter auto-placement and
  routing, a JLCPCB 4-layer stackup) produced the candidates; a student then laid the board out again by hand in EasyEDA,
  because the generated files were hard to edit
  ([powder-doser#76](https://github.com/vertical-cloud-lab/powder-doser/pull/76#issuecomment-5037859011)). That board
  was ordered in July 2026 and worked on 2026-08-07
  ([photo and notes](https://github.com/vertical-cloud-lab/powder-doser/pull/76#issuecomment-5219697229)); its V2 is
  the current board. PCBSchemaGen (LLM to SKiDL to KiCad 9 schematics) passed 17 of 17 tasks
  ([PCBSchemaGen#2](https://github.com/vertical-cloud-lab/PCBSchemaGen/pull/2)) and drew the doser bench rig.
  Perfboard and hand soldering for the stirrer's junction board
  ([byu-vcl#269](https://github.com/vertical-cloud-lab/byu-vcl/pull/269#issuecomment-6277472855)).
- **Considered.** Milling boards at ECEn's Experiential Learning Center (ELC, CB 416), which charges by area and plates
  through-holes only on request ([powder-doser#76](https://github.com/vertical-cloud-lab/powder-doser/pull/76#issuecomment-4929789218));
  DeepPCB, Flux.ai and CELUS; a reflow oven on a vertical lab tray; MYSTAT's KiCad boards from PCBWay.
- **Not yet.** Milling or etching a board ourselves, and surface-mount assembly.

### 8. Forming and joining (molding, casting, welding)

2002: brazing and soldering, injection molding, casting.

- **Used.** PDMS (Sylgard 184) cast into 3D-printed vial caps
  ([byu-vcl#174](https://github.com/vertical-cloud-lab/byu-vcl/pull/174#issuecomment-5273961075)). Metal melting: the
  AMAZEMET rePowder ultrasonic atomizer, installed in CB 154 on 2026-09-17, ten runs so far
  ([digital-alloy-lab#286](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/286)), and the custom induction
  furnace (CEIA 6 kW RF generator, custom water-cooled coil)
  ([bill of materials](https://github.com/vertical-cloud-lab/custom-induction-furnace/blob/7b43a1c/paper/supplementary/bill-of-materials.md)).
  A Bakelite hot-mount press ([caliber#20](https://github.com/vertical-cloud-lab/caliber/pull/20)). Joining: heat-set
  inserts, press fits, graphite cement and Torr-Seal, co-printed PLA–TPU joints
  ([tensegrity-optimization#39](https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/39)).
- **Considered.** Sand casting larger aluminum cups
  ([byu-vcl#277](https://github.com/vertical-cloud-lab/byu-vcl/pull/277#issuecomment-6534625258)); used aluminum-casting
  equipment at auction, passed over ([byu-vcl#52](https://github.com/vertical-cloud-lab/byu-vcl/issues/52#issuecomment-4224545891));
  an arc melter at the University of Utah ([digital-alloy-lab#153](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/153));
  a vacuum powder press; TIG welding; castable ceramic crucibles.
- **Not yet.** Injection molding, vacuum forming, brazing, and the mold-making loop the course teaches today (machine a
  wax mold, cast silicone, cast urethane or plaster).

### 9. Sensors, actuators and displays

- **Used.** An AS7341 spectral sensor on a Pico W over MQTT
  ([byu-vcl#197](https://github.com/vertical-cloud-lab/byu-vcl/issues/197)); an AirGradient ONE air monitor in the
  powder enclosure ([digital-alloy-lab#188](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/188)); an
  A&D HR-100A 0.1 mg balance over RS-232, a NEMA 11 stepper, servos, a solenoid tapper, a vibration motor and a linear
  actuator on the doser ([powder-doser#160](https://github.com/vertical-cloud-lab/powder-doser/issues/160#issuecomment-7018452935));
  a pyrometer and mass flow controller on the furnace (thermocouples were dropped because the RF field corrupts them);
  a Hall sensor on the stirrer and an IR break-beam on the capper; Pi HQ and Camera Module 3 cameras; the PiPER's
  gripper and an SO-101 leader arm ([robot-arms#10](https://github.com/vertical-cloud-lab/robot-arms/pull/10)); a drop
  tower with accelerometers and 960 fps video for tensegrity
  ([tensegrity-optimization#28](https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/28)).
- **Considered.** A pH probe, a plate reader, a load cell, RFID tags, a laser Doppler vibrometer, a high-speed camera.

### 10. 3D input

- **Used.** Nothing that captures geometry. The nearest are camera calibration with AprilTags and ChArUco boards
  ([robot-arms#83](https://github.com/vertical-cloud-lab/robot-arms/pull/83#issuecomment-7399401519)) and SEM, EDS and
  EBSD ([caliber#8](https://github.com/vertical-cloud-lab/caliber/pull/8#issuecomment-5095444300)).
- **Considered, and arriving.** A Bambu Lab S1 3D scanner: $1,699, a pre-order on an ME order since 2026-11-26
  ([byu-vcl#285](https://github.com/vertical-cloud-lab/byu-vcl/issues/285#issuecomment-7201652805)); Sterling expects a
  scanner in January ([byu-vcl#441](https://github.com/vertical-cloud-lab/byu-vcl/pull/441#issuecomment-7277590163)).
  Depth cameras (RealSense D405, Orbbec Gemini 305, OAK-D) for the arm
  ([byu-vcl#374](https://github.com/vertical-cloud-lab/byu-vcl/pull/374)).

### 11. Wired and wireless communications

- **Used.** USB serial and UART, I2C, RS-232 (the balance), CAN at 1 Mbit/s (the PiPER); MQTT on HiveMQ Cloud between
  the sensor, the OT-2 and the Hugging Face Space ([byu-vcl#194](https://github.com/vertical-cloud-lab/byu-vcl/pull/194));
  Wi-Fi; Tailscale SSH from CI runners to the Pis; RTMP livestreams to YouTube, kept up by an AWS Lambda at about 96.7%
  uptime ([`streamingLambda/uptime`](https://github.com/vertical-cloud-lab/streamingLambda/blob/876cf33/uptime/README.md));
  the OT-2's HTTP API over direct Ethernet; Bambu printers over LAN MQTT and FTPS; Remote Desktop to the potentiostat
  PC.
- **Considered.** RS-485/Modbus control of the atomizer
  ([digital-alloy-lab#151](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/151#issuecomment-6353384551)).
- **Not yet.** BLE, LoRa and mesh networks.

### 12. Projects: the "machine that makes a machine"

The 2002 class asked for "a mockup of your machine-that-makes-a-machine". The lab's systems: the CubXL gantry under
CubOS (pipette, capper and stirrer protocols, with the stir module offered upstream:
[CubOS#1](https://github.com/vertical-cloud-lab/CubOS/pull/1)); the OT-2; the powder doser, built for under $200 plus
the balance and run by Claude from GitHub comments; the PiPER arm cell, which swaps doser augers and clears A1 mini
prints ([robot-arms#83](https://github.com/vertical-cloud-lab/robot-arms/pull/83)); the tensegrity print, drop test
and optimize loop; the atomizer and the induction furnace. Considered: the vertical lab with lift modules and UR arms
on MiR bases ([byu-vcl#318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318)), the autonomous CNT growth
instrument ([autonomous-cnt-growth#32](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/32)), and an
arm that builds dosers.

## 4. Simulation

The 2002 class had one simulation exercise: extra credit to find a machined part's fundamental mode in ANSYS. The lab
uses open-source tools for the same jobs, and many more:

| Kind | Used | Evidence |
| --- | --- | --- |
| FEA | CalculiX (with gmsh, scikit-fem): a PETG spring finger at 35 MPa peak against about 50 MPa yield; desktop LPBF parts; doser carousel parts; tensegrity contact and G-code-driven thermal FEA | [byu-vcl#60](https://github.com/vertical-cloud-lab/byu-vcl/pull/60), [digital-alloy-lab#266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-6960913764) |
| CFD | OpenFOAM v2506 with laserbeamFoam, 7 keyhole runs; gas flow in the desktop LPBF design | [digital-alloy-lab#249](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/249#issuecomment-7116534814) |
| DEM | LIGGGHTS twin of the doser auger, 105 mg/rev against 105 ± 11 measured, with no calibration; powder spreading | [powder-doser#180](https://github.com/vertical-cloud-lab/powder-doser/pull/180) |
| Melt pool, alloys | Eagar–Tsai sweeps; Thermo-Calc (TC-Python) smoke-tested on BYU's supercomputer, where batch jobs still hang; pycalphad and Scheil | [digital-alloy-lab#235](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/235#issuecomment-6648096683), [digital-alloy-lab#4](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/4) |
| Chemistry, microscopy | PHREEQC (Pitzer) to design the precipitation plate; NIST DTSA-II Monte Carlo and EMsoft for SEM, EDS and EBSD | [`phreeqc_si_comparison.py`](https://github.com/vertical-cloud-lab/digital-wetlab/blob/11c943f/preliminary_results/phreeqc_si_comparison.py), [caliber#28](https://github.com/vertical-cloud-lab/caliber/pull/28) |
| Physics, robots | MuJoCo (stirrer interference, doser carousel, the PiPER twin, the desktop LPBF machine); six engines on tensegrity (MuJoCo, PyBullet, PyChrono, Newton, DiffPD, PolyFEM+IPC) | [robot-arms#97](https://github.com/vertical-cloud-lab/robot-arms/pull/97), [tensegrity-optimization#33](https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/33) |
| Circuits | ngspice-42 on LaMAGIC's generated power converters | [LaMAGIC#2](https://github.com/vertical-cloud-lab/LaMAGIC/pull/2#issuecomment-4654306274) |
| Protocols, lab | `opentrons_simulate`, CubOS mock runs, a host-compiled firmware sim, a SimPy model of the machining cell, a digital twin of the lab | [byu-vcl#393](https://github.com/vertical-cloud-lab/byu-vcl/pull/393) |
| Optimization | Ax and BoTorch (SAASBO through Honegumi) on the doser, tensegrity and SEM settings; cost-aware BO (pKGFN) reproduced in 210 runs | [powder-doser#166](https://github.com/vertical-cloud-lab/powder-doser/pull/166), [partial_kgfn#2](https://github.com/vertical-cloud-lab/partial_kgfn/pull/2#issuecomment-4407015991) |
| Rendering | Unreal Engine 5.8.4, 11 LPBF scenes on an L40S on BYU's supercomputer; Blender | [byu-vcl#553](https://github.com/vertical-cloud-lab/byu-vcl/pull/553) |

Considered but not run: ReaxFF and LAMMPS for CNT growth, ROS 2 with MoveIt and Gazebo, and Isaac Sim and other
GPU-only engines (set aside for lack of a GPU). No commercial FEA or CFD (ANSYS, Abaqus, COMSOL) appears anywhere.
The 2002 extra credit is a short CalculiX job (a `*FREQUENCY` step) with what we already have.

Frameworks that couple several of these tools together (preCICE, which the lab has already used twice, and others)
are compared in [`multiphysics/README.md`](multiphysics/README.md).

## 5. Gaps against the course

What the course teaches that the lab has not done yet, with what's already within reach:

1. **Computer-controlled cutting.** No laser, vinyl or waterjet cut anywhere. The HBLL makerspace laser
   (24 × 18 in bed) and the CTB 108 waterjet are on campus. If we start, the 2002 tutorial's rules still apply: no
   PVC or other chlorinated plastics, never leave a cut unattended.
2. **3D scanning.** Nothing yet; the Bambu S1 on order closes this in January.
3. **Making PCBs, not just ordering them.** One board designed and ordered (the doser). Nobody has milled a board;
   the ECEn ELC does it on campus.
4. **Molding and casting** as the course teaches it today: only PDMS into printed caps. Sand casting was considered.
5. **CNC milling or routing of our own parts.** Manual lathe work only; the Carvera and the Haas lathe cell are
   designs.
6. **FPGAs, BLE, LoRa, mesh networking.** None.
7. **Bench instrumentation.** No oscilloscope.

Where the lab is ahead of the 2002 course: 3D printing (polymer and, through collaborators, metal), simulation,
remote and agent-driven operation of the machines, and whole self-driving systems. Those match units HTMAA added
later: machine design, system integration, and interface and application programming, where the 2026 class now lists
AI coding agents.
