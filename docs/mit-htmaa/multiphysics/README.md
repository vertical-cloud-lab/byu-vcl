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
| **Desktop LPBF FT-1 chamber**, digital-alloy-lab PR 427, merged 2026-12-13 ([`coupled/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ee7a421/desktop-lpbf/fast-track/analysis/coupled/README.md)) | OpenFOAM v2406 argon flow against a 3D CalculiX bed (about 29 k elements); scripted fixed-point loops for the column model, box walls and window | preCICE 3.5.0, OpenFOAM adapter 1.4.0, `ccx_preCICE` 2.20; Robin–Robin exchange, 200 serial-explicit windows, 13–14 min each; implicit IQN-ILS agreed with explicit to 0.01 K | **Little.** The substrate moved 0.5–1.2 K and the plate's rise by 2 K at most, so one-way is enough there. Two-way mattered for the nozzle choice, the box air without its fan, and the window ring. |

Both runs asked the right question first (does two-way coupling change the answer?), got different answers, and
built the preCICE toolchain from scratch on a runner. That toolchain now exists twice, as a Dockerfile in
autonomous-cnt-growth and an `INSTALL.md` in digital-alloy-lab.

## 2. Which framework joins which of our tools

"Used" and "considered" come from the repo search ([§4](#4-what-the-lab-has-already-run-or-considered) has the links).

| Our tools, combined | Frameworks that do it | Coupling | Where the lab stands |
| --- | --- | --- | --- |
| CFD + FEA (OpenFOAM + CalculiX) | **preCICE**; also Kratos CoSimulation, MOOSE, Elmer, 4C (each replacing one or both codes) | partitioned, implicit (IQN-ILS) | **Used twice** (§1) |
| CFD + FEA + gas chemistry (+ Cantera) | Cantera in a scripted loop around the preCICE model; OpenFOAM–Cantera reacting-flow solvers ([Zhou 2022](https://doi.org/10.3390/aerospace9020102)) | operator splitting | **Used** (CNT cell, scripted) |
| CFD + DEM (OpenFOAM + LIGGGHTS) | **CFDEMcoupling**; MFiX and MFiX-Exa (own CFD); Yade–OpenFOAM; OpenFOAM's own Lagrangian `DPMFoam`/MPPIC | unresolved, two-way | `DPMFoam` used and MFiX failed to install (powder-doser PR 196); CFDEMcoupling considered only |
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
| **Chrono::preCICE** (new in [Project Chrono](https://github.com/projectchrono/chrono/tree/main/src/chrono_precice) 11) | Chrono multibody, flexible cables and SPH as preCICE participants; a demo couples a Chrono flap mechanism to OpenFOAM | preCICE ≥ 3.0 | BSD-3; in 11.0.0-beta.2 (2026-11-25), not in 10.0.0 | The first route from a robot-style multibody engine into our preCICE stack. C++ only so far: PyChrono doesn't wrap it. No preCICE adapter exists for MuJoCo, PyBullet or Newton |
| **LIGGGHTS adapter for preCICE** ([Walloner 2025](https://doi.org/10.18419/opus-17230), [code](https://github.com/r-walloner/Flexible-mesh-particle-coupling-with-preCICE)) | LIGGGHTS particles in an OpenFOAM flow (unresolved CFD–DEM) | preCICE's experimental just-in-time mapping (v3.2+) | a 2025 Stuttgart bachelor's thesis | Research code; it would put LIGGGHTS on the same coupler as OpenFOAM and CalculiX |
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
| Commercial: [COMSOL 6.4](https://www.comsol.com/release/6.4) | Everything above in one GUI, now with a DEM granular-flow module and a GPU direct solver | paid, per-module | The lab uses no commercial FEA or CFD; COMSOL is the usual reference when reviewers ask |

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
| AdditiveFOAM, ExaCA | considered, as part of an open simulation stack for a proposal; AdditiveFOAM doesn't model keyholes | [digital-alloy-lab #317](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/317#issuecomment-7352850808), [PR 238](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/238#issuecomment-6759544197) |
| MOOSE, Code_Aster, PRISMS-Plasticity, Elmer (eddy currents) | named as heavy, not tested | [digital-alloy-lab #323](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/323#issuecomment-7420335958) |
| Genesis, Drake | considered as engine plug-ins for the arm's twin | [robot-arms PR 77](https://github.com/vertical-cloud-lab/robot-arms/pull/77#issuecomment-6872965077) |

Not found anywhere: Kratos, FEniCSx coupling, DuMux, OpenGeoSys, MUSCLE3, Modelica/FMI, COMSOL, Myna, 3DThesis,
SPPARKS, Thermochimica, porousMedia4Foam, PhreeqcRM, Reaktoro, PyBaMM, Xyce, SOFA, MALAMUTE.

## 5. Suggestions

PLACEHOLDER

## 6. Sources

PLACEHOLDER
