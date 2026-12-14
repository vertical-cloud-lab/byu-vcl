# Multiphysics frameworks that combine the lab's simulation tools

For [#554](https://github.com/vertical-cloud-lab/byu-vcl/issues/554), following the simulation section of the
[HTMAA crosswalk](../README.md#4-simulation). Sterling asked:

> look into other frameworks that do multiphysics simulations that combine multiple of the above techniques together
> (and use edison and manual lit search). (CISE or something was one I think?)

"The above techniques" are the ones the lab already runs, each on its own: FEA (CalculiX), CFD (OpenFOAM, with
laserbeamFoam for LPBF keyholes), DEM (LIGGGHTS), melt-pool and alloy models (Eagar–Tsai, Thermo-Calc, pycalphad),
aqueous chemistry (PHREEQC), microscopy simulation (DTSA-II, EMsoft), physics engines (MuJoCo, PyChrono, Newton, DiffPD,
PolyFEM+IPC), circuits (ngspice) and Bayesian optimization (Ax/BoTorch).

**How this was put together (2026-12-14).** Four Edison literature searches, two at high effort (all four reports,
references and full trajectories are in [`edison/`](edison/)); a manual search of official sites, repositories and
software papers; and a search of every vertical-cloud-lab repo's issues, PRs and comments for each framework named
here, which turned up three coupled models the lab has already run, two of them last week.

## Short answer

- **"CISE" is preCICE** (Precise Code Interaction Coupling Environment, TU Munich and University of Stuttgart). It is
  a coupling library, not a solver: each code keeps running as it is, and preCICE swaps data at the shared surfaces or
  volumes, maps it between non-matching meshes, and iterates until both sides agree. It has official adapters for
  both OpenFOAM and CalculiX. **The lab has already used it twice, both last week:** the CNT growth cell
  (autonomous-cnt-growth PR 70) and the desktop LPBF FT-1 chamber (digital-alloy-lab PR 427). See [§1](#1-cise-is-precice-and-the-lab-has-already-run-it).
- **No framework couples all of our tools.** The field splits four ways ([§3](#3-the-frameworks)):
  1. *partitioned couplers* that join existing solvers (preCICE, MUSCLE3, FMI co-simulation);
  2. *monolithic multiphysics frameworks* that replace several solvers with one code (MOOSE, Elmer, Kratos,
     4C, FEniCSx, COMSOL);
  3. *purpose-built pairs* of exactly the codes we run: CFDEMcoupling (OpenFOAM + LIGGGHTS), Chrono::Electronics
     (Chrono + ngspice), porousMedia4Foam (OpenFOAM + PHREEQC), EOF-Library (Elmer + OpenFOAM);
  4. *one-way process chains*, mostly for metal AM: ExaAM and ORNL's Myna pass a melt pool's thermal history to a
     grain model and then to crystal plasticity.
- **Pairs of our own tools that a framework already joins, but we haven't coupled yet:** OpenFOAM + LIGGGHTS
  (CFDEMcoupling), PyChrono + ngspice (Chrono::Electronics), OpenFOAM + PHREEQC (porousMedia4Foam, GeoChemFoam), melt
  pool + CALPHAD + grains + EBSD (Myna/ExaAM with ExaCA, then EMsoft), Elmer + OpenFOAM for the induction furnace.
  [§2](#2-which-framework-joins-which-of-our-tools) has the full table and [§5](#5-suggestions) what looks worth doing.

## 1. "CISE" is preCICE, and the lab has already run it

Edison's high-effort search reached the same conclusion unprompted
([`coupling-frameworks/answer.md`](edison/coupling-frameworks/answer.md), last section). Nothing else fits: NSF's CISE
is a directorate, and CICE is LANL's sea-ice model.

| Run | What was coupled | Setup | What two-way coupling changed |
| --- | --- | --- | --- |
| **CNT growth cell**, autonomous-cnt-growth PR 70, ping J ([`simulation/coupled-cht/`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/64f055d/simulation/coupled-cht/README.md)) | OpenFOAM gas (`buoyantSimpleFoam`, 20 pseudo-steady iterations per 20 s window) against CalculiX on all 13 solid regions (49,412 nodes, cavity radiation); Cantera run on the computed field with its reaction heat fed back | preCICE 3.5.0, OpenFOAM adapter 1.4.0, CalculiX adapter 2.20, OpenFOAM v2412, in a Docker image; serial-implicit with IQN-ILS, nearest-neighbor mapping, at most 6 iterations per window | **A lot.** The coupon ran 13 K cooler than the CalculiX-only model assumed, and the viewport glass reached 7.9 MPa where a one-way map gave 4.6 MPa and would have passed it. Steady, explicit two-way coupling diverged; the transient coupling converged in every window. |
| **Desktop LPBF FT-1 chamber**, digital-alloy-lab PR 427, merged 2026-12-13 ([`coupled/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ee7a421/desktop-lpbf/fast-track/analysis/coupled/README.md)) | OpenFOAM v2406 argon flow against a 3D CalculiX bed (about 29 k elements); scripted fixed-point loops for the column model, box walls and window | preCICE 3.5.0, OpenFOAM adapter 1.4.0, `ccx_preCICE` 2.20; Robin–Robin exchange, 200 serial-explicit windows, 13–14 min per case; implicit IQN-ILS agreed with explicit to 0.01 K | **Little, as designed.** The substrate moved 0.5–1.2 K and everything else 2 K or less, so one-way is enough. Two-way mattered for the nozzle choice (each cools the plate differently) and with the box fan off (box air to the 45 °C hold, window ring to the 55 °C warning). |

Both runs asked the right question first (does two-way coupling change the answer?), got different answers, and
built the preCICE toolchain from scratch on a runner. That toolchain now exists twice, as a Dockerfile in
autonomous-cnt-growth and an `INSTALL.md` in digital-alloy-lab.

## 2. Which framework joins which of our tools

"Used" and "considered" come from the repo search ([§4](#4-what-the-lab-has-already-run-or-considered) has the links).

| Our tools, combined | Frameworks that do it | Coupling | Where the lab stands |
| --- | --- | --- | --- |
| CFD + FEA (OpenFOAM + CalculiX) | **preCICE**; also Kratos CoSimulation, MOOSE, Elmer, 4C (each replacing one or both codes) | partitioned, implicit (IQN-ILS) | **Used twice** (§1) |
| CFD + FEA + gas chemistry (+ Cantera) | Cantera in a scripted loop around the preCICE model; OpenFOAM–Cantera reacting-flow solvers ([Zhou 2022](https://doi.org/10.3390/aerospace9020102)) | operator splitting | **Used** (CNT cell, scripted) |
| CFD + DEM (OpenFOAM + LIGGGHTS) | **CFDEMcoupling** (frozen on OpenFOAM-6); Yade–OpenFOAM; Lethe and MFIX-Exa (own CFD); a research preCICE adapter for LIGGGHTS; OpenFOAM's own Lagrangian `DPMFoam`/MPPIC | unresolved, two-way | `DPMFoam` used and MFiX failed to install (powder-doser PR 196); CFDEMcoupling considered only |
| DEM + FEA | **4C**; MercuryDPM + oomph-lib; Kratos DEM–FEM; Chrono (DEM + FEA) | in one code, or partitioned | **Used once:** 4C's DEM–FEM coupling for an 11 mg dose landing on a compliant pan, stopped at 48 of 70 ms (powder-doser PR 196, run 18) |
| DEM + multibody / robot | **Project Chrono** (DEM-Engine with Chrono's multibody); Genesis, Newton (granular as MPM, not DEM); Isaac Sim and MATTERIX (PBD particles) | co-simulation | DEM-Engine run on ORC's P100s, and a MuJoCo model driving a LAMMPS DEM one way (both digital-alloy-lab PR 355); Isaac, MATTERIX and Newton tried on a CPU runner and failed or were toys (powder-doser PR 180) |
| Multibody + circuit (PyChrono + ngspice) | **Chrono::Electronics**; Modelica / FMI; Simscape (commercial) | sequential, two-way | Not yet; we run both halves |
| EM + heat + flow (induction furnace) | **Elmer** (EM, heat, circuits in one code); **EOF-Library** (Elmer + OpenFOAM); MOOSE electromagnetics; COMSOL (commercial) | monolithic, or explicit partitioned | Elmer named for eddy currents, not tested (digital-alloy-lab #323) |
| DEM powder bed → melt-pool CFD (LIGGGHTS → laserbeamFoam) | one-way: DEM particle positions written into OpenFOAM's initial fields (several published chains); FLOW-3D AM (commercial) | one-way | Both halves run separately |
| Melt pool → CALPHAD → grains → properties | **ExaAM** (AdditiveFOAM or Truchas → ExaCA → ExaConstit); **Myna** (3DThesis → AdditiveFOAM → ExaCA); MOOSE/MALAMUTE; Thermo-Calc AM module; DAMASK; PRISMS | one-way file hand-offs | Thermo-Calc AM-module results run for us by the vendor; AdditiveFOAM and ExaCA considered (digital-alloy-lab #317); DAMASK installed, solver failed (digital-alloy-lab PR 335) |
| Grains → microscopy (→ EMsoft) | ExaCA or DREAM.3D orientation maps into EMsoft for synthetic EBSD; Myna's paper compared ExaCA with measured EBSD | one-way | Not yet |
| CFD + aqueous chemistry (OpenFOAM + PHREEQC) | **porousMedia4Foam**, GeoChemFoam, muFlowReacT (OpenFOAM + PhreeqcRM); OpenGeoSys; GOLEM (MOOSE) + PHREEQC; MOOSE geochemistry | operator splitting | Not yet |
| FEA + heat + phase field + CALPHAD + geochemistry, in one code | **MOOSE** (with Thermochimica for CALPHAD) | monolithic, plus MultiApps | Named as "heavy", not tested (digital-alloy-lab #323) |
| Soft and tensegrity robots: FEM + contact + rigid bodies | PolyFEM+IPC, DiffPD, SOFA, MuJoCo flex, Chrono FEA | in one code | PolyFEM+IPC and DiffPD used (tensegrity-optimization PR 33) |
| Any of the above + BO | Ax/BoTorch around the coupled model; MUSCLE3, pyiron or AiiDA to run chains | outer loop | BO used throughout |

## 3. The frameworks

Versions and dates were read from each project's own releases page or repository on 2026-12-14. "Edison" marks a
claim taken from the Edison reports and not checked further.

### 3.1 Partitioned couplers: keep our solvers, swap data between them

| Framework | What it joins | Coupling | License, latest release | Fit for us |
| --- | --- | --- | --- | --- |
| **[preCICE](https://precice.org)** | Any solvers with an adapter. Official: OpenFOAM, CalculiX, FEniCS (legacy and FEniCSx), deal.II, code_aster, SU2, DUNE, DuMux, Nutils. Third-party: LIGGGHTS, MercuryDPM, Elmer, COMSOL, MBDyn, FEBio, LS-DYNA, OpenRadioss, Fluent. Also a [Micro Manager](https://precice.org/docs/tooling/micro-manager/) for many micro simulations under one macro model, and an [FMI runner](https://precice.org/docs/tooling/fmi-runner/) for Modelica-style FMUs | explicit or implicit (serial, parallel, multi), Aitken, IQN-ILS or IQN-IMVJ acceleration, waveform iteration; nearest-neighbor, nearest-projection or RBF mapping (RBF can run on GPUs through Kokkos since v3.4) | LGPL-3.0; v3.5.0, 2026-11-11 | **Already used.** The OpenFOAM adapter 1.4.0 supports ESI OpenFOAM up to v2606, so our v2506 is covered; the CalculiX adapter needs CalculiX 2.20. Five official tutorials couple OpenFOAM with CalculiX (FSI: `perpendicular-flap`, `elastic-tube-3d`, `breaking-dam-flexible-pillar-2d`; heat: `heat-exchanger`, `flow-over-heated-plate-two-meshes`). Whether the adapter loads inside laserbeamFoam is untested |
| **Chrono::preCICE** (new in [Project Chrono](https://github.com/projectchrono/chrono/tree/main/src/chrono_precice) 11) | Chrono multibody, FEA (flexible cables) and SPH as preCICE participants; a demo couples a Chrono flap mechanism to OpenFOAM, as in preCICE's quickstart | preCICE ≥ 3.0 | BSD-3; in 11.0.0-beta.2 (2026-11-25), not in 10.0.0 | The first route from a robot-style multibody engine into our preCICE stack. C++ only so far: PyChrono doesn't wrap it. No preCICE adapter exists for MuJoCo, PyBullet or Newton |
| **LIGGGHTS adapter for preCICE** ([Walloner 2025](https://doi.org/10.18419/opus-17230), [code](https://github.com/r-walloner/Flexible-mesh-particle-coupling-with-preCICE)) | LIGGGHTS particles in an OpenFOAM flow (unresolved CFD–DEM) | preCICE's experimental just-in-time mapping (v3.2+) | thesis code (Stuttgart, 2025); license not checked | Research code; it would put LIGGGHTS on the same coupler as OpenFOAM and CalculiX |
| [MUSCLE3](https://github.com/multiscale/muscle3) | Any multiscale components you wrap (Python, C++, Fortran) | message passing between components, for scale-separated models | Apache-2.0; 0.11.0, 2026-10-18 | Not for tight interface coupling; a way to run a DEM → continuum or melt pool → grains chain |
| [MaMiCo](https://github.com/HSU-HPC/MaMiCo) | Molecular dynamics (LAMMPS, ls1 mardyn) with CFD (OpenFOAM, Lattice Boltzmann) | explicit two-way, overlapping domains | BSD-3; no releases, active (last commit 2026-10-04) | Only if CNT growth needs MD coupled to flow |
| FMI co-simulation: [OMSimulator](https://github.com/OpenModelica/OMSimulator), [libcosim](https://github.com/open-simulation-platform/libcosim), [PythonFMU](https://github.com/NTNU-IHB/PythonFMU) | Models packaged as FMUs: Modelica drives, circuits, controllers; Python code wrapped as an FMU | a master steps each FMU; FMI doesn't define the master algorithm | FMI 3.0.2 (2024-11-27); libcosim MPL-2.0, 0.11.2 (2026-05-18); OMSimulator OSMC-PL | System models (motor, driver, heater, controller) next to a field solver, through preCICE's FMI runner or Chrono::FMI |
| Commercial: [Ansys System Coupling](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/sysc_ug/sysc_ug.html), [MpCCI](https://www.mpcci.de/en/mpcci-software/mpcci-couplingenvironment.html), SIMULIA Co-simulation Engine | Fluent, Mechanical, Maxwell, Rocky DEM, FMUs (Ansys); Abaqus, Fluent, OpenFOAM, STAR-CCM+ (MpCCI) | partitioned two-way | paid licenses | Reference points only; the lab uses none of these codes |

### 3.2 Monolithic frameworks: one code, many physics

| Framework | Physics in the one code | License, latest release | Fit for us |
| --- | --- | --- | --- |
| **[MOOSE](https://github.com/idaholab/moose)** (INL) | Solid mechanics, heat transfer, Navier–Stokes, phase field, chemical reactions, geochemistry, electromagnetics, porous flow, contact; MultiApps run sub-models inside it with fixed-point iterations. CALPHAD through [Thermochimica](https://github.com/ORNL-CEES/thermochimica). Apps: **MALAMUTE** (laser melting, welding, field-assisted sintering), Hippo (OpenFOAM-10 for heat transfer only) | LGPL-2.1; tag `2026-09-25-release`. Papers: [2.0](https://doi.org/10.1016/j.softx.2022.101202), [3.0](https://doi.org/10.1016/j.softx.2024.101690), [4.0](https://doi.org/10.1016/j.softx.2025.102264) | The one open framework that could hold heat, stress, phase field, CALPHAD and chemistry together. Gaps: Thermochimica reads ChemSage `.dat` files, not the TDB files pycalphad and Thermo-Calc use; the geochemistry module has no Pitzer model yet, so PHREEQC stays for the precipitation plate. Heavy to build; ORC would host it |
| **[Elmer](https://github.com/ElmerCSC/elmerfem)** (CSC) | Structures, fluids, heat, electromagnetics, acoustics; lumped circuits (R, L, C, sources, coils) through CircuitsAndDynamics and [`elmer_circuitbuilder`](https://github.com/ElmerCSC/elmer_circuitbuilder) | GPL-2.0 / LGPL-2.1 (solver); 26.2, 2026-04-28 | The induction furnace: coil circuit, eddy currents and heating in one model. [EOF-Library](https://github.com/jvencels/EOF-Library) ([Vencels 2019](https://doi.org/10.1016/j.softx.2019.01.007), GPL-3.0) adds OpenFOAM for the melt's flow; a third-party preCICE adapter also exists. No link to ngspice |
| **[Kratos](https://github.com/KratosMultiphysics/Kratos)** (CIMNE) | FEM structures, CFD, DEM, PFEM, MPM, SPH; DEM–FEM (`DemStructuresCoupling`), CFD–DEM (`SwimmingDEM`), thermal DEM; its CoSimulationApplication couples outside codes through CoSimIO | BSD-4; v10.4.4, 2026-10-06 | Would replace LIGGGHTS and CalculiX rather than join them ([Flores 2023](https://doi.org/10.1007/s40571-023-00558-1)) |
| **[4C](https://github.com/4C-multiphysics/4C)** (TU Munich and others; formerly BACI) | Solid and fluid mechanics, FSI (partitioned and monolithic), scalar transport, chemical reactions, particle methods including DEM–FEM | LGPL; open-sourced in [2025](https://www.unibw.de/imcs-en/news/open-source-release-of-4c-a-comprehensive-multi-physics-simulation-framework) | **Already run, coupled:** DEM–FEM for a dose hitting a compliant pan ([powder-doser PR 196, run 18](https://github.com/vertical-cloud-lab/powder-doser/blob/b75f661/docs/physics-simulations/runs/dem-fem-coupling/README.md)), from a 9.7 GB Docker image |
| [FEniCSx](https://github.com/FEniCS/dolfinx), [Firedrake](https://www.firedrakeproject.org), [deal.II](https://github.com/dealii/dealii) | Whatever coupled PDEs you write | LGPL-3.0+ (DOLFINx 0.12.0, 2026-12-11; Firedrake 2026.10.0), Apache-2.0 or LGPL (deal.II 9.8.0, 2026-08-09) | Toolkits, not packaged physics. FEniCSx and deal.II have official preCICE adapters (the FEniCSx one targets DOLFINx 0.10). We already use scikit-fem for the same kind of work |
| [DuMux](https://github.com/dumux/dumux), [OpenGeoSys](https://github.com/ufz/ogs) | Porous-media flow and transport, poromechanics (DuMux); thermo-hydro-mechanical-chemical processes with **PHREEQC built in** (OpenGeoSys) | GPL-3.0+, 3.10.0 (2025-04-07); BSD-3, 6.5.9 (2026-09-17) | Subsurface codes. OpenGeoSys is the most direct open way to run PHREEQC inside a transport model |
| Commercial: COMSOL ([6.4](https://www.comsol.com/release/6.4), 2025-11; [v2027](https://www.comsol.com/release/v2027), 2026-12-08) | Everything above in one GUI; 6.4 added a DEM granular-flow module and a GPU direct solver | paid, per-module | The lab uses no commercial FEA or CFD; COMSOL is the usual reference when reviewers ask |

### 3.3 Particles with fluids, structures and robots

Two different things go by "particles" here. Engineering DEM resolves every contact and can be calibrated against a
powder; robotics engines (Genesis, Newton, Isaac Sim) mostly treat sand or powder as a continuum (MPM) or as
position-based particles, which look right but aren't calibrated contact models
([Edison](edison/particles-robots/answer.md)).

| Framework | What it joins | Coupling | GPU | License, latest release | Fit for us |
| --- | --- | --- | --- | --- | --- |
| **CFDEMcoupling** ([PUBLIC](https://github.com/CFDEMproject/CFDEMcoupling-PUBLIC), [PFM fork](https://github.com/ParticulateFlow/CFDEMcoupling-PFM)) | OpenFOAM + LIGGGHTS: fluid forces on grains, and the grains' drag back on the flow; heat and species transfer | unresolved (volume-averaged) or resolved (immersed boundary), two-way | no | GPL-3.0+; 3.8.1 (2025-07-03), frozen | **Won't build against our OpenFOAM.** It is pinned to the Foundation's OpenFOAM-6 and LIGGGHTS 3.8.0, and its README says it will not be updated; the JKU fork is on OpenFOAM-6 too. Using it means a separate OpenFOAM-6 build. The commercial successor is Aspherix (DCS Computing) |
| **[Yade](https://yade-dem.org/doc/FoamCoupling.html)** + OpenFOAM ([Angelidakis 2024](https://doi.org/10.1016/j.cpc.2024.109293)) | DEM + CFD, including free-surface `interFoam` | unresolved, two-way over MPI | no | GPL-2.0+; 2026.1.0 (2026-01-21) | The open CFD–DEM closest to our OpenFOAM: ESI v2006–v2312 and Foundation 10/11 are supported, v2506 untested. Yade already ran doser cases (powder-doser PR 196) |
| **[Lethe](https://github.com/chaos-polymtl/lethe)** ([Alphonius 2026](https://doi.org/10.1016/j.cpc.2025.109880)) | CFD, DEM, and unresolved and resolved CFD–DEM in one deal.II code | in one code | no | Apache-2.0 or LGPL-2.1+; v1.2.0 (2026-09-01) | Would replace OpenFOAM and LIGGGHTS for powder-in-fluid problems; named as a melt-pool option in digital-alloy-lab PR 238 |
| [MFiX](https://mfix.netl.doe.gov) and MFIX-Exa (NETL; [Musser 2021](https://doi.org/10.1177/10943420211009293)) | Its own CFD with DEM, coarse-grained particles or particle-in-cell | unresolved, two-way, one code | MFIX-Exa only (NVIDIA, AMD, Intel; spheres only) | no license file: free after registration, no redistribution, export limits; 26.1.4 (2026-11-20), MFIX-Exa 26.12 (2026-12-11) | MFiX failed to install on a runner (powder-doser PR 196); MFIX-Exa would run on ORC. Don't vendor it into a public repo |
| **[Project Chrono](https://projectchrono.org)** ([DEM-Engine paper](https://doi.org/10.1016/j.cpc.2024.109196)) | Multibody and FEA together; SPH fluid and FSI (Chrono::FSI); GPU DEM (Chrono::DEM and the separate [DEM-Engine](https://github.com/projectchrono/DEM-Engine)); peridynamics; FMI; now preCICE | in one code; DEM-Engine co-simulates with Chrono's multibody through meshes | DEM-Engine and FSI-SPH need a GPU | BSD-3; 10.0.0 (2026-04-07), 11.0.0-beta.2 (2026-11-25); DEM-Engine 3.2.0 (2026-11-29, `pip install deme[cuda12]`) | **DEM-Engine already runs on ORC** (digital-alloy-lab PR 355) and PyChrono already ran tensegrity. No DEM-Engine ↔ SPH coupling exists; Chrono's developers said in 2025 it would need funding |
| [MercuryDPM](https://www.mercurydpm.org) + oomph-lib ([Cheng 2023](https://doi.org/10.1016/j.cma.2022.115651)) | DEM + FEM solids (surface coupling; volume coupling on a branch) | partitioned | no | BSD-3; v1.0.1 (2026-09-15) | MercuryDPM already ran a doser orifice case; also has a preCICE adapter |
| Kratos `SwimmingDEM`, `DemStructuresCoupling` | CFD–DEM, DEM–FEM | in one code | no | BSD-4 (see §3.2) | Replacement rather than coupling |
| OpenFOAM `DPMFoam` / `MPPICFoam` | Lagrangian parcels in OpenFOAM's own solvers | two-way, parcels not contacts | no | GPL | **Used** in place of MFiX (powder-doser PR 196) |
| [Genesis World](https://github.com/Genesis-Embodied-AI/genesis-world) (renamed from Genesis) | Rigid robots + MPM + SPH/PBD particles + FEM + IPC contact, through three couplers | in one engine | CUDA, ROCm, Metal, Vulkan, or CPU | Apache-2.0; 1.5.1 (2026-12-11) | Considered as a twin plug-in (robot-arms PR 77); runs on a CPU for development |
| [Newton](https://github.com/newton-physics/newton) + Warp (Linux Foundation) | Swappable solvers: MuJoCo Warp, Featherstone, XPBD, VBD, implicit MPM for granular and elasto-plastic material | in one engine; MPM ↔ robot two-way in Isaac Lab 3.0 (experimental) | NVIDIA, CPU fallback | Apache-2.0; Newton 1.9.0 (2026-12-10), Warp 1.20.1, MuJoCo Warp 4.1.0 | Ran on tensegrity; its granular example is MPM, not DEM (powder-doser PR 180). Robot-on-sand coupling now exists off the shelf on a GPU. `warp.sim` was removed in Warp 1.10, so old Warp code has to move to Newton |
| Isaac Sim 6.2 / [Isaac Lab](https://github.com/isaac-sim/IsaacLab) 3.0, PhysX 5; MATTERIX on top | Robots, rigid and FEM-deformable bodies, position-based particles for powders and liquids; a Newton backend with MPM | in one engine | particles are GPU-only | Isaac Lab BSD-3; PhysX Apache-2.0; Isaac Sim's own license | Particles refused to run on a CPU runner (powder-doser PR 180); ORC is the place to try again |
| [SOFA](https://github.com/sofa-framework/sofa), [Drake](https://github.com/RobotLocomotion/drake), MuJoCo flex | Soft-body FEM with robots (SOFA); hydroelastic contact, experimental FEM deformables (Drake); elasto-plastic flex objects (MuJoCo, since 4.0) | in one engine | SOFA through a CUDA plugin; MuJoCo through MJX/MuJoCo Warp | LGPL-2.1+ (v26.06.00); BSD-3 (v1.59.0); Apache-2.0 (4.1.0) | **MuJoCo 4.0 removed the `cable` plugin and `composite` and stiffened flex models; check the lab's twins before upgrading.** MuJoCo has no fluid solver |

**What has been validated for our kinds of powder problem.** Little, and none of it for fine cohesive powder across
dosing, spreading and atomization together:

- *Auger dosing:* a LIGGGHTS vertical-auger calibration matched repose angle, density and mass flow to 0.87 % on
  average, for **non-cohesive** powder; cohesive powder was left for later ([Kassem 2021](https://doi.org/10.14356/kona.2021010)).
  For a cohesive powder (cocoa), MercuryDPM's screw doser came within 9 % of the measured dose mass after calibrating
  friction and cohesion, with particles scaled up more than 10×, and overpredicted arching
  ([Imole 2016](https://doi.org/10.1016/j.powtec.2015.07.051)). Our own LIGGGHTS twin gave 105 mg/rev against
  105 ± 11 measured, uncalibrated (powder-doser PR 180).
- *Spreading:* scraper experiments plus DEM, with packing density checked against experiment
  ([Chen 2019](https://doi.org/10.1016/j.actamat.2019.08.030)); MercuryDPM's cohesive Ti-6Al-4V studies have no matched
  recoating experiment ([Shaheen 2020](https://doi.org/10.48550/arXiv.2007.10125)); the 2024 cross-code DEM benchmark
  has no experiments at all ([Dosta 2024](https://doi.org/10.1016/j.cpc.2023.109066)).
- *Robots dosing powder:* Isaac Sim's position-based particles, calibrated on repose angle by Bayesian inference, let a
  real Franka arm dispense to 2.12 ± 1.53 mg, against 6.11 ± 3.92 mg without calibration
  ([Radulov 2025, preprint](https://doi.org/10.48550/arXiv.2506.03896)). Chrono's DEM-Engine with a rover model agreed
  only qualitatively with lunar-soil slip tests ([Zhang 2024](https://doi.org/10.1007/s00366-023-01921-9)).
- *Atomization:* gas atomization is a gas–liquid interface problem, not DEM; a coupled level-set/VOF model predicted
  particle sizes within about 5 % ([Du 2024](https://doi.org/10.3390/met14101124)). **But our rePowder is an
  ultrasonic atomizer**, which makes powder by cavitation on a vibrating plate
  ([Priyadarshi 2024](https://doi.org/10.1016/j.addma.2024.104033) imaged it, without a model), so gas-atomization CFD
  doesn't carry over, and no validated simulation of ultrasonic metal atomization turned up.

### 3.4 Metal AM: melt pool → grains → properties

No framework runs all of DEM spreading, melt-pool CFD, a fast thermal model, CALPHAD, grains, part-scale stress and
crystal plasticity in one tightly coupled model ([Edison](edison/am-process-chains/answer.md)). What exists are
one-way chains that pass files: a thermal history goes to a grain model, the grains to crystal plasticity. They are
built from open codes, and most of the links are ones we can make.

| Code or chain | What it does in the chain | Hand-off | Validation | License, latest release | Fit for us |
| --- | --- | --- | --- | --- | --- |
| **ExaAM** (DOE Exascale Computing Project; [Turner 2022](https://doi.org/10.1177/10943420211042558)) | Melt pool (AdditiveFOAM or Truchas) → grains ([ExaCA](https://github.com/LLNL/ExaCA)) → crystal plasticity ([ExaConstit](https://github.com/LLNL/ExaConstit)) → part-scale stress (Diablo, not open) | one-way files; the part model gets constitutive laws back | the whole chain on AM-Bench 2018 IN625: mean yield within 5 %, stress at 5 % strain within 10 %, grains only qualitatively ([IJHPCA 2025](https://doi.org/10.1177/10943420251404105)) | ExaCA MIT, 2.1.0 (2025-10-22); ExaConstit BSD-3, v0.10.1 (2026-10-21); Truchas BSD, 26.11 (2026-10-08) | The reference chain. ExaCA needs one GPU per case: one ORC L40S node |
| **[Myna](https://github.com/ORNL-MDF/myna)** (ORNL; [Knapp 2025](https://doi.org/10.1016/j.commatsci.2025.114094)) | Runs 3DThesis → AdditiveFOAM → ExaCA from build data, plus adamantine, MOOSE creep and RVE extraction; cheap screening picks where to spend CFD | one-way files, Python steps | 54 3DThesis + 78 AdditiveFOAM + 3 ExaCA runs against EBSD of 316L; texture missed (single-phase solidification, fixed in ExaCA 2.1) | BSD-3; 1.1.0 (2025-04-09), main active this month | The workflow to copy |
| [AdditiveFOAM](https://github.com/ORNL/AdditiveFOAM) ([JOSS](https://doi.org/10.21105/joss.07770)) | Heat transfer with optional Marangoni flow and moving sources; no keyhole | writes ExaCA's `x,y,z,tm,tl,cr` file natively | AM-Bench 2018 IN625, through ExaCA | GPL-3.0; 2.0.0 (2026-08-31) | **Needs the Foundation's OpenFOAM-14**; our laserbeamFoam builds on ESI v2506, so it would be a second install or a container |
| [3DThesis](https://github.com/ORNL-MDF/3DThesis) | Semi-analytic moving Gaussian source (the Eagar–Tsai family), giving G, V and cooling rate | writes an ExaCA-ready format | used inside Myna | BSD-3; 4.0.0 (2025-05-29) | A drop-in for our Eagar–Tsai sweeps that ExaCA can read |
| **laserbeamFoam → ExaCA** ([Kanak et al., preprint](https://arxiv.org/abs/2511.15725)) | Keyhole VOF CFD's thermal history, interpolated onto the finer CA grid | one-way | Al6061 keyholes; AM-Bench 2018-02 IN625 grains | laserbeamFoam GPL-3.0 (V3.1, 2026-03-17), ExaCA MIT | **Our CFD already feeds ExaCA in someone else's work.** We need an exporter, not a new solver |
| DEM → melt pool: LIGGGHTS → OpenFOAM ([Katagiri 2024](https://doi.org/10.3390/jmmp8020071)); DEM ↔ CFD → CA → crystal plasticity ([Yan 2018](https://doi.org/10.1016/j.cma.2018.05.004)); DEM → SPH → phase model ([Cummins 2021](https://doi.org/10.3390/met11060858)) | A spread powder layer becomes the melt-pool model's starting metal | one-way (Yan swaps surfaces each layer) | experimental comparisons in each paper | open codes, custom glue | Both our halves exist: LIGGGHTS spreading and laserbeamFoam |
| MOOSE + [MALAMUTE](https://github.com/idaholab/malamute) ([Pitts 2024](https://doi.org/10.1016/b978-0-323-91152-8.00009-0)) | Laser melting with level set or ALE, phase-field grain growth in the heat-affected zone, element-activation thermomechanics | in one framework (MultiApps) | DED single tracks and walls | LGPL-2.1; no releases | The monolithic alternative |
| [OpenAM-SimCCX](https://doi.org/10.3390/ma18214990) | Part-scale CalculiX thermomechanics with element activation through user subroutines | – | AlSi10Mg distortion, RMS 0.255 mm against 0.193–0.365 mm measured | a 2025 paper; data on Figshare | **CalculiX and AlSi10Mg, both ours**, for residual stress and distortion |
| Crystal plasticity: [DAMASK](https://damask-multiphysics.org), ExaConstit, [PRISMS-Plasticity](https://github.com/prisms-center/plasticity) | RVE → stress–strain, anisotropy | reads DREAM.3D, SPPARKS, Neper, ExaCA RVEs | – | DAMASK AGPL-3.0, v3.1.0; PRISMS LGPL | DAMASK's solver failed for us at HDF5 initialization (digital-alloy-lab PR 335) |
| Grains → microscopy: [EMsoft](https://github.com/EMsoft-org/EMsoft), DREAM3D-NX, MTEX | Simulated EBSD patterns from a grain map's Euler angles | ExaCA writes Euler maps for MTEX; EMsoft's EBSD program takes a Bunge Euler list | – | EMsoft BSD-3 | **Closes the loop on our own SEM/EBSD** (caliber), which we already simulate with EMsoft |
| Phase field with CALPHAD: [PRISMS-PF](https://github.com/prisms-center/phaseField), [OpenPhase](https://github.com/icams/openphase), MICRESS with live Thermo-Calc data (MICRESS_TQ), [SPPARKS](https://spparks.github.io) (kinetic Monte Carlo) | Solidification microstructure, segregation | files | MICRESS has an LPBF example | PRISMS-PF LGPL, v4.0.1; OpenPhase GPL-3.0 academic; MICRESS commercial; SPPARKS GPL | Finer than ExaCA; only if dendrite-scale segregation matters |
| Commercial: Thermo-Calc AM Module (2026b), FLOW-3D AM, Ansys Additive, Simufact Additive, Netfabb | CALPHAD properties in an FEM melt pool, with G/R and CET maps (Thermo-Calc); DEM spreading plus VOF melt pool (FLOW-3D); part-scale distortion (the rest) | inside each tool | various | paid | **We have AM-module results run for us by Thermo-Calc**; the module is a separate license from TC-Python and predicts no grain structure |

Two facts to carry into any chain. Leaving melt flow and vaporization out of a conduction model put the
solidification cooling rate about 100 % off on AM-Bench IN625 tracks
([Gan 2019](https://doi.org/10.1007/s40192-019-00130-x)), so calibrate Eagar–Tsai or 3DThesis against laserbeamFoam
before sweeping with Ax/BoTorch. And [NIST AM-Bench](https://www.nist.gov/ambench) (2018, 2022, 2025 cycles) is the
public data every chain above validates against.

### 3.5 Chemistry with transport

PHREEQC is the chemistry engine most often embedded in transport codes, through its PhreeqcRM and IPhreeqc libraries.
All of these split each step into transport, then chemistry (operator splitting), rather than solving both at once
([Edison](edison/chemistry-circuits/answer.md), part A).

| Framework | What it joins | Coupling | Reuses our `pitzer.dat`? | License, latest release | Fit for us |
| --- | --- | --- | --- | --- | --- |
| **[PhreeqcRM](https://github.com/usgs-coupled/phreeqcrm)** ([Parkhurst 2015](https://doi.org/10.1016/j.advwatres.2015.06.001)) | PHREEQC as a library inside any transport code; Python, C, C++, Fortran, with a BMI + YAML interface and MPI | operator splitting, one reaction step per cell | yes (it is PHREEQC) | USGS public domain + BSD-3; 3.9.0 (2026-05-14) | **The cheapest coupled route for the precipitation plate:** wrap a diffusion or mixing model of a well around the PHREEQC input we already have, as [mf6rtm](https://doi.org/10.21105/joss.11173) does for MODFLOW 6 |
| **[porousMedia4Foam](https://github.com/csoulain/porousMedia4Foam)** ([Soulaine 2021](https://doi.org/10.1016/j.envsoft.2021.105199), [Pavuluri 2022](https://doi.org/10.1007/s11242-022-01860-x)) | OpenFOAM (Darcy or Darcy–Brinkman–Stokes) + PHREEQC through a bundled PhreeqcRM; minerals update porosity and permeability | Strang splitting, non-iterative; benchmarked against MIN3P and TOUGHREACT | yes | OpenFOAM's terms; no releases, last push 2025-01-21 | Our OpenFOAM and our PHREEQC as one model, but tested only on the Foundation's OpenFOAM 11, not our ESI v2506 |
| [GeoChemFoam](https://github.com/GeoChemFoam/GeoChemFoam) ([Maes 2021](https://doi.org/10.1007/s11242-021-01661-8)) | Pore-scale multiphase OpenFOAM + PHREEQC | sequential splitting | unverified | GPL-3.0; 5.2 (pushed 2026-09-01) | Targets ESI v2212, the closest to our v2506 |
| [OpenGeoSys](https://github.com/ufz/ogs) | Thermo-hydro-mechanical FE + component transport + PHREEQC (IPhreeqc) | operator splitting, non-iterative | unverified | BSD-3; 6.5.9 (2026-09-17) | Subsurface-oriented |
| MOOSE geochemistry ([Wilkins 2021](https://doi.org/10.21105/joss.03314)); GOLEM + PHREEQC ([Lucia 2026](https://doi.org/10.5194/adgeo-67-117-2026)) | MOOSE's own geochemistry with PorousFlow; or a MOOSE app calling PHREEQC through MultiApps | split, non-iterative or iterated | **no:** B-dot activities only, no Pitzer | LGPL-2.1; rolling | Not for our brines |
| [Reaktoro](https://github.com/reaktoro/reaktoro) + Firedrake or FEniCS ([Damiani 2020](https://doi.org/10.1007/s10596-019-09919-3)); [EchemFEM](https://github.com/LLNL/echemfem) ([JOSS](https://doi.org/10.21105/joss.06531)) | Reaktoro equilibrium and kinetics with FE transport; EchemFEM's Nernst–Planck, porous electrodes and flow, also in Firedrake | splitting (Reaktoro); one FE system (EchemFEM) | yes: Reaktoro ships `pitzer.dat` and a Pitzer model based on PHREEQC's | LGPL-2.1, v2.13.0 (2025-03-07); MIT, no releases | Reaktoro + EchemFEM in Firedrake would be a precipitation-plus-electrochemistry stack (the CubXL has a potentiostat); nobody has built it |
| OpenFOAM + Cantera ([Zhou 2022](https://doi.org/10.3390/aerospace9020102); EBI-DNS; [DeepFlame](https://github.com/deepmodeling/deepflame-dev)) | Gas-phase reacting flow with Cantera's mechanisms and transport | chemistry integrated per step (Strang splitting, CVODE, or a neural net in DeepFlame) | – | Cantera BSD-3, 3.2.0 (2025-11-18); DeepFlame GPL-3.0 | What the CNT model does by script; each targets a different OpenFOAM (EBI-DNS: ESI v2312/v2406) |
| [PyBaMM](https://github.com/pybamm-team/PyBaMM) | Battery electrochemistry with thermal and degradation models | one DAE system | – | BSD-3; 26.12.0.0 (2026-12-08) | Only if batteries come up |
| Commercial: COMSOL Electrochemistry, iCP (COMSOL + PHREEQC) | Nernst–Planck, Butler–Volmer, CV, EIS with flow and heat; COMSOL's newest release (v2027, 2026-12-08) adds precipitation–dissolution | in one code; iCP splits | iCP uses PHREEQC | paid | Reference only |

**The OpenFOAM version is the main obstacle** to every OpenFOAM-based coupling in this note. We run ESI v2506 (laserbeamFoam) and the
preCICE runs used ESI v2406 and v2412; porousMedia4Foam wants Foundation 11, AdditiveFOAM Foundation 14, CFDEMcoupling
Foundation 6, GeoChemFoam ESI v2212. Expect a port or a second OpenFOAM in a container for each.

### 3.6 Circuits with mechanics, heat and fields

| Framework | What it joins | Coupling | License, latest release | Fit for us |
| --- | --- | --- | --- | --- |
| **Chrono::Electronics** ([Reato 2025](https://doi.org/10.1007/s11044-025-10075-z), [Reato 2026](https://doi.org/10.1109/jmmct.2026.3683328)) | Project Chrono multibody + ngspice (through PySpice): motion sets circuit parameters, circuit currents come back as forces and torques. Validated on a brushed DC motor on a dynamometer and a PWM-driven slider-crank, against Simscape | sequential, two-way; ngspice takes about 1e-7 s steps inside Chrono's 1e-3 s step | described as open source; not a module in Chrono's main repository, and where the code lives is unconfirmed | **Joins PyChrono and ngspice, both ours** |
| [ngspice](https://ngspice.sourceforge.io/shared.html) shared library (ours) | Our SPICE called step by step: `external` voltage and current sources are read through a callback every time step; `d_cosim` runs Verilator, Icarus or GHDL logic | lockstep, in one process | BSD; ngspice-47 (2026-08-11) | Enough to put ngspice in any loop we write, including a preCICE participant; no FMU export found |
| [Xyce](https://github.com/Xyce/Xyce) ([Russo 2018](https://doi.org/10.2172/1481564)) | Sandia's parallel SPICE + field codes; an external device returns residuals and Jacobians inside Xyce's Newton solve; Python and mixed-signal interfaces | tight (inside the circuit's Newton loop) | GPL-3.0; 7.10 (2025) | The tightest open field–circuit coupling |
| **Elmer** circuits ([`elmer_circuitbuilder`](https://github.com/ElmerCSC/elmer_circuitbuilder)) | Voltage- or current-driven circuits with R, L, C and massive, stranded or foil coils, built into the magnetodynamics solve | in one code | GPL-2.0 / LGPL-2.1; 26.2.1 (2026-04-29) | **The induction furnace.** Elmer's own tutorials include "Induction heating of a graphite crucible" ([ElmerTutorials.pdf](https://nic.funet.fi/index/elmer/doc/ElmerTutorials.pdf)); our furnace has a two-piece graphite crucible |
| [OpenModelica](https://github.com/OpenModelica/OpenModelica) + Modelica Standard Library | One equation-based model across electrical, magnetic, mechanical and thermal domains: power converters, SPICE3 devices, a solenoid-actuator example; exports FMUs | monolithic, or FMU co-simulation | OSMC-PL, 1.27.2 (2026-10-30); MSL BSD-3, 4.1.0 | System-level twins (drive, heater loop); as an FMU it reaches OpenFOAM and CalculiX through preCICE's FMI runner, but only as scalars at one vertex |
| Commercial: Simscape (R2026b), Ansys Twin Builder (2026 R1) | Circuits, drives, mechanics, heat in one tool; reduced-order models from 3D solvers (Twin Builder) | in one tool | paid | Reference only |

### 3.7 Orchestration: chaining simulators one way, and putting them in a BO loop

| Layer | What it does | License, latest release | Fit for us |
| --- | --- | --- | --- |
| [Myna](https://github.com/ORNL-MDF/myna) | Runs AM simulation steps from build data (see §3.4) | BSD-3; 1.1.0 | The model for an AM chain |
| [AiiDA](https://www.aiida.net) with `aiida-shell` ([Huber 2020](https://doi.org/10.1038/s41597-020-00638-4)) | Provenance-tracked workflows; `aiida-shell` runs unmodified executables | MIT; 2.9.4 (2026-10-22) | A PHREEQC → OpenFOAM → CalculiX chain with full provenance, which ORC's archiving rules ask for |
| [pyiron](https://github.com/pyiron) | Materials workflows; `pyiron_workflow` wraps Python functions as nodes | BSD-3; pyiron_workflow 0.20.3 | Mostly atomistic |
| FireWorks / atomate2 | Database-backed workflow graphs | BSD; 2.1.4 / 0.1.8 | VASP-centered |
| MUSCLE3 | Concurrent multiscale submodels (§3.1) | Apache-2.0; 0.11.0 | Each code must be modified to send and receive |
| Ax and BoTorch (ours) | A simulator and the real system in one optimization: Ax's `MultiTypeExperiment`, BoTorch's multi-fidelity GP and knowledge gradient | MIT; Ax 1.3.1, BoTorch 0.18.1 | **Puts any coupled model above next to the experiment**, with the simulation as a cheap fidelity. The self-driving-lab-demo multi-task notebook imports `get_MTGP` from a module Ax has since removed, so it needs porting first |

## 4. What the lab has already run or considered

From a search of every vertical-cloud-lab repo's issues, PRs and comments (2026-12-14). Only coupled frameworks, and
the single-physics codes that a coupled run would build on, are listed.

| Framework or code | Status | Where |
| --- | --- | --- |
| preCICE 3.5.0 (OpenFOAM ↔ CalculiX) | **used**, twice | [autonomous-cnt-growth PR 70](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/70#issuecomment-7659535301), [digital-alloy-lab PR 427](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/427) |
| OpenFOAM `chtMultiRegionSimpleFoam` (gas and 13 solids in one solver, with radiation) | **used** | [autonomous-cnt-growth PR 70](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/64f055d/simulation/coupled-cht/README.md) |
| Cantera on the CFD field, reaction heat fed back | **used** (scripted loop) | same |
| OpenFOAM `DPMFoam` (Lagrangian particles in gas) | **used**, in place of MFiX | [powder-doser PR 196](https://github.com/vertical-cloud-lab/powder-doser/pull/196) |
| Chrono DEM-Engine (GPU DEM) | **used**, on ORC P100s, against coarse-grained LAMMPS | [digital-alloy-lab PR 355](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/355#issuecomment-7643061445) |
| 4C DEM–FEM (a dose landing on a compliant pan; 0.38 mm sag at 28 ms, stopped at 48 of 70 ms) | **used**, coupled, partial | [powder-doser PR 196, run 18](https://github.com/vertical-cloud-lab/powder-doser/blob/b75f661/docs/physics-simulations/runs/dem-fem-coupling/README.md) |
| LIGGGHTS, LAMMPS, Yade, MercuryDPM, LMGC90, Taichi, GrainLearning, a graph network simulator | **used**, one physics at a time, in the doser's survey of 11 codes | [powder-doser PR 196](https://github.com/vertical-cloud-lab/powder-doser/pull/196) |
| MuJoCo model of the stage, arm, hopper and vibration motor, shaking the walls of a LAMMPS granular DEM | **used**, one-way (MuJoCo's motion drives the DEM's walls) | [digital-alloy-lab PR 355](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/355) |
| PyBullet, PyChrono, Newton, DiffPD, PolyFEM+IPC | **used** on tensegrity | [tensegrity-optimization PR 33](https://github.com/vertical-cloud-lab/tensegrity-optimization/pull/33) |
| Thermo-Calc AM module (CALPHAD properties in a melt-pool model) | results run by Thermo-Calc for us, compared with eagar-tsai | [digital-alloy-lab PR 238](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/238#issuecomment-6755828093) |
| DAMASK 3.1.0 (crystal plasticity) | installed; its solver failed at HDF5 result initialization, so an FFT solver was written instead | [digital-alloy-lab PR 335](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/335) |
| Isaac Sim 6.1, MATTERIX, Warp, Newton, Chrono::GPU | tried on a CPU runner: particles need a GPU, or the example was a toy | [powder-doser PR 180](https://github.com/vertical-cloud-lab/powder-doser/pull/180#issuecomment-6099597902) |
| CFDEMcoupling, MFiX, Yade, MercuryDPM, EDEM, Rocky | considered in the doser's engine survey | [powder-doser #158](https://github.com/vertical-cloud-lab/powder-doser/issues/158#issuecomment-6088772879) |
| AdditiveFOAM, ExaCA; meltPoolFoam, MeltPoolDG, Lethe | AdditiveFOAM and ExaCA considered as part of an open simulation stack for a proposal; AdditiveFOAM doesn't model keyholes, so the other three were named as keyhole-capable options | [digital-alloy-lab #317](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/317#issuecomment-7352850808), [PR 238](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/238#issuecomment-6759544197) |
| MOOSE, Code_Aster, PRISMS-Plasticity, Elmer (eddy currents) | named as heavy, not tested | [digital-alloy-lab #323](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/323#issuecomment-7420335958) |
| Genesis, Drake | considered as engine plug-ins for the arm's twin | [robot-arms PR 77](https://github.com/vertical-cloud-lab/robot-arms/pull/77#issuecomment-6872965077) |

Not found anywhere: Kratos, FEniCSx coupling, DuMux, OpenGeoSys, MUSCLE3, Modelica/FMI, COMSOL, Myna, 3DThesis,
SPPARKS, Thermochimica, porousMedia4Foam, PhreeqcRM, Reaktoro, PyBaMM, Xyce, SOFA, MALAMUTE.

## 5. Suggestions

In rough order of value for effort. None of these has been started.

1. **Make preCICE the lab's standard coupler, with one shared toolchain.** Both runs built it from scratch. Publish
   the CNT model's image (OpenFOAM v2412, preCICE 3.5.0, OpenFOAM adapter 1.4.0, CalculiX adapter 2.20) once, for
   example as an org package or a small `simulation-images` repo, and keep both runs' habit of answering "does two-way
   change the answer?" before paying for it. The CNT cell said yes (7.9 against 4.6 MPa in the viewport); the FT-1
   bed said no (1 K). Steady explicit coupling diverged in the CNT run; use transient implicit coupling (IQN-ILS).
2. **A one-way AM chain from tools we mostly have, ending at our own EBSD.** Copy Myna's pattern:
   1. LIGGGHTS spreads a layer that becomes laserbeamFoam's starting metal (as Katagiri 2024 did).
   2. laserbeamFoam runs the tracks that matter and calibrates Eagar–Tsai or 3DThesis, which then sweeps the rest.
   3. pycalphad or Thermo-Calc gives liquidus, freezing range and a growth law for ExaCA.
   4. ExaCA grows grains from laserbeamFoam's thermal history (as the Kanak preprint did), on one ORC L40S per case.
   5. EMsoft turns ExaCA's orientation map into EBSD patterns to compare with caliber's SEM/EBSD.
   6. Optionally DAMASK or ExaConstit for properties, and CalculiX (OpenAM-SimCCX style) for distortion.

   Validate on AM-Bench 2018-02 IN625 tracks before AlSi10Mg. Missing pieces: ExaCA (MIT, Kokkos/CUDA); two
   converters (a LIGGGHTS dump into laserbeamFoam's metal fraction, and a laserbeamFoam writer for ExaCA's
   `x,y,z,tm,tl,cr` file, modeled on AdditiveFOAM's); and the CALPHAD growth-law fit. AdditiveFOAM itself is optional
   and needs a second OpenFOAM (Foundation 14).
3. **One Chrono model of the powder, the mechanism and the electronics, for the doser and the FT-1 hopper.**
   DEM-Engine already runs on ORC and co-simulates with Chrono's multibody solver through meshes, which could carry
   the auger, hopper and vibration motor that MuJoCo now drives one way. Chrono::Electronics would add the driver
   circuit in ngspice, which we already run on its own; its code isn't in Chrono's repository, so ask its authors
   first. Together they would predict dose against step pattern, current limit and stall in one model, and
   Chrono::preCICE (Chrono 11) could later add the air through OpenFOAM.
4. **CFD–DEM for gas and powder together**, where a gas flow moves powder: argon cross-flow over the LPBF bed and
   its spatter, powder settling in the atomizer's argon chamber, air in the doser. CFDEMcoupling is the classic pair
   of our two codes but is frozen on OpenFOAM-6; Yade's OpenFOAM coupling is the closest to our v2506; Lethe does both
   in one code; MFIX-Exa runs on ORC's GPUs; OpenFOAM's own `DPMFoam` is already in use. The preCICE LIGGGHTS adapter
   is research code.
5. **Elmer for the induction furnace**: coil circuit, eddy currents and heating in one code. Start from Elmer's own
   "Induction heating of a graphite crucible" tutorial, which is close to our furnace, then hand the heat to CalculiX
   for the crucible's thermal stress, and add EOF-Library (OpenFOAM) only if the melt's stirring matters. Named but
   never tried (digital-alloy-lab #323).
6. **MOOSE only if one framework has to hold everything** (heat, stress, phase field, CALPHAD, chemistry, EM). It's
   the most complete open option and the heaviest; MALAMUTE is the AM entry point. Thermochimica's data format and the
   missing Pitzer model are the first two obstacles for us.
7. **Keep the wet lab's PHREEQC one-way** unless transport starts to matter. If it does (mixing in a well,
   precipitation in a flow cell), PhreeqcRM's Python interface is the small step: our input and `pitzer.dat`, inside
   a transport loop we write. porousMedia4Foam or GeoChemFoam put PHREEQC inside OpenFOAM but want other OpenFOAM
   versions; Reaktoro + EchemFEM in Firedrake would add electrochemistry.

## 6. Sources

**Edison** (Edison Scientific's literature agent; each folder has `answer.md`, `formatted_answer.md` with the
question, `references.md`, the summary table `artifact-00.md` and the full trajectory `task_verbose.json`;
[`edison_tasks.py`](edison/edison_tasks.py) holds the exact queries and re-fetches them):

| Search | Effort | Folder | Main finding |
| --- | --- | --- | --- |
| Coupling libraries and frameworks across all of our techniques, and what "CISE" is | high | [`coupling-frameworks/`](edison/coupling-frameworks/answer.md) | preCICE is "CISE"; twelve frameworks compared; only Chrono couples SPICE to mechanics; no general coupler has a CALPHAD or PHREEQC adapter |
| Metal AM process–structure–property chains | high | [`am-process-chains/`](edison/am-process-chains/answer.md) | No framework chains all seven stages; ExaAM comes closest, Myna is the practical one-way chain, DEM powder beds enter melt-pool CFD one way |
| DEM with CFD, FEA and robots; validation for dosing, spreading, atomization | standard | [`particles-robots/`](edison/particles-robots/answer.md) | Mature CFD–DEM stacks exist, but none is validated for fine cohesive powder dosing, spreading and atomization together; robotics engines often treat grains as MPM, not DEM |
| Chemistry with transport; circuits with mechanics, heat and fields | standard | [`chemistry-circuits/`](edison/chemistry-circuits/answer.md) | OpenFOAM + PHREEQC exists three ways (porousMedia4Foam, GeoChemFoam, muFlowReacT); Chrono::Electronics is the best-evidenced SPICE–mechanics coupling |

Where Edison and the manual search disagree, the table entries above follow the primary source: Edison (citing the
2022 preCICE v2 paper) says preCICE has no FEniCSx adapter, but one now exists.

**Software papers and reviews cited above** (DOIs as given in the Edison reference lists or the projects' own
pages): preCICE v2, [Chourdakis 2022](https://doi.org/10.12688/openreseurope.14445.2); the OpenFOAM adapter,
[Chourdakis 2023](https://doi.org/10.51560/ofj.v3.88); FEniCS–preCICE,
[Rodenberg 2021](https://doi.org/10.1016/j.softx.2021.100807); MOOSE, [Martineau 2021](https://doi.org/10.1080/00295450.2021.1915487)
and the SoftwareX 2.0–4.0 papers in §3.2; MOOSE geochemistry, [Wilkins 2021](https://doi.org/10.21105/joss.03314);
EOF-Library, [Vencels 2019](https://doi.org/10.1016/j.softx.2019.01.007); Kratos coupling,
[Flores 2023](https://doi.org/10.1007/s40571-023-00558-1); MUSCLE3, [Veen 2020](https://doi.org/10.1007/978-3-030-50433-5_33);
MaMiCo 2.0, [Jarmatz 2022](https://doi.org/10.1016/j.softx.2022.101251); Chrono and ngspice,
[Reato 2025](https://doi.org/10.1007/s11044-025-10075-z) and [Reato 2026](https://doi.org/10.1109/jmmct.2026.3683328);
FMI in Chrono, [Serban 2026](https://doi.org/10.1007/s11044-025-10106-9); Chrono::GPU,
[Fang 2021](https://doi.org/10.3390/pr9101813); open-source DEM codes compared,
[Dosta 2024](https://doi.org/10.1016/j.cpc.2023.109066); MFiX-Exa, [Musser 2021](https://doi.org/10.1177/10943420211009293);
ExaAM, [Turner 2022](https://doi.org/10.1177/10943420211042558); Myna,
[Knapp 2025](https://doi.org/10.1016/j.commatsci.2025.114094); MOOSE for AM (MALAMUTE),
[Pitts 2024](https://doi.org/10.1016/b978-0-323-91152-8.00009-0); DEM → SPH → phase chain for LPBF,
[Cummins 2021](https://doi.org/10.3390/met11060858); Thermo-Calc in AM workflows,
[Sargent 2021](https://doi.org/10.3390/met11040570); AM-Bench 2018, [Levine 2020](https://doi.org/10.1007/s40192-019-00164-1);
OpenFOAM + PHREEQC, [Pavuluri 2022](https://doi.org/10.1007/s11242-022-01860-x); GeoChemFoam,
[Maes 2021](https://doi.org/10.1007/s11242-021-01661-8); muFlowReacT, [Atteia 2023](https://doi.org/10.1111/gwat.13345);
GOLEM + PHREEQC, [Lucia 2026](https://doi.org/10.5194/adgeo-67-117-2026); FEniCS + Reaktoro,
[Damiani 2020](https://doi.org/10.1007/s10596-019-09919-3); OpenFOAM + Cantera,
[Zhou 2022](https://doi.org/10.3390/aerospace9020102); Xyce coupled to field codes,
[Russo 2018](https://doi.org/10.2172/1481564); auger DEM calibration, [Kassem 2021](https://doi.org/10.14356/kona.2021010);
cohesive spreading in MercuryDPM, [Shaheen 2020](https://doi.org/10.48550/arXiv.2007.10125); gas atomization and
powder flow, [Du 2024](https://doi.org/10.3390/met14101124).
