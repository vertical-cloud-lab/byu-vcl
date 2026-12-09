# Inventory slice: mechatronics (powder-doser, robot-arms, tensegrity-optimization)

> Compiled on 2026-12-09 for [issue 554](https://github.com/vertical-cloud-lab/byu-vcl/issues/554) by agents reading exports of every issue, PR and comment plus the default-branch files; links were checked against those exports, and a sample was re-checked by hand. Category keys follow the 2002 course units (see [the README](../README.md)). Treat it as a starting index, not a ledger: a row is only as good as its link.

Sources: issue/PR/comment dumps in issue, PR and comment exports (read 2026-12-09) and clones at
powder-doser `7f39581`, robot-arms `83e343a`, tensegrity-optimization `38e1641`.
Status: `used` = built/bought/ran/printed/flashed; `considered` = proposed, quoted, evaluated or planned;
`rejected` = considered, then dropped.

## powder-doser

Open-source auger powder doser (printed auger = reservoir + screw) on an analytical balance, driven by
a Pico W + Pi Zero 2 W and dosed by Claude from GitHub comments; 13 powders tested; multi-doser in CAD.

| category | item (tool/machine/software/sim) | status | evidence | note |
|---|---|---|---|---|
| design-tools | Onshape (lab account, REST API, team part studios) | used | https://github.com/vertical-cloud-lab/powder-doser/pull/181#issuecomment-6376552823 ; https://github.com/vertical-cloud-lab/powder-doser/issues/160#issuecomment-7018452935 | Team CAD since Oct 2026; API reads of 72 lab documents; Ethan's assembly drives renders. |
| design-tools | Onshape FeatureScript (`fsgen`, native feature trees) | used | https://github.com/vertical-cloud-lab/powder-doser/pull/178 ; https://github.com/vertical-cloud-lab/powder-doser/pull/170#issuecomment-6612576245 | Servos-above baseplate generated as native Onshape tree; API vs direct REST compared. |
| design-tools | Autodesk Fusion 360 | used | https://github.com/vertical-cloud-lab/powder-doser/pull/97#issuecomment-7245422280 | Sam's and Will's parts for the 13-powder campaign (Aug–Sep 2026). |
| design-tools | Fusion 360 agent mode | considered | https://github.com/vertical-cloud-lab/powder-doser/issues/171 | Raised as an AI-CAD option. |
| design-tools | CadQuery (OCCT) parametric pipeline + DFM checks | used | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/cad/README.md ; https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/cad/excavator.py | Script-first CAD, STEP/STL build, FDM printability checks; whole-doser assemblies (PRs 107, 112). |
| design-tools | OpenSCAD | used | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/cad/auger/archimedes-auger.scad ; https://github.com/vertical-cloud-lab/powder-doser/pull/16 | First Archimedes auger (hackathon, Apr 2026, Claude Code). |
| design-tools | build123d | considered | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/cad/README.md | Named co-equal alternative to CadQuery. |
| design-tools | Rhino/Grasshopper/Rhino Compute, nTop | rejected | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/cad/README.md ; https://github.com/vertical-cloud-lab/powder-doser/pull/7 | Not Linux-headless (Rhino) or paid quote-only license (nTop); CI sandbox evaluation. |
| design-tools | Zoo (zoo.dev) Text-to-CAD API + Zoo Design Studio | used | https://github.com/vertical-cloud-lab/powder-doser/pull/110 ; https://github.com/vertical-cloud-lab/powder-doser/pull/93 ; https://github.com/vertical-cloud-lab/powder-doser/pull/176 | AI-CAD comparison (Apr–Jul 2026); text-to-cad recreation of the doser. |
| design-tools | CADSmith (multi-agent text-to-CadQuery, org repo) | used | https://github.com/vertical-cloud-lab/powder-doser/pull/59 ; https://github.com/vertical-cloud-lab/powder-doser/pull/209 | Mounting plate/baseplate and whole-doser prompt (May–Jun 2026). |
| design-tools | AdamCAD, CADScribe | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/7#issuecomment-5081324280 | Evaluated on paper as generative-CAD tools. |
| design-tools | OCP CAD Viewer (VS Code) | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/70 | Assessed for CadQuery viewing. |
| design-tools | PyVista/VTK off-screen rendering; OVITO | used | https://github.com/vertical-cloud-lab/powder-doser/pull/190 ; https://github.com/vertical-cloud-lab/powder-doser/pull/180 | Animated powder-test walkthroughs (Mesa/Xvfb, no GPU); DEM cut-away renders. |
| design-tools | Blender | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/35#issuecomment-4442649138 | Turntable animation deferred; never adopted. |
| design-tools | STEP/STL/3MF conversion scripts | used | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/cad/auger/stl_to_step.py ; https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/cad/auger/stl_to_3mf.py | Interchange between CAD, slicers and Onshape. |
| cutting | Laser cutting (armature tabs, yoke arms, stands) | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/185#issuecomment-6271740887 ; https://github.com/vertical-cloud-lab/powder-doser/pull/176#issuecomment-6152655733 | DXFs drawn for carousel shop work; stands "printed or laser cut"; carousel not built. |
| cutting | Waterjet (14 ga steel plates) | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/185#issuecomment-6452043264 | BoM note: tap holes drilled, not waterjet cut; carousel design only. |
| microcontrollers | Raspberry Pi Pico W (RP2040) + MicroPython firmware | used | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/hardware/test-module/firmware/main.py ; https://github.com/vertical-cloud-lab/powder-doser/pull/61 | Serial REPL drives stepper, servos, solenoid, haptic motor; VS Code MicroPico. |
| microcontrollers | Raspberry Pi Pico 2 WH | used | https://github.com/vertical-cloud-lab/powder-doser/pull/181#issuecomment-6956360490 | Controller for the 25 repeat dosers being built. |
| microcontrollers | Raspberry Pi Zero 2 W (dose runner) | used | https://github.com/vertical-cloud-lab/powder-doser/issues/160#issuecomment-7018452935 ; https://github.com/vertical-cloud-lab/powder-doser/issues/226#issuecomment-7530426904 | Runs each dose, logs to MongoDB; on tailnet. |
| microcontrollers | mpremote (run firmware from RAM) | used | https://github.com/vertical-cloud-lab/powder-doser/pull/131#issuecomment-7022890707 | Campaign scripts run on the Pico without touching its filesystem. |
| microcontrollers | CircuitPython | rejected | https://github.com/vertical-cloud-lab/powder-doser/pull/61#issuecomment-4578172911 | Firmware switched to MicroPython (May 2026). |
| microcontrollers | Pi Zero 2 W GPIO + Adafruit Perma-Proto Bonnet as controller | rejected | https://github.com/vertical-cloud-lab/powder-doser/pull/115 | Superseded by Pico W over USB serial for the bench module. |
| microcontrollers | Per-module RP2040 satellites (PIO step trains, USB-CDC or CAN) | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/45 | Multi-channel architecture brainstorm. |
| machining | Genmitsu 3018-PROVer V2 (GRBL CNC) as dosing gantry; FreeCAD Path/Kiri:Moto/CAMotics | considered | https://github.com/vertical-cloud-lab/powder-doser/issues/3 ; https://github.com/vertical-cloud-lab/powder-doser/pull/2 | Original "excavator" scoop concept on the CNC gantry; dropped for auger doser. |
| machining | Hand tap/drill post-processing of prints; facing steel pinion hub | considered | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/cad/auger/slices/README.md ; https://github.com/vertical-cloud-lab/powder-doser/pull/185#issuecomment-6271740887 | M3 hand tap, 2.5 mm drill; carousel shop work (unbuilt). |
| circuits | Pololu Tic T500 stepper controller (TTL serial) | used | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/hardware/test-module/firmware/main.py ; https://github.com/vertical-cloud-lab/powder-doser/issues/204#issuecomment-7300187610 | Drives NEMA 11 auger motor; reports no current/load. |
| circuits | Pololu DRV8825 carrier | rejected | https://github.com/vertical-cloud-lab/powder-doser/pull/115 | Replaced by Tic T500 (supersession log). |
| circuits | Adafruit DRV8871 H-bridge (solenoid) + Adafruit DRV2605L haptic driver (ERM) | used | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/hardware/kicad/README.md ; https://github.com/vertical-cloud-lab/powder-doser/issues/172#issuecomment-5972185279 | On the fabricated board; drives 12 V tapper and vibration motor. |
| circuits | Pololu D24V22F5 5 V buck + Pololu 9 W shunt regulator, 12 V barrel-jack supply | used | https://github.com/vertical-cloud-lab/powder-doser/pull/181#issuecomment-7319338454 ; https://github.com/vertical-cloud-lab/powder-doser/issues/172#issuecomment-5972185279 | Rails 12 V / 5 V / 3.3 V; shunt absorbs stepper regen. |
| circuits | Multimeter bench debugging | used | https://github.com/vertical-cloud-lab/powder-doser/issues/138#issuecomment-5134871005 | Solenoid/stepper current fault diagnosis (Jul 2026). |
| circuits | HX711 load-cell amplifier | rejected | https://github.com/vertical-cloud-lab/powder-doser/pull/97 | Replaced by A&D balance feedback. |
| circuits | TMC2209 drivers; battery power for 12 V/5 A | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/45 ; https://github.com/vertical-cloud-lab/powder-doser/pull/86 | Satellite design; conference battery options. |
| printing-3d | Bambu Lab H2D | used | https://github.com/vertical-cloud-lab/powder-doser/pull/200#issuecomment-7320112906 ; https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/cad/auger/slices/archimedes-auger.H2D.gcode | Augers, mounting plates; remote prints via `@claude-print`. |
| printing-3d | Bambu Lab A1 mini ("Thumbelina") | used | https://github.com/vertical-cloud-lab/powder-doser/pull/200#issuecomment-7320112906 | Mounting plate in black PLA, 1 Dec 2026. |
| printing-3d | Bambu Studio (GUI + CLI) | used | https://github.com/vertical-cloud-lab/powder-doser/pull/185#issuecomment-6452043264 ; https://github.com/vertical-cloud-lab/powder-doser/pull/183 | Every printed part sliced; approval-gated print workflow. |
| printing-3d | PrusaSlicer CLI | used | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/cad/auger/slices/README.md | Early committed H2D auger G-code (7.5 h, ~92 g PLA). |
| printing-3d | CuraEngine, OrcaSlicer CLI | considered | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/cad/auger/slice_cura.sh ; https://github.com/vertical-cloud-lab/powder-doser/pull/29#issuecomment-4434975514 | Parity slicer script; Orca as CI manufacturability gate. |
| printing-3d | Clear resin / SLA augers and vessel | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/209#issuecomment-6811183263 | Future work to watch flights fill. |
| pcb | KiCad 7 schematic (actuator stack), KiCad 9 | used | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/hardware/kicad/README.md | Net-label schematic exported with kicad-cli. |
| pcb | AI-generated KiCad board (netlist → generated KiCad → Quilter auto-place/route, JLCPCB 4-layer stackup) | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/76#issuecomment-4988472672 ; https://github.com/vertical-cloud-lab/powder-doser/pull/76#issuecomment-5037859011 | Six Quilter candidates per run; a student re-drew the board by hand in EasyEDA because these were hard to edit. A Claude comment (5221574159) credited the working board to candidate 2, but the students' own comments say the ordered board was theirs. |
| pcb | EasyEDA (student-drawn PCB1/V2 Gerbers), ordered on ME order 13125 (2026-07-28), working 2026-08-07 | used | https://github.com/vertical-cloud-lab/powder-doser/pull/76#issuecomment-5221796546 ; https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/hardware/PCBs/POWDER_DOSER_V2.zip | 2-layer 101.6 x 76.2 mm; 4 V2 boards on hand, 21 short. |
| pcb | JLCPCB fabrication | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/181#issuecomment-6376552823 ; https://github.com/vertical-cloud-lab/powder-doser/pull/76#issuecomment-4993285908 | Ordering kit and instant-quote route documented for repeat boards. |
| pcb | DeepPCB API, Flux.ai | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/76#issuecomment-4654432616 ; https://github.com/vertical-cloud-lab/powder-doser/pull/83 | API probes only (dummy keys). |
| pcb | Soldering through-hole headers/modules | used | https://github.com/vertical-cloud-lab/powder-doser/pull/181#issuecomment-7319338454 | Socketed plug-in modules on the board. |
| pcb | Eagle / Fritzing (vendor files only) | considered | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/hardware/vendor-files/README.md | Adafruit .brd/.sch kept as reference; no design work in them. |
| forming-joining | M3/M2.5 screws, M3 locknuts | used | https://github.com/vertical-cloud-lab/powder-doser/pull/181#issuecomment-6956360490 | Per-doser fastener kit. |
| forming-joining | Heat-set inserts, M5 thumb screws | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/185#issuecomment-6216129591 ; https://github.com/vertical-cloud-lab/powder-doser/issues/204#issuecomment-7053215122 | Carousel module hinges, tri-auger shelf (CAD). |
| sensors-actuators | A&D HR-100A analytical balance (0.1 mg, RS-232) | used | https://github.com/vertical-cloud-lab/powder-doser/pull/100 ; https://github.com/vertical-cloud-lab/powder-doser/pull/97 | Closed-loop gravimetric feedback. |
| sensors-actuators | StepperOnline 11HS18-0674S NEMA 11 stepper | used | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/hardware/vendor-files/stepperonline-11hs18-0674s/SPECS.md ; https://github.com/vertical-cloud-lab/powder-doser/issues/160#issuecomment-7018452935 | Turns auger via 20:44 gears, up to ~109 rpm. |
| sensors-actuators | Hobby servos (Adafruit 1142 metal-gear; MG996R in CAD) | used | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/hardware/vendor-files/adafruit-1142-metal-gear-servo/SPECS.md ; https://github.com/vertical-cloud-lab/powder-doser/pull/66 | Two servos tilt the auger through 2:1 gears. |
| sensors-actuators | Adafruit 412 (JF-0530B) 12 V solenoid tapper; ERM vibration motor | used | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/hardware/vibration-motor-and-solenoid.md ; https://github.com/vertical-cloud-lab/powder-doser/issues/142 | Taps/vibrates tube to break arches. |
| sensors-actuators | Actuonix P16 linear actuator | used | https://github.com/vertical-cloud-lab/powder-doser/issues/204#issuecomment-6838113787 ; https://github.com/vertical-cloud-lab/powder-doser/issues/202 | Bought; tilts multi-auger plates (50 N, RC pulses via pigpio). |
| sensors-actuators | Raspberry Pi camera (picam-d1pr) over balance | used | https://github.com/vertical-cloud-lab/powder-doser/issues/125 ; https://github.com/vertical-cloud-lab/powder-doser/issues/226#issuecomment-7348548467 | Livestream of doses. |
| sensors-actuators | RFID (RC522/PN532) auger tags; AprilTags | considered | https://github.com/vertical-cloud-lab/powder-doser/issues/133#issuecomment-5074633995 | Auger identification for multi-doser. |
| sensors-actuators | 100 g load cell for auger torque; Arducam IMX477 macro PSD camera | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/205#issuecomment-7236597040 ; https://github.com/vertical-cloud-lab/powder-doser/pull/205#issuecomment-7236594925 | In-house powder-property tests on the doser. |
| sensors-actuators | Granite isolation paver + Shore OO pads for balance | considered | https://github.com/vertical-cloud-lab/powder-doser/issues/146 ; https://github.com/vertical-cloud-lab/powder-doser/pull/147#issuecomment-5360646120 | Purchase requested against fume-hood drift. |
| comms | USB serial REPL Pi Zero to Pico; UART (Tic), I2C (DRV2605L), PWM | used | https://github.com/vertical-cloud-lab/powder-doser/issues/164#issuecomment-5781960524 ; https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/hardware/test-module/firmware/main.py | One dose per request over the Pico REPL. |
| comms | RS-232 to balance (Waveshare Pico-2CH-RS232, MAX3232) | used | https://github.com/vertical-cloud-lab/powder-doser/pull/97 ; https://github.com/vertical-cloud-lab/powder-doser/pull/115 | Streams HR-100A readings. |
| comms | MongoDB Atlas (`powder_doser` ledger) | used | https://github.com/vertical-cloud-lab/powder-doser/issues/160#issuecomment-7018452935 | Every dose and campaign logged. |
| comms | Tailscale SSH to doser Pi | used | https://github.com/vertical-cloud-lab/powder-doser/issues/127 ; https://github.com/vertical-cloud-lab/powder-doser/issues/128#issuecomment-6094331731 | Remote dosing from CI sessions. |
| comms | YouTube livestream of the doser | used | https://github.com/vertical-cloud-lab/powder-doser/issues/226#issuecomment-7530426904 | "powder doser stream picam-d1pr". |
| comms | Bambu printer LAN MQTT/FTPS (read-only) | used | https://github.com/vertical-cloud-lab/powder-doser/pull/200#issuecomment-6596401552 ; https://github.com/vertical-cloud-lab/powder-doser/pull/180#issuecomment-6104566896 | Printer status and print-file reads via doser Pi. |
| simulation | LIGGGHTS DEM digital twin of the auger | used | https://github.com/vertical-cloud-lab/powder-doser/pull/180 | 29k salt grains, no fitting, matched mg/rev at 4 tilts. |
| simulation | Custom numba DEM | used | https://github.com/vertical-cloud-lab/powder-doser/pull/176 | 0.8–1.0 mm spheres in recreated auger. |
| simulation | PyChrono, DEM-Engine, Isaac Sim 6.1, MATTERIX, Warp/Newton | rejected | https://github.com/vertical-cloud-lab/powder-doser/pull/180#issuecomment-6099597902 | Tried on CPU runner; powder models need an NVIDIA GPU. |
| simulation | Yade, MercuryDPM, MFiX, Altair EDEM, Rocky | considered | https://github.com/vertical-cloud-lab/powder-doser/issues/158#issuecomment-6088772879 | Engine survey (cohesion, tribocharging). |
| simulation | MuJoCo + PyBullet mechanism dynamics | used | https://github.com/vertical-cloud-lab/powder-doser/pull/185#issuecomment-7212924846 ; https://github.com/vertical-cloud-lab/powder-doser/pull/185#issuecomment-6271740887 | Chain-carousel indexing, sprocket teeth, actuator forces. |
| simulation | CalculiX FEA (+ gmsh, scikit-fem) | used | https://github.com/vertical-cloud-lab/powder-doser/pull/188 ; https://github.com/vertical-cloud-lab/powder-doser/pull/205#issuecomment-7236594925 | Every carousel part; predictions only. |
| simulation | CFD of weighing chamber | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/185#issuecomment-6957703919 | Listed as not done. |
| simulation | Ax (SAASBO + qNEHVI, BoTorch) via Honegumi | used | https://github.com/vertical-cloud-lab/powder-doser/pull/166 ; https://github.com/vertical-cloud-lab/powder-doser/issues/164#issuecomment-5781960524 | 8 controller settings; 0.5 g salt in 78 s, 1.8 mg error. |
| simulation | Controller benchmark sims (Kalman-filtered PI trickle) | used | https://github.com/vertical-cloud-lab/powder-doser/pull/124#issuecomment-5081112987 | 2,160 simulated doses. |
| simulation | State-space model of the doser | considered | https://github.com/vertical-cloud-lab/powder-doser/issues/140 | Proposed control model. |
| systems | Single-channel auger powder doser | used | https://github.com/vertical-cloud-lab/powder-doser/blob/7f39581/README.md | Under $200 + balance; 7 of 13 powders within ±5% at 1 g. |
| systems | Agent-driven dosing (Claude from GitHub comments) | used | https://github.com/vertical-cloud-lab/powder-doser/pull/166 | 8 g Al 4047 atomizer charge dosed by Claude. |
| systems | Multi-doser chain carousel / tri-auger | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/185 ; https://github.com/vertical-cloud-lab/powder-doser/pull/229 | CAD, FEA, MuJoCo only; 15+ reservoirs target. |
| systems | 25 repeat dosers | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/181 | Inventory and build plan; in progress. |
| systems | Ultrasonic atomizer feedstock; L-PBF downstream | used | https://github.com/vertical-cloud-lab/powder-doser/issues/186 | AlSi10Mg and Al 4047 8 g charges. |
| systems | Glovebox dosing trial (University of Utah) | used | https://github.com/vertical-cloud-lab/powder-doser/issues/117 | One qualitative trial, Jul 2026. |
| systems | Mettler Toledo Quantos/Chronect XPR, Chemspeed, MTI AM-PD6/PD16/PF-A, Labman MultiDose | considered | https://github.com/vertical-cloud-lab/powder-doser/pull/33 ; https://github.com/vertical-cloud-lab/powder-doser/issues/32 | Commercial quotes and benchmarks. |

## robot-arms

AgileX PiPER 6-DOF arm cell (wrist and fixed cameras on Pi 5s), teleop from an SO-101 leader, MuJoCo
twin, tending an A1 mini and the powder doser.

| category | item (tool/machine/software/sim) | status | evidence | note |
|---|---|---|---|---|
| design-tools | Onshape (PiPER camera mount, auger-swap models) | used | https://github.com/vertical-cloud-lab/robot-arms/blob/83e343a/CLAUDE.md ; https://github.com/vertical-cloud-lab/robot-arms/pull/44 | Mount lives in vcl-shared > 6DOF Robot Arm. |
| design-tools | CadQuery (doser plate redesign, auger box) | used | https://github.com/vertical-cloud-lab/robot-arms/pull/95#issuecomment-7367922876 ; https://github.com/vertical-cloud-lab/robot-arms/pull/83#issuecomment-7282773728 | Modeled from doser STEP; checked against motor and auger. |
| design-tools | AgileX PiPER vendor STEP | used | https://github.com/vertical-cloud-lab/robot-arms/blob/83e343a/CAD/PIPER.STEP | Arm geometry for mounts and cell layout. |
| microcontrollers | Raspberry Pi 5 (arm Pi + two camera Pis) | used | https://github.com/vertical-cloud-lab/robot-arms/blob/83e343a/CLAUDE.md ; https://github.com/vertical-cloud-lab/robot-arms/pull/34 | piper_sdk venv, rpicam, GPIO17 relay control. |
| machining | Tormach Passive Probe 50355 | considered | https://github.com/vertical-cloud-lab/robot-arms/issues/24#issuecomment-6173269353 | Catch arm drift (0.015 mm repeatability). |
| circuits | Digital Loggers IoT Relay II on Pi GPIO17 | used | https://github.com/vertical-cloud-lab/robot-arms/blob/83e343a/PiPER%20Sandbox%20Scripts/Arm%20Control/arm_power.py ; https://github.com/vertical-cloud-lab/robot-arms/pull/60 | Switches PiPER power; never cuts with arm up. |
| circuits | E-stop | used | https://github.com/vertical-cloud-lab/robot-arms/issues/18 | Procured; someone at E-stop during runs. |
| circuits | Joint-current limits / collision levels analysis | used | https://github.com/vertical-cloud-lab/robot-arms/pull/23#issuecomment-7237213210 | Safety drafts; per-joint current from piper_sdk. |
| printing-3d | Bambu Lab A1 mini + H2D | used | https://github.com/vertical-cloud-lab/robot-arms/issues/45 ; https://github.com/vertical-cloud-lab/robot-arms/issues/55 ; https://github.com/vertical-cloud-lab/robot-arms/pull/97 | Camera pod, PVC clamps, gripper sleeves, auger box. |
| printing-3d | Bambu Studio slicing; FE of as-printed part | used | https://github.com/vertical-cloud-lab/robot-arms/pull/95#issuecomment-7372828616 | Slice-informed infill stiffness of PETG leg. |
| forming-joining | Heat-set inserts (station concept) | considered | https://github.com/vertical-cloud-lab/robot-arms/pull/95#issuecomment-7372828616 | Heat-set safety noted for fixtures. |
| sensors-actuators | AgileX PiPER gripper | used | https://github.com/vertical-cloud-lab/robot-arms/pull/83#issuecomment-7400507142 | Auger swap, print removal (J4 2 A limit). |
| sensors-actuators | Raspberry Pi HQ Camera + Camera Module 3 Wide (wrist pod, front cam) | used | https://github.com/vertical-cloud-lab/robot-arms/pull/10 ; https://github.com/vertical-cloud-lab/robot-arms/issues/98 | Printed wrist pod with Pi 5 on link6. |
| sensors-actuators | Arducam varifocal C-mount lens | considered | https://github.com/vertical-cloud-lab/robot-arms/pull/10#issuecomment-6140001145 | 4–12 mm suggested for finger tags. |
| sensors-actuators | SO-101 leader arm (6 Feetech STS3215 servos) | used | https://github.com/vertical-cloud-lab/robot-arms/blob/83e343a/PiPER%20Sandbox%20Scripts/Teleoperation/teleop.py ; https://github.com/vertical-cloud-lab/robot-arms/pull/73 | Teleop of the PiPER. |
| 3d-input | AprilTags + ChArUco-card hand-eye calibration (OpenCV) | used | https://github.com/vertical-cloud-lab/robot-arms/pull/83#issuecomment-7399401519 ; https://github.com/vertical-cloud-lab/robot-arms/pull/77 | Camera pose; 2.4 px fit; tag cubes. |
| 3d-input | Depth cameras: RealSense D405, Orbbec Gemini 305, OAK-D | considered | https://github.com/vertical-cloud-lab/robot-arms/issues/3#issuecomment-6089391861 ; https://github.com/vertical-cloud-lab/robot-arms/issues/5#issuecomment-6089392622 | Honorable mentions; monocular tags chosen. |
| comms | CAN bus (can0, 1 Mbit/s) via piper_sdk | used | https://github.com/vertical-cloud-lab/robot-arms/blob/83e343a/CLAUDE.md ; https://github.com/vertical-cloud-lab/robot-arms/pull/83#issuecomment-7397413816 | can0 brought up with the relay. |
| comms | Serial (pyserial) to leader; SSH + live video teleop | used | https://github.com/vertical-cloud-lab/robot-arms/blob/83e343a/PiPER%20Sandbox%20Scripts/Teleoperation/requirements.txt ; https://github.com/vertical-cloud-lab/robot-arms/pull/68 | Laptop-side leader, Pi-side follower. |
| comms | Tailscale SSH to arm/camera Pis | used | https://github.com/vertical-cloud-lab/robot-arms/pull/31 ; https://github.com/vertical-cloud-lab/robot-arms/pull/34 | CI reaches tagged Pis. |
| comms | Livestream: rpicam-vid -> face pixelation (deface, YuNet) -> ffmpeg -> RTMP -> YouTube | used | https://github.com/vertical-cloud-lab/robot-arms/pull/81 | Fails closed; streams lend camera to teleop. |
| comms | MongoDB `robot-arms` database | used | https://github.com/vertical-cloud-lab/robot-arms/pull/104 | Provisioned for `@claude` runs; planned ledger for the reliability campaign. |
| simulation | MuJoCo digital twin (AgileX URDF) | used | https://github.com/vertical-cloud-lab/robot-arms/pull/97 ; https://github.com/vertical-cloud-lab/robot-arms/issues/96#issuecomment-7350878023 | Tape-pick replay, camera placement, printer-job rehearsal. |
| simulation | numpy kinematic twin engine; PyBullet/Genesis/Drake as plug-ins | used | https://github.com/vertical-cloud-lab/robot-arms/pull/77#issuecomment-6872965077 | Other engines considered, one class each. |
| simulation | ROS 2 (piper_ros, agx_arm_ros), MoveIt, Gazebo | considered | https://github.com/vertical-cloud-lab/robot-arms/issues/5#issuecomment-6089392622 | Surveyed; no ROS on the Pis. |
| simulation | CalculiX FE of printed station parts | used | https://github.com/vertical-cloud-lab/robot-arms/pull/95#issuecomment-7372828616 | As-printed PETG leg stiffness. |
| simulation | Apple AMP1 policy on CaP-Gym with simulated PiPER | used | https://github.com/vertical-cloud-lab/robot-arms/pull/87 | Simulation only. |
| systems | AgileX PiPER 6-DOF arm cell (piper_sdk 0.6.2) | used | https://github.com/vertical-cloud-lab/robot-arms/blob/83e343a/README.md ; https://github.com/vertical-cloud-lab/robot-arms/pull/97 | ~250 agent sessions; tape pick, print removal. |
| systems | LeRobot (SO-101 calibration, HF datasets/policies) | used | https://github.com/vertical-cloud-lab/robot-arms/pull/73#issuecomment-6846316524 | Leader calibration file. |
| systems | Powder-doser Workflow 1 (auger swap, A1 mini unload) | used | https://github.com/vertical-cloud-lab/robot-arms/pull/83 | 30 runs graded A–F. |
| systems | Enclosure: 48 x 48 in plywood base, PVC pipe frame, canvas | used | https://github.com/vertical-cloud-lab/robot-arms/issues/38 ; https://github.com/vertical-cloud-lab/robot-arms/pull/9 | Built cell enclosure and shelf. |
| systems | Fire-safety upgrades (Firetect WT-102, Durock, FRT plywood, IFR fabric) | considered | https://github.com/vertical-cloud-lab/robot-arms/pull/100 ; https://github.com/vertical-cloud-lab/robot-arms/issues/99 | Hotend near canvas/plywood flagged. |
| systems | CubXL loading reliability campaign | considered | https://github.com/vertical-cloud-lab/robot-arms/pull/89 | Pre-registered protocol (OSF). |
| systems | UR arms on MiR mobile bases; glovebox arm integration | considered | https://github.com/vertical-cloud-lab/robot-arms/pull/12 ; https://github.com/vertical-cloud-lab/robot-arms/pull/11 | Procurement guide; glovebox research. |
| systems | Autonomous prototyping cell (arm builds a doser) | considered | https://github.com/vertical-cloud-lab/robot-arms/pull/95 | Animated concept, simulation only. |

## tensegrity-optimization

Bayesian optimization of one-piece PLA-strut/TPU-tendon tensegrity prisms on the H2D, drop-tested on an
instrumented drop tower.

| category | item (tool/machine/software/sim) | status | evidence | note |
|---|---|---|---|---|
| design-tools | OpenSCAD parametric T3 prism and joints | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/35 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/39 | Print files rendered from SCAD (~25 min per batch). |
| design-tools | Onshape (STEP upload for dimension checks) | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/35#issuecomment-4897755091 | Manual dimension verification. |
| design-tools | Onshape FeatureScript / feature-tree API, build123d | considered | https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/95 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/99#issuecomment-5317559688 | Attempted Nov 2026; tunnel Pi offline, so the feature-tree read never ran. |
| design-tools | SolidWorks | considered | https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/95 | STL-to-STEP judged worse to edit. |
| design-tools | trimesh, gmsh OCC meshing | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/66#issuecomment-5080376228 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/33 | Mesh checks; strut/tendon fragments for FEA. |
| printing-3d | Bambu Lab H2D dual nozzle (PLA + TPU, 0.6 mm nozzles) | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/blob/38e1641/README.md ; https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/118 | One-piece multi-material specimens. |
| printing-3d | Bambu Studio GUI + CLI (AppImage), manual support painting | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/66#issuecomment-4525829499 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/64 | Two-material slicing, support recipes. |
| printing-3d | OrcaSlicer, PrusaSlicer | rejected | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/66#issuecomment-4523951730 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/66#issuecomment-4525829499 | Replaced by genuine bambu-studio CLI. |
| printing-3d | PETG (and CF/HF) struts | considered | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/45 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/44 | Strut-material study; PLA kept. |
| forming-joining | Co-printed PLA-TPU joints (anchor bulb, captive core) | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/39 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/52 | Multi-material joint design; pre-tension DOE designed. |
| forming-joining | Hot glue (accelerometer mount), Gorilla glue + magnets | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/86#issuecomment-5049562159 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/130#issuecomment-6779708785 | Specimen instrumentation; magnetic power strip. |
| sensors-actuators | Lansmont M23 drop tower (TouchTest Shock II, Test Partner DAQ) | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/28 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/blob/38e1641/57vqhX_Signal41.csv | Test Partner 4 exports, four accelerometer channels, in repo. |
| sensors-actuators | Tri-axis + single-axis accelerometers | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/71 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/134#issuecomment-7472010123 | Disagreement "tuning"; velocity integration checked. |
| sensors-actuators | Sony RX100 IV high-frame-rate video (960 fps) | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/67#issuecomment-4859818961 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/134 | Tip tracking for impact velocity. |
| sensors-actuators | Chronos 2.1-HD, Pi-based high-speed cameras | considered | https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/89#issuecomment-5066002508 | ~$5k; Pi can trigger, not host. |
| sensors-actuators | Polytec QTec laser Doppler vibrometer | considered | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/28 | Documented as available equipment. |
| sensors-actuators | Instron load frame (BYU CB 123) quasi-static tests | considered | https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/49 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/99#issuecomment-5512926802 | Planned; never run (SI lists quasi-static tests as later work). |
| comms | USB Wi-Fi adapter on drop-tower PC | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/90#issuecomment-5198260416 | Joined byu-devices network. |
| simulation | MuJoCo simulation-only BO campaign | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/123 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/33 | In manuscript and SI. |
| simulation | PyBullet, PyChrono, Newton (Warp XPBD), DiffPD, PolyFEM+IPC | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/33 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/99#issuecomment-5512926802 | Six engines run end-to-end (demos). |
| simulation | CalculiX contact FEA + G-code-driven thermal FEA | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/66#issuecomment-5080376228 | Simulation ladder on tendon cages. |
| simulation | Force-density form-finding | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/22#issuecomment-5382682591 | Reference tensegrity models. |
| simulation | Ax/BoTorch (SAASBO) via Honegumi scaffold | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/30 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/76#issuecomment-7183708227 | Experiment-driven BO; Sobol seed batch. |
| simulation | Random forest / GP surrogates, NUTS LOGO-CV | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/121 | Held-out parity, feature importance. |
| systems | Print -> drop -> BO closed loop | used | https://github.com/vertical-cloud-lab/tensegrity-optimization/blob/38e1641/README.md | Paper for ASME JMD; IDETC 2026 talk. |
| systems | Kimball Tower scaled drop; egg drop; crutch tips; build kits | considered | https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/70 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/47 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/issues/55 | Applications and demos, not done. |

## Gaps

No category is completely empty across these three repos, but several have nothing **used**:

- **cutting**: only considered (laser-cut tabs/stands and waterjet steel for the unbuilt powder-doser carousel). No laser cutter, waterjet or vinyl cutter was used.
- **machining**: only considered (Genmitsu 3018 CNC gantry concept, Tormach probe, hand tapping/facing). No CNC milling, lathe or machine-shop work.
- **3d-input**: no 3D scanning, photogrammetry, structured light or CT. Only AprilTag/ChArUco camera pose calibration (robot-arms); depth cameras considered.
- **forming-joining** (molding/casting sub-topic): no molding, casting, thermoforming or welding. Joining is limited to fasteners, glue and co-printed joints.
- **simulation** (HPC sub-topic): no BYU ORC or GPU runs; GPU DEM engines were rejected for lack of a GPU. No CFD and no circuit simulation (SPICE).
- **microcontrollers**: no ESP32, Arduino, AVR or FPGA work. Everything is RP2040/Pi.
