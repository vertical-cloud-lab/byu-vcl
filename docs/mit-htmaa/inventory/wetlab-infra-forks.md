# Inventory slice: digital-wetlab, streamingLambda, .github, vertical-cloud-lab.github.io, discussion-4, and nine forks

> Compiled on 2026-12-09 for [issue 554](https://github.com/vertical-cloud-lab/byu-vcl/issues/554) by agents reading exports of every issue, PR and comment plus the default-branch files; links were checked against those exports, and a sample was re-checked by hand. Category keys follow the 2002 course units (see [the README](../README.md)). Treat it as a starting index, not a ledger: a row is only as good as its link.

Org `vertical-cloud-lab`. Clone HEADs used for file links: digital-wetlab `11c943f`, streamingLambda `876cf33`,
.github `b9afa09`, vertical-cloud-lab.github.io `f2c489a`, discussion-4 `d9a1a89`, CADSmith `d9620aa`,
PCBSchemaGen `31b7aa4`, LaMAGIC `0cde737`. Sources: issue/PR/comment dumps in issue, PR and comment exports (read 2026-12-09).
Status key: `used` = bought/built/ran/printed/deployed; `considered` = proposed/planned/attempted but not done; `rejected` = dropped.

## digital-wetlab

OT-2 precipitation experiments (BaSO4, AgCl, PbS), the ACS PRF proposal work, and the OT-2 lid-camera rebuild.

| category | item (tool/machine/software/sim) | status | evidence | note |
| --- | --- | --- | --- | --- |
| systems | Opentrons OT-2 liquid handler (GEN2 P20 single, P300 single and 8-channel pipettes) | used | https://github.com/vertical-cloud-lab/digital-wetlab/issues/1#issuecomment-4005965449 ; https://github.com/vertical-cloud-lab/digital-wetlab/blob/11c943f/SHOPPING_LIST.md | First dry run 2026-03-05 finished with no App errors. Precipitation plates planned for ~30k wells. |
| systems | Opentrons Python Protocol API (apiLevel 2.27), Opentrons App, Labware Creator custom labware JSON | used | https://github.com/vertical-cloud-lab/digital-wetlab/blob/11c943f/Protocols/Protocol_Trial_1.py ; https://github.com/vertical-cloud-lab/digital-wetlab/blob/11c943f/Custom%20Labware/README.md | Lab protocols, plus custom definitions for a printed 384-well plate and a 6 × 20 mL vial holder. |
| simulation | `opentrons_simulate` (opentrons 8.3.1) deck and collision check | used | https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-6686359358 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-6804352742 | Both printed vial holders load beside the heater-shaker with no conflict. Checked in simulation before the robot. |
| simulation | PHREEQC via phreeqpython (`pitzer.dat` vs Davies) saturation-index modeling | used | https://github.com/vertical-cloud-lab/digital-wetlab/blob/11c943f/preliminary_results/phreeqc_si_comparison.py ; https://github.com/vertical-cloud-lab/digital-wetlab/issues/50 ; https://github.com/vertical-cloud-lab/digital-wetlab/issues/80#issuecomment-6590143781 | SI of barite, FeS and PbS across ionic strength, used to design the plate conditions (SI 2.6–5.8). |
| simulation | Bayesian optimization: Ax/BoTorch script from Honegumi; Sobol then qNIPV sampling plan | considered | https://github.com/vertical-cloud-lab/digital-wetlab/blob/11c943f/experimentation_script.py ; https://github.com/vertical-cloud-lab/digital-wetlab/issues/2 | Meant to pick ~10k experiments. The template is committed, but no campaign has run. |
| sensors-actuators | Opentrons Heater-Shaker module (bought used) | used | https://github.com/vertical-cloud-lab/digital-wetlab/issues/80#issuecomment-6590137650 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-6938999977 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-6804146306 | Installed. Plate A sat on it idle. It heats 37–95 °C only and cannot cool. |
| sensors-actuators | Opentrons Temperature Module GEN2 | rejected | https://github.com/vertical-cloud-lab/digital-wetlab/pull/8 | The protocol loaded it but none is on the deck. Removed from the AgCl protocol. |
| sensors-actuators | Raspberry Pi HQ Camera (IMX477, CS-mount) + Waveshare 8–50 mm zoom lens as the OT-2 lid ("overhead") camera | used | https://github.com/vertical-cloud-lab/digital-wetlab/issues/92 ; https://github.com/vertical-cloud-lab/digital-wetlab/issues/92#issuecomment-7359625491 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/91 | First build went to Univ. of Utah 2026-11-10. Rebuild: lens arrived; camera ordered (ME 13809) after sellouts. |
| microcontrollers | Raspberry Pi 5 (4 GB) + Active Cooler; Raspberry Pi OS Lite flashed with Raspberry Pi Imager 2.0.12 | used | https://github.com/vertical-cloud-lab/digital-wetlab/issues/92#issuecomment-6963480726 ; https://github.com/vertical-cloud-lab/digital-wetlab/issues/92#issuecomment-7361285249 ; https://github.com/vertical-cloud-lab/digital-wetlab/issues/92#issuecomment-7526673782 | Hosts the camera and is the OT-2's only network link. The replacement was cabled to the OT-2 on 2026-12-02. |
| sensors-actuators | Phone camera on a tripod as a time-lapse (1 photo every 2 min for 72 h) + per-well image analysis | used | https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-7051921369 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-7262746077 | Plate A (BaSO4): 1,382 photos, every well measured. Glare from the plastic wrap. |
| sensors-actuators | Wireless color sensor (Raspberry Pi Pico W + AS7341) with charging base, kept on the OT-2 deck | used | https://github.com/vertical-cloud-lab/digital-wetlab/issues/80#issuecomment-6590137650 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-6804146306 | Installed in slot 10 but not used in plate A. Plans call for reading a few sentinel wells. |
| sensors-actuators | A&D HR-100A analytical balance (102 g × 0.1 mg) | used | https://github.com/vertical-cloud-lab/digital-wetlab/pull/10 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-6929828014 | Weighs reagents for stock prep. Its capacity is too small for the stock-solution containers. |
| sensors-actuators | A&D FX-300iWP balance (320 g × 1 mg, IP65) | considered | https://github.com/vertical-cloud-lab/digital-wetlab/issues/9 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/10 | Recommended upgrade (~$1,500–2,800). A quote was requested. |
| sensors-actuators | Ocean Optics spectrometer | considered | https://github.com/vertical-cloud-lab/digital-wetlab/issues/1 | "Heavily considering" it for better accuracy than the camera or the color sensor. |
| sensors-actuators | Microplate reader (shared BioTek Synergy H1 / SpectraMax iD3; own purchase with 600/510 nm filters on hold) | considered | https://github.com/vertical-cloud-lab/digital-wetlab/blob/11c943f/SHOPPING_LIST.md ; https://github.com/vertical-cloud-lab/digital-wetlab/issues/80#issuecomment-6308684085 | No access yet. The absorbance time points in the plans assume one. |
| sensors-actuators | ICP-OES (shared) and XRD/Raman for end-point analysis; ICP-OES docked to the OT-2 | considered | https://github.com/vertical-cloud-lab/digital-wetlab/issues/80#issuecomment-6308684085 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/83#issuecomment-7528083601 | For the brine and corrosion directions. The NSF MRI idea: an autosampler ICP-OES fed by the OT-2. |
| sensors-actuators | LED lightbox/backlight + camera mount for plate imaging; H2S detector | considered | https://github.com/vertical-cloud-lab/digital-wetlab/blob/11c943f/SHOPPING_LIST.md | Imaging (detection Tier 2) and safety items, budgeted but not bought. |
| circuits | Potentiostat (Admiral Squidstat Plus) for electrodeposition on the OT-2 | considered | https://github.com/vertical-cloud-lab/digital-wetlab/pull/83 ; https://github.com/vertical-cloud-lab/digital-wetlab/issues/100#issuecomment-7528783786 | Needed for the electrocatalyst direction. ~$8–10K with the AMPERE-2 add-ons and a Windows PC. |
| systems | AMPERE-2 open-hardware OT-2 add-on (Arduino, electrode cleaning, electrodeposition) | considered | https://github.com/vertical-cloud-lab/digital-wetlab/pull/83 ; https://github.com/vertical-cloud-lab/digital-wetlab/issues/100#issuecomment-7525531861 | Ranked as the top new OT-2 direction, but left off the Jan 2027 short list as months of building. |
| printing-3d | Formlabs SLA print: 384-well plate in Clear Resin v4 (copy of Greiner 781209) | used | https://github.com/vertical-cloud-lab/digital-wetlab/pull/3#issuecomment-3964402565 ; https://github.com/vertical-cloud-lab/digital-wetlab/blob/11c943f/Custom%20Labware/greinerbyuvcl_384_wellplate_152.34ul.json | Chemically compatible printed plate with its own OT-2 labware definition (152.34 µL wells). |
| printing-3d | Bambu Lab H2D ("BYU VCL H2D - Théoden"), white PLA, 0.4 mm left nozzle | used | https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-6923485503 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-6923862298 | Printed two 6 × 20 mL vial holders for the OT-2 deck on 2026-11-16. |
| printing-3d | Bambu Lab A1 mini (PETG and PLA 0.4 mm slices) | considered | https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-6804662620 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-6805057536 | The job went to the wrong A1 mini and was stopped at layer 0. Reprinted on the H2D. |
| printing-3d | Bambu Studio slicing (`.gcode.3mf`) + `@claude-print` approval-gated remote printing (TOTP login on the runner) | used | https://github.com/vertical-cloud-lab/digital-wetlab/pull/86 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/93 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-6923485503 | CI slices and sends with plate-check camera frames. Nozzles must be 0.2 or 0.4 mm. |
| printing-3d | Printed OT-2 lid-camera mount (base, deck, spacers, C–CS rings; ~124 g PLA/PETG; 3MF plate) | used | https://github.com/vertical-cloud-lab/digital-wetlab/issues/92 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/91 | Printed for the first build (byu-vcl PR 234). A reprint is planned for the rebuild. |
| design-tools | CadQuery parametric CAD → STEP/STL (lid mount, drill template, vial holder) | used | https://github.com/vertical-cloud-lab/digital-wetlab/pull/91 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-6804352742 | Lid-mount scripts ported from byu-vcl. The vial holder was rebuilt for the measured 27 × 55 mm vials. |
| design-tools | 3-D animated SOP: byu-vcl `viz3d` pipeline (CadQuery + vendor STEP, PyVista 0.49/VTK 9.6, MP4/GIF) | used | https://github.com/vertical-cloud-lab/digital-wetlab/issues/80#issuecomment-6590697270 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/84#issuecomment-6686359358 | Six parts plus 42 step clips for the BaSO4 run, using OT-2 and color-sensor STEP models. |
| design-tools | Onshape (lab account in a browser, tunneled through a lab Pi; REST API hit its yearly limit, HTTP 402) | used | https://github.com/vertical-cloud-lab/digital-wetlab/pull/87 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/88 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/89 | Set up here. The first live test was in digital-alloy-lab PR 180. |
| design-tools | Autodesk Fusion 360 | considered | https://github.com/vertical-cloud-lab/digital-wetlab/pull/3#issuecomment-3964444699 | Suggested for press-fit well covers. Adhesive seals were chosen instead. |
| machining | Drilling the OT-2's top window for the camera mount ("phase 2", drill template, M4 bolts) | considered | https://github.com/vertical-cloud-lab/digital-wetlab/issues/92 ; https://github.com/vertical-cloud-lab/digital-wetlab/pull/91 | Phase 1 was tape. Whether the window was ever drilled is not recorded. |
| forming-joining | Fasteners: McMaster M3 × 10 / M4 × 18 with nylon washers, COMRUN nylon M2.5 kit; tape mounting | used | https://github.com/vertical-cloud-lab/digital-wetlab/issues/92 | Assembly hardware for the camera and Pi mount. The first mount was taped to the lid. |
| comms | Link-local Ethernet from the OT-2 to the Pi's `eth0`; OT-2 HTTP API on port 31950 (`ot2ctl.py` maintenance runs) | used | https://github.com/vertical-cloud-lab/digital-wetlab/pull/91 ; https://github.com/vertical-cloud-lab/digital-wetlab/issues/92#issuecomment-7361304551 | The Pi is the robot's only network link, so the API is reachable only from that Pi. |
| comms | Realtek RTL8153 USB–Ethernet adapter | rejected | https://github.com/vertical-cloud-lab/digital-wetlab/pull/91 ; https://github.com/vertical-cloud-lab/digital-wetlab/issues/92 | It failed repeatedly, so the rebuild uses the Pi 5's built-in Ethernet. |
| comms | Unmanaged gigabit switch (TP-Link TL-SG105) on the robot link | considered | https://github.com/vertical-cloud-lab/digital-wetlab/issues/92 | Optional, so that a laptop and the Pi can both reach the robot. |
| comms | Tailscale (`tailscale/github-action`, Tailscale SSH, OAuth-tagged runner) + SSH SOCKS tunnel | used | https://github.com/vertical-cloud-lab/digital-wetlab/pull/89 ; https://github.com/vertical-cloud-lab/digital-wetlab/issues/92 | CI runners join the tailnet to reach the camera Pi. Onshape traffic is tunneled through it. |
| comms | YouTube RTMP livestream stack (`device.py`, `picam_source.py`, systemd watchdog, AWS Lambda URL) | used | https://github.com/vertical-cloud-lab/digital-wetlab/pull/91 ; https://github.com/vertical-cloud-lab/digital-wetlab/issues/90 | The OT-2 lid-camera stream, ported for the rebuild. Whether it should be unlisted is open. |

## streamingLambda

The AWS Lambda that creates and ends YouTube livestreams for the lab's Raspberry Pi monitoring cameras, plus Pi network fixes and an uptime study.

| category | item (tool/machine/software/sim) | status | evidence | note |
| --- | --- | --- | --- | --- |
| comms | AWS Lambda deployed with AWS Chalice + YouTube Data API v3 (create/end broadcasts, playlists) | used | https://github.com/vertical-cloud-lab/streamingLambda/blob/876cf33/app.py ; https://github.com/vertical-cloud-lab/streamingLambda/blob/876cf33/chalicelib/ytb_api_utils.py ; https://github.com/vertical-cloud-lab/streamingLambda/issues/16 | Serves every stream camera. The CI deploy has failed since July ("cross-account pass role"). |
| comms | RTMP push to YouTube (`rpicam-vid` → `ffmpeg` → `a.rtmp.youtube.com:1935`) | used | https://github.com/vertical-cloud-lab/streamingLambda/pull/2#issuecomment-4872736957 ; https://github.com/vertical-cloud-lab/streamingLambda/blob/876cf33/pi/README.md | 24/7 lab livestreams with a timestamp overlay. Scheduled reboots at 05:00, 13:00 and 21:00. |
| microcontrollers | Raspberry Pi Zero 2 W stream cameras × 2 (`picam-d1pr` powder doser, `picam-ot2`) | used | https://github.com/vertical-cloud-lab/streamingLambda/blob/876cf33/pi/README.md ; https://github.com/vertical-cloud-lab/streamingLambda/issues/5#issuecomment-5122160441 | Embedded Linux camera hosts running systemd services. Installed downstairs by students. |
| sensors-actuators | Raspberry Pi Camera Module 3 (IMX708) on the powder-doser camera: 720p/10 fps, portrait | used | https://github.com/vertical-cloud-lab/streamingLambda/issues/7#issuecomment-5110664304 ; https://github.com/vertical-cloud-lab/streamingLambda/issues/8#issuecomment-5135023965 | Physically rotated. A sensor-mode fix avoids the center-cropped 1536 × 864 mode. |
| comms | Campus Wi-Fi hardening: NetworkManager ACD off, stream watchdog (systemd timer), Wi-Fi radio-cycle recovery | used | https://github.com/vertical-cloud-lab/streamingLambda/blob/876cf33/pi/README.md ; https://github.com/vertical-cloud-lab/streamingLambda/pull/12 | Fixed address drops from bogus ARP (~21 h downtime per camera). The Wi-Fi step is written but not yet installed. |
| comms | Uptime from archived streams: YouTube API listing, 144p downloads, Tesseract-trained digit templates read the overlay | used | https://github.com/vertical-cloud-lab/streamingLambda/blob/876cf33/uptime/README.md ; https://github.com/vertical-cloud-lab/streamingLambda/pull/12 | 96.77% (OT-2) and 96.74% (powder doser) over about 57 days, with a root cause for every gap. |
| comms | Tailscale SSH + `tailscale/github-action` v4 (Tailscale 1.104.4) | used | https://github.com/vertical-cloud-lab/streamingLambda/pull/14 ; https://github.com/vertical-cloud-lab/streamingLambda/issues/15 | CI runners SSH into the stream Pis. v2 broke on ubuntu-26.04 runners. |
| comms | YouTube OAuth tokens split: upload/readonly for every run, full control behind `@claude-youtube` approval | used | https://github.com/vertical-cloud-lab/streamingLambda/pull/17 | Least-privilege channel access for agent runs. |
| comms | picamera2 dual stream (main → YouTube, lores JPEG snapshots → MQTT/S3) for real-time decisions | considered | https://github.com/vertical-cloud-lab/streamingLambda/issues/6#issuecomment-5110582954 | Recommended over pulling frames back from YouTube, which lags 5–30 s. |

## .github

The org profile README: the lab's concepts and research thrusts.

| category | item (tool/machine/software/sim) | status | evidence | note |
| --- | --- | --- | --- | --- |
| systems | Vertical lift module with "electrified" trays (vertical automation concept) | considered | https://github.com/vertical-cloud-lab/.github/blob/b9afa09/profile/README.md | The core lab concept, shown as a concept animation. Not built. |
| systems | OT-2 light-mixing color-matching cloud lab (OT-2-LCM Hugging Face Space + YouTube) | used | https://github.com/vertical-cloud-lab/.github/blob/b9afa09/profile/README.md | 1000+ remote experiments by dozens of users by Aug 2025. The demo started at the Acceleration Consortium. |
| systems | AMPERE-2 frugal twin (electrode cleaning, liquid handling, electrodeposition modules) | used | https://github.com/vertical-cloud-lab/.github/blob/b9afa09/profile/README.md ; https://github.com/vertical-cloud-lab/.github/pull/4 | The PI's published open hardware (DOI 10.1039/D5DD00180C), cited as the frugal-twin example. |
| printing-3d | Resin 3D-printed electrochemical cell for accelerated stress tests of Ni electrodes | used | https://github.com/vertical-cloud-lab/.github/blob/b9afa09/profile/README.md | CAD-rendered, printed and assembled for electrolysis tests. |
| systems | Closed-loop AM alloy lab: powder dosing, ultrasonic atomizer, small metal LPBF printer, tensile tester | considered | https://github.com/vertical-cloud-lab/.github/blob/b9afa09/profile/README.md | A conceptual workflow figure. Status of each tool is in the alloy repos. |
| simulation | Honegumi (Bayesian-optimization template generator for Ax/BoTorch) | used | https://github.com/vertical-cloud-lab/.github/blob/b9afa09/profile/README.md | The lab's BO scaffolding tool (arXiv 2502.06815; npj Comput Mater 2026). |
| design-tools | Lucidchart / PowerPoint (Mermaid noted) for a workflow figure | considered | https://github.com/vertical-cloud-lab/.github/issues/8#issuecomment-3989259851 | For an alloy-discovery workflow figure. BYU licenses Lucidchart. |

## vertical-cloud-lab.github.io

The org front page, a summary of the lab's projects. These rows repeat its claims; the project repos hold the details.

| category | item (tool/machine/software/sim) | status | evidence | note |
| --- | --- | --- | --- | --- |
| printing-3d | Laser powder-bed fusion of Al alloys, with ultrasonic atomization for powder (Digital Alloy Lab) | used | https://github.com/vertical-cloud-lab/vertical-cloud-lab.github.io/blob/f2c489a/docs/lab-page/projects.yml | "From the periodic table to powder to a printed part." Details in digital-alloy-lab. |
| simulation | CALPHAD screening + Bayesian optimization of function networks (alloys) | used | https://github.com/vertical-cloud-lab/vertical-cloud-lab.github.io/blob/f2c489a/docs/lab-page/projects.yml | Front-page claim for the Digital Alloy Lab. |
| printing-3d | Powder doser: one printed tube is both reservoir and dosing screw, with a balance closing the loop | used | https://github.com/vertical-cloud-lab/vertical-cloud-lab.github.io/blob/f2c489a/docs/lab-page/projects.yml ; https://github.com/vertical-cloud-lab/vertical-cloud-lab.github.io/blob/f2c489a/docs/lab-page/recent.yml | 13 powders; 1 g doses within 5% on seven. An agent dosed 8 g of Al 4047. |
| printing-3d | Tensegrity structures printed in one piece from rigid PLA + flexible TPU, then drop-tested | used | https://github.com/vertical-cloud-lab/vertical-cloud-lab.github.io/blob/f2c489a/docs/lab-page/projects.yml | 35 specimens in 4 batches. Best transmissibility 0.803, 10% below the best initial specimen. |
| 3d-input | SEM/EDS calibrated against standards in NIST DTSA-II, with BO choosing beam settings (CALIBER) | used | https://github.com/vertical-cloud-lab/vertical-cloud-lab.github.io/blob/f2c489a/docs/lab-page/projects.yml | Measures composition, not geometry: Mg 0.35 wt% at 5 kV in AlSi10Mg. |
| systems | AgileX PiPER robot arm cell: leader-arm teleoperation, cameras, a digital twin | used | https://github.com/vertical-cloud-lab/vertical-cloud-lab.github.io/blob/f2c489a/docs/lab-page/projects.yml | Rehearses taking prints off a printer and swapping the doser's auger. |
| systems | Vertical lab (lift-module trays, arms on mobile bases) and CB 154 true-scale model (310 objects) | considered | https://github.com/vertical-cloud-lab/vertical-cloud-lab.github.io/blob/f2c489a/docs/lab-page/projects.yml ; https://github.com/vertical-cloud-lab/vertical-cloud-lab.github.io/blob/f2c489a/docs/lab-page/recent.yml | Designed and simulated "before anything is built", with 3-D video tours. |
| simulation | Desktop LPBF machine assembled by two mobile robot arms (40-min planning study video) | used | https://github.com/vertical-cloud-lab/vertical-cloud-lab.github.io/blob/f2c489a/docs/lab-page/recent.yml | A simulated assembly study, 2026-11-27. |
| forming-joining | Custom induction furnace: commercial RF induction generator retrofitted for vacuum/gas annealing | used | https://github.com/vertical-cloud-lab/vertical-cloud-lab.github.io/blob/f2c489a/docs/lab-page/projects.yml ; https://github.com/vertical-cloud-lab/vertical-cloud-lab.github.io/blob/f2c489a/docs/lab-page/recent.yml | Grain growth in reactive metals. Preprint arXiv 2609.22118. |
| systems | CubXL, lab cameras and sensors, 3D printing (byu-vcl home repo) | used | https://github.com/vertical-cloud-lab/vertical-cloud-lab.github.io/blob/f2c489a/docs/lab-page/projects.yml | One-line pointer. Details in byu-vcl. |

## discussion-4

An in-class design exercise (2026-04-24): people act as stations of a one-way production line, with Copilot writing the design spec.

| category | item (tool/machine/software/sim) | status | evidence | note |
| --- | --- | --- | --- | --- |
| cutting | Cutting paper by hand with scissors + folding (paper-craft heart and a pipe-cleaner square) | used | https://github.com/vertical-cloud-lab/discussion-4/issues/2 ; https://github.com/vertical-cloud-lab/discussion-4/pull/3#issuecomment-4316320332 | Folder, Marker, Cutter and Bus roles. A pink "HARDWARE" heart was made and photographed. |
| systems | One-way human "production line" driven by an AI planner (Copilot writing ASCII design specs) | used | https://github.com/vertical-cloud-lab/discussion-4/pull/3 ; https://github.com/vertical-cloud-lab/discussion-4/pull/5 | An analog of a self-driving lab. Later designs (snowflake, star, butterfly) exist only as specs. |

## CADSmith (fork of jabarkle/CADSmith)

Why forked / was it run: forked 2026-05-12 to try CMU's multi-agent text-to-CadQuery system on powder-doser parts after it topped a generative-CAD literature review ([issue 1](https://github.com/vertical-cloud-lab/CADSmith/issues/1), [powder-doser PR 29 comment](https://github.com/vertical-cloud-lab/powder-doser/pull/29#issuecomment-4435403776)). It was run for real (cube, hex bolt, doser chassis v1 to v3.2, plates, full-doser spec). Lab verdict was mixed: "only able to generate very simplified kind of blocky geometries" ([sgbaird](https://github.com/vertical-cloud-lab/powder-doser/pull/97#issuecomment-5946400728)).

| category | item (tool/machine/software/sim) | status | evidence | note |
| --- | --- | --- | --- | --- |
| design-tools | CADSmith multi-agent AI CAD (Planner/Coder/Executor/VLM Judge/Refiner) on Claude Opus 4.7/4.8 | used | https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4435498756 ; https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4463724827 ; https://github.com/vertical-cloud-lab/CADSmith/pull/6 | Cube and hex bolt converged at iteration 0. Doser chassis converged at iteration 1. Auger helix failed after 6 iterations. |
| design-tools | CadQuery + OpenCASCADE (OCCT) kernel, `cq.Assembly`, STEP/STL export | used | https://github.com/vertical-cloud-lab/CADSmith/blob/d9620aa/README.md ; https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4464317447 ; https://github.com/vertical-cloud-lab/CADSmith/pull/4 | Parametric chassis, auger and hinged tilt mount. Auger hand-coded after CADSmith failed on it; kernel checks verified the hinge. |
| design-tools | CADSmith re-run on printed doser plates (mounting plate, baseplate) | used | https://github.com/vertical-cloud-lab/powder-doser/pull/59#issuecomment-4483016326 ; https://github.com/vertical-cloud-lab/powder-doser/pull/43#issuecomment-5063892106 | Both converged at iteration 0, within ~1% of hand-authored CadQuery by volume. |
| design-tools | Onshape REST API upload (part studios + assembly STEP) | used | https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4464405800 ; https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4464640683 | 9 elements, then 11 parts plus the assembly, all returned HTTP 200. Auth was HTTP Basic. |
| design-tools | VTK offscreen renders (xvfb) + matplotlib cross-section GIFs, colored iso sweeps | used | https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4464405800 ; https://github.com/vertical-cloud-lab/CADSmith/pull/6#issuecomment-4772685289 | Three-view renders for the vision judge, plus exploded, x-ray section and 45° iso views. |
| design-tools | Edison Scientific ANALYSIS design review of the generated CAD | used | https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4464755887 ; https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4465418408 | Found 6 P0 bugs (auger architecture, solenoid over-travel). Hand-calculated PLA spindle stress, ~39 vs ~30 MPa. |
| printing-3d | FDM PLA print-in-place with slicer pauses (pause-Z JSON to embed parts) | considered | https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4464317447 ; https://github.com/vertical-cloud-lab/CADSmith/pull/2 | Pause heights planned for the solenoid (z=19.9) and ERM (z=125). Nothing was printed from this fork. |
| forming-joining | Brass M2.5/M3 heat-set inserts; epoxied ERM | considered | https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4464640683 ; https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4465968705 | Insert table in pauses.json. Edison flagged lid insert holes with 0.5 mm walls as blow-out risks. |
| sensors-actuators | NEMA 11 stepper 11HS18-0674S, ST-FC01 coupler, Adafruit #412 JF-0530B solenoid, #1201 ERM, #1142 HD-1810MG servo, linear actuator | considered | https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4464317447 ; https://github.com/vertical-cloud-lab/CADSmith/pull/4 | Modeled as OEM proxies from vendor PDFs. The ERM was moved onto the solenoid for fine vibration. |
| circuits | Pololu Tic 500, DRV8825 carrier, Adafruit Stepper Bonnet (electronics bay) | considered | https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4464640683 | Electronics bay sized for the board stack. Tic 500 driven over micro-USB to avoid Bonnet GPIO clash. |
| microcontrollers | Raspberry Pi Zero 2 W (doser controller bay) | considered | https://github.com/vertical-cloud-lab/CADSmith/pull/2#issuecomment-4463724827 | Recessed landing on the 58×23 mm hole pattern from the RP-008358 drawing. Reoriented in v2. |

## PCBSchemaGen (fork of Sthyao/PCBSchemaGen)

Why forked / was it run: forked 2026-06-08 to reproduce the paper and test LLM schematic generation for the powder doser, part of a push to build the doser PCB "using only automated tools" ([issue 1](https://github.com/vertical-cloud-lab/PCBSchemaGen/issues/1), [issue 3](https://github.com/vertical-cloud-lab/PCBSchemaGen/issues/3), [lbwinters](https://github.com/vertical-cloud-lab/PCBSchemaGen/pull/4#issuecomment-4663769497)). Run: yes. It passed 17/17 tasks and reproduced 2 paper examples, and the doser bench rig came out ERC-clean. Luke rated it "much more complete" than LaMAGIC.

| category | item (tool/machine/software/sim) | status | evidence | note |
| --- | --- | --- | --- | --- |
| pcb | PCBSchemaGen (LLM to SKiDL schematic, ERC feedback loop; claude-sonnet-4-6) | used | https://github.com/vertical-cloud-lab/PCBSchemaGen/pull/2 ; https://github.com/vertical-cloud-lab/PCBSchemaGen/pull/4 | Paper Task 1 (divider) and Task 17 (sync buck) reproduced. Doser schematic ERC-clean on attempt 3, matching net for net. |
| pcb | SKiDL + netlistsvg (schematic netlist/SVG rendering) | used | https://github.com/vertical-cloud-lab/PCBSchemaGen/pull/2 | All 17 tasks failed until the undocumented netlistsvg npm dependency was installed. Then 17/17 passed. |
| pcb | KiCad 9 (`.kicad_pcb`/`.kicad_pro` outputs, ERC reports) | used | https://github.com/vertical-cloud-lab/PCBSchemaGen/blob/31b7aa4/README.md ; https://github.com/vertical-cloud-lab/PCBSchemaGen/pull/2#issuecomment-4654404191 | KiCad PCB/project models committed for the reproduced paper examples. |
| pcb | CELUS (block-based automated board synthesis) | considered | https://github.com/vertical-cloud-lab/PCBSchemaGen/pull/4#issuecomment-4663895235 ; https://github.com/vertical-cloud-lab/PCBSchemaGen/pull/4#issuecomment-4686462889 | Scored 2/11 requirements, then 10/11 after re-prompt, with BOM and block JSON. Not tried in CELUS itself. |
| circuits | Powder-doser bench-rig schematic: Pico W, DRV2605L, DRV8871, Tic T500, Pololu D24V22F5 buck, shunt regulator | used | https://github.com/vertical-cloud-lab/PCBSchemaGen/pull/4 ; https://github.com/vertical-cloud-lab/PCBSchemaGen/pull/4#issuecomment-4686462889 | 20-net schematic of powder-doser PR 61. Datasheets verified; fabricated vendor/MPN entries fixed (Power HD servo, Adafruit #412). |

## LaMAGIC (fork of turtleben/LaMAGIC)

Why forked / was it run: forked 2026-06-05 after Luke Winters' survey of LLM PCB/topology tools (LaMAGIC, ~96% success claimed) for the powder doser ([powder-doser PR 76 comment](https://github.com/vertical-cloud-lab/powder-doser/pull/76#issuecomment-4625963206), [issue 1](https://github.com/vertical-cloud-lab/LaMAGIC/issues/1)). Run: yes, CPU-only, using the released LaMAGIC2 checkpoint and ngspice. Luke found its topologies "very abstract" and preferred PCBSchemaGen.

| category | item (tool/machine/software/sim) | status | evidence | note |
| --- | --- | --- | --- | --- |
| circuits | LaMAGIC2 language-model power-converter topology generation (flan-T5-base, released SFCI checkpoint) | used | https://github.com/vertical-cloud-lab/LaMAGIC/pull/2 ; https://github.com/vertical-cloud-lab/LaMAGIC/pull/2#issuecomment-4653872416 ; https://github.com/vertical-cloud-lab/LaMAGIC/blob/0cde737/README.md | Generated 12 V→5 V and 5 V→3.3 V buck-like topologies for the doser rails. Real end-to-end tests pass on CPU. |
| simulation | ngspice-42 circuit simulation with a selection-by-simulation search | used | https://github.com/vertical-cloud-lab/LaMAGIC/pull/2#issuecomment-4654306274 ; https://github.com/vertical-cloud-lab/LaMAGIC/pull/2#issuecomment-4654584878 | Greedy decode reached 0.030 Vout/Vin against a 0.417 target. Search reached 0.448 and 0.648 (target 0.66). |
| pcb | Celus-compatible design spec (MPNs, pin-level nets, blocks) to feed CELUS, then Quilter/DeepPCB | considered | https://github.com/vertical-cloud-lab/LaMAGIC/pull/2#issuecomment-4654362753 ; https://github.com/vertical-cloud-lab/LaMAGIC/pull/2#issuecomment-4654621610 | JSON spec generated and self-validated (12 tests). Luke planned a CELUS free trial, then Quilter or DeepPCB layout. |

## BambuStudio (fork of bambulab/BambuStudio)

Why forked / was it run: forked 2026-05-22 to fix the Bambu Studio CLI crashing when slicing H2D two-material PLA+TPU tensegrity prints ([issue 1](https://github.com/vertical-cloud-lab/BambuStudio/issues/1)). Run: yes. The fork was built in Actions, the patched CLI sliced the 3MFs, and the fix went upstream as [bambulab/BambuStudio#10912](https://github.com/vertical-cloud-lab/BambuStudio/pull/2#issuecomment-4547308905). tensegrity-optimization then used the patched build. (Issue 3 is an unrelated tooltip request from an outside user.)

| category | item (tool/machine/software/sim) | status | evidence | note |
| --- | --- | --- | --- | --- |
| printing-3d | Bambu Studio CLI slicer, patched (out-of-bounds read on `filament_maps` after `--load-filaments`) | used | https://github.com/vertical-cloud-lab/BambuStudio/pull/2 ; https://github.com/vertical-cloud-lab/BambuStudio/pull/2#issuecomment-4546388685 ; https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/66#issuecomment-4547110841 | Built from source, 217 dependencies (~50 min, Ubuntu 22.04). Bogus `extruder 21842` now exits cleanly. Upstreamed as PR 10912. |
| printing-3d | Bambu Lab H2D / H2D Pro, 0.4 nozzle, PLA Basic + TPU 85A (TPU High Flow nozzle) multi-material slicing | used | https://github.com/vertical-cloud-lab/BambuStudio/pull/2#issuecomment-4546964132 ; https://github.com/vertical-cloud-lab/BambuStudio/pull/2#issuecomment-4546388685 | T3 prism slices: single specimen 46 MB G-code, batch 59 MB. The batch tripped the unprintable-area check. |
| printing-3d | Custom matplotlib G-code toolpath viewer (colored by extruder) | used | https://github.com/vertical-cloud-lab/BambuStudio/pull/2#issuecomment-4546388685 | 17,666 PLA and 16,018 TPU segments rendered to verify the two-material slice. |

## opentrons (fork of Opentrons/opentrons)

Why forked / was it run: Opentrons disabled issues upstream, so the lab forked it (2026-06-04) to debug the OT-2 error with the wireless color sensor's custom tip-rack labware ([byu-vcl PR 116 comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/116#issuecomment-4626769723), [issue 1](https://github.com/vertical-cloud-lab/opentrons/issues/1)). Run: analysis and documentation only. The HTTP route it recommended was later used on the OT-2 in byu-vcl.

| category | item (tool/machine/software/sim) | status | evidence | note |
| --- | --- | --- | --- | --- |
| systems | Opentrons OT-2 + Opentrons App (tip-length calibration / Labware Position Check), Protocol API 2.12 | used | https://github.com/vertical-cloud-lab/opentrons/pull/2 ; https://github.com/vertical-cloud-lab/opentrons/pull/2#issuecomment-4627050477 | Error comes from the App's calibration flow. Fix: follow AC's `device.py`, with programmatic pick_up_tip and hard-coded z offsets. |
| simulation | `opentrons analyze` / `opentrons.simulate` protocol simulation | used | https://github.com/vertical-cloud-lab/opentrons/pull/2 | Both BYU protocols simulate cleanly. Labware `tipOverlap` is ignored, a silent 8.25 mm offset on p20. |
| comms | OT-2 robot-server HTTP API (port 31950, `Opentrons-Version` header) over direct Ethernet | used | https://github.com/vertical-cloud-lab/opentrons/pull/2#issuecomment-4628309266 ; https://github.com/vertical-cloud-lab/opentrons/pull/2#issuecomment-4634303214 ; https://github.com/vertical-cloud-lab/byu-vcl/pull/60#issuecomment-5049618448 | Proposed as "Fix A-HTTP", later used via maintenance runs. BYU's network blocks device-to-device traffic, so it needs a direct link. |
| sensors-actuators | Wireless color sensor (Pico W + AS7341) as an oversized OT-2 "tip" (`tipLength` 84), p300/p20 single gen2 | used | https://github.com/vertical-cloud-lab/opentrons/pull/2 | Sensor labware rebranded from AccelerationConsortium ac-dev-lab, picked up by the pipette. |

## ot2 (fork of Opentrons/ot2, OT-2 open hardware docs)

Why forked / was it run: forked 2026-06-05 to check whether OT-2/App updates caused the color-sensor labware "too tall" error filed as Opentrons/ot2#10 ([issue 1](https://github.com/vertical-cloud-lab/ot2/issues/1)). Run: documentation-only investigation. The longer-term fix was folded into the opentrons fork ([comment](https://github.com/vertical-cloud-lab/ot2/issues/1#issuecomment-4634335545)).

| category | item (tool/machine/software/sim) | status | evidence | note |
| --- | --- | --- | --- | --- |
| systems | OT-2 gantry Z clearance limit (`LabwareHeightError`) across robot software v4 to v9 | used | https://github.com/vertical-cloud-lab/ot2/pull/2 | Fixed hardware limit of ~96.3 mm against the 100 mm labware zDimension. Downgrading to v8.8.1 changed nothing. |
| sensors-actuators | Color-sensor labware redesign: zDimension ≤95 mm or replaceable nozzle on a fixed body | considered | https://github.com/vertical-cloud-lab/ot2/pull/2 | The recommended fix. A worn press-fit was also noted as a secondary mechanical issue. |

## partial_kgfn (fork of frazier-lab/partial_kgfn)

Why forked / was it run: forked 2026-05-02 to reproduce Buathong et al. 2024 (pKGFN, cost-aware BO of function networks) as a reference for the lab's multi-stage optimization ([issue 1](https://github.com/vertical-cloud-lab/partial_kgfn/issues/1)). Run: yes, paper-faithful on GitHub Actions. digital-alloy-lab spot-checked its own pKGFN against it ([digital-alloy-lab PR 14](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/14)), and byu-vcl's lab twin later ran BOFN and pKGFN arms.

| category | item (tool/machine/software/sim) | status | evidence | note |
| --- | --- | --- | --- | --- |
| simulation | pKGFN / BOFN (KGFN, EIFN, TSFN, EI, KG, Random) Bayesian optimization in BoTorch, AckleyS benchmark | used | https://github.com/vertical-cloud-lab/partial_kgfn/pull/2#issuecomment-4364452787 ; https://github.com/vertical-cloud-lab/partial_kgfn/pull/2#issuecomment-4407015991 ; https://github.com/vertical-cloud-lab/byu-vcl/pull/427 | All 210 cells (7 algorithms × 30 seeds) completed in run 16. pKGFN made ~127 iterations per seed. |
| simulation | GitHub Actions as batch compute (4 chained 6 h jobs with checkpoint resume) | used | https://github.com/vertical-cloud-lab/partial_kgfn/pull/2#issuecomment-4398060666 | Worked around the 6 h job cap. Earlier pKGFN seeds had timed out. |
| simulation | fast_pKGFN with a scalarized posterior mean (multi-output weighting) | considered | https://github.com/vertical-cloud-lab/partial_kgfn/issues/4 | Open decision from XZaitzeff on output weights and scales. |

## MaterialsInformatics (fork of sp8rks/MaterialsInformatics, University of Utah MSE 5540/6640 course)

Why forked / was it run: forked 2026-03-18 to add state-of-the-art lectures to the course, chosen from Edison literature searches ([issue 1](https://github.com/vertical-cloud-lab/MaterialsInformatics/issues/1)). Run: notebooks executed with output. This is teaching material, not lab hardware.

| category | item (tool/machine/software/sim) | status | evidence | note |
| --- | --- | --- | --- | --- |
| simulation | CHGNet universal ML interatomic potential (relaxation, EOS, binary screening; MACE-MP-0, Orb-v3 discussed) | used | https://github.com/vertical-cloud-lab/MaterialsInformatics/pull/2 ; https://github.com/vertical-cloud-lab/MaterialsInformatics/pull/2#issuecomment-4092958114 | Executed course notebook plus 14 Marp slides. Atomistic simulation, the only course-adjacent item here. |
| simulation | Active learning / UQ notebook (ensembles, conformal prediction, multi-fidelity BO) | used | https://github.com/vertical-cloud-lab/MaterialsInformatics/pull/2 | Bridges the course's BO content. The self-driving-labs lecture was kept as its own day. |

## CubOS (fork of Ursa-Laboratories/CubOS)

Why forked / was it run: forked 2026-11-10 to contribute the CubXL's magnetic stir module upstream, at Ursa's invitation (byu-vcl#133). PR 1 in the fork is the stirrer port onto current upstream ([PR 1](https://github.com/vertical-cloud-lab/CubOS/pull/1), [byu-vcl#133 comment](https://github.com/vertical-cloud-lab/byu-vcl/issues/133#issuecomment-6930284107)). Run: yes. The same code ran on CubXL hardware as a local patch, 2026-11-17 to 11-24 (old method names). The fork PR itself is still open.

| category | item (tool/machine/software/sim) | status | evidence | note |
| --- | --- | --- | --- | --- |
| systems | CubOS (G-code self-driving-lab software) on the CubXL gantry: deck-mounted instrument + `stir` protocol command | used | https://github.com/vertical-cloud-lab/CubOS/pull/1 ; https://github.com/vertical-cloud-lab/byu-vcl/pull/348#issuecomment-6995303671 | The 45-step protocol ran 45/45 twice on the CubXL. Core tests: 3818 passed (upstream had 3779). |
| sensors-actuators | CubXL magnetic stir module (rpm setpoint, measured rpm, stall flag) | used | https://github.com/vertical-cloud-lab/CubOS/pull/1 | Did not always turn: wiring faults and a weak start from rest, being fixed in hardware. |
| microcontrollers | PANDA Arduino Uno ("pawduino") stirrer firmware, commands `30`/`31` | used | https://github.com/vertical-cloud-lab/CubOS/pull/1 ; https://github.com/vertical-cloud-lab/byu-vcl/pull/348#issuecomment-6962539937 | The firmware patch lives in byu-vcl `cubos/firmware/panda-arduino-stirrer.patch`. One stirrer per Arduino. |
| comms | USB serial shared link (`PawduinoLink`, `/dev/ttyACM0` vs `by-id` path) | used | https://github.com/vertical-cloud-lab/CubOS/pull/1 | The capper, pipette and stirrer share one port. Mixing path styles opens the Uno twice and resets it. |

## Gaps

Course topics with **nothing** in this slice:

- **3d-input**: no 3D scanning, photogrammetry, depth camera, structured light or CT anywhere in these repos. The nearest items are 2-D imaging (plate time-lapse, lid camera) and the front page's SEM/EDS, which measures composition, not geometry.

Topics found only weakly or by hand:

- **cutting**: only hand scissors in the discussion-4 class exercise. No laser cutter, vinyl/knife cutter, waterjet or plasma.
- **machining**: no CNC mill, router or lathe, and no machine-shop work. The only item is the considered (unconfirmed) drilling of the OT-2 lid window.
- **pcb**: schematics and KiCad files from AI tools only (PCBSchemaGen; LaMAGIC topologies). No board was laid out, ordered (JLCPCB etc.), milled or soldered. CELUS, Quilter and DeepPCB were only considered.
- **forming-joining**: fasteners and tape, considered heat-set inserts and epoxy (CADSmith), and the induction furnace named on the front page. No molding, casting, thermoforming or welding.
- **circuits**: nothing measured on the bench (no scope or multimeter work). Only ngspice-simulated converter topologies (LaMAGIC), an AI-drawn doser bench-rig schematic, and potentiostats/driver boards that were only considered.
