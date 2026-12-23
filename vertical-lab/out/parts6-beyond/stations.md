# Network nodes, vertical lab stations and DAL equipment

Vertical lab stations from PR 318 (`claude/issue-303-20261103-1736` at `fe6dc11d`, read only); DAL equipment from DAL's records (PR 294 at `169c14b`, `atomizer-runs/runs.csv` at `8320f13`, PR 481, PR 263, issues 234, 254 and 256). The twin's roles are what `engine.Run` books on round 6's facility.

| Node | Vertical lab station (PR 318) | DAL equipment today | Twin roles booked | Gap |
|---|---|---|---|---|
| `calphad` | none | BYU's supercomputer (ORC) and pycalphad / Thermo-Calc | `hpc` | software only (PR 318 has no station; longform.py lists it as software) |
| `atomize` | `vlm` (tray B: doser carousel and vacuum press); `repowder` (AMAZEMET rePOWDER); `bn_station` (crucible BN coating) | the powder doser (vertical-cloud-lab/powder-doser); no press (Al cups with press-fit plugs); the rePOWDER (down since Nov 13, collection cup) | `doser`, `atomizer` | - |
| `sieve` | `sieve_cell` (Retsch AS 200 sieve cell with wash); `vlm` (tray E: Mastersizer) | 63 and 250 um sieves (a 45 um Al set recommended, DAL issue 234); PSD by SEM; oxygen sent out (Utah's LECO or a commercial lab) | `sieve`, `psd`, `nsl` | oxygen: no station in PR 318 |
| `print` | `vlm2` (tray I: desktop LPBF slot (FT-1)); `aconity` (Aconity MIDI (the in-house LPBF)); `wire_edm` (wire EDM off the plate); `vlm2` (tray K: VHX (density, defects)) | FT-1 (DAL PR 294; coupons planned late Jan 2027); Utah's Aconity MIDI core facility | `ft1`, `edm`, `density`, `prep` | Archimedes density: no station (PR 318 maps density to the VHX) |
| `heat` | `vlm` (tray F: furnace and quench tank); `vlm2` (tray L: micro-Vickers) | no furnace of DAL's own; HIP outside | `furnace`, `hip`, `hardness` | HIP: no station in PR 318 |
| `tensile` | `machining` (bars machined); `vlm2` (tray L: zwickiLine Z5.0); `instron_floor` (Instron 68FM-100) | Utah's Instron 5969 (50 kN); a 20 kip frame at BYU (issue 256) | `shop`, `tensile` | - |
| `fatigue` | none | none (an outside lab) | `fatigue` | fatigue: no station in PR 318 |
| `accept` | `vlm2` (tray I: FT-1 piece); `wire_edm` (off the plate); `vlm` (tray F: heat) | FT-1; Utah Nanofab's Xradia CT | `ft1`, `edm`, `furnace`, `hip`, `ct`, `accept_rig` | CT and the acceptance rig: no station in PR 318 |
| `qual` | `packaging` (pack and ship to the test house) | none (outside test houses) | `qual_ext` | qualification tests: outside |
| `holes` | `vlm2` (tray K: VHX (hole openings at the surface)); `wire_edm` (the tip off the plate) | Utah Nanofab's Xradia CT (all 342 holes and the 19 bores in 3D); the VHX-style optical check DAL lacks | `ct` | CT: no station in PR 318 |
| `oxid` | `vlm` (tray F: furnace (a 500 h exposure would hold it a month)) | none (a box furnace and a balance, or an outside lab) | `oxid` | a long-exposure furnace: no station (tray F is for heat treatment) |
| `reuse` | `sieve_cell` (re-sieve between builds); `glovebox` (powder kept under argon) | 63 and 250 um sieves; oxygen sent out (inert-gas fusion, outside) | `nsl` | oxygen: no station in PR 318 |
| `strut` | `vlm2` (tray K: VHX (strut diameters at the surface)); `wire_edm` (the coupons off the plate) | Utah Nanofab's Xradia CT; SEM for strut surfaces | `ct` | CT: no station in PR 318 |
| `lat_fat` | `instron_floor` (Instron 68FM-100: static compression only) | none (an outside fatigue lab) | `lat_fat` | fatigue: no station in PR 318 |
| `creep` | none | none (an outside creep lab) | `creep` | rupture frames: no station in PR 318 |
| `wall` | `vlm2` (tray K: VHX (wall sections)); `wire_edm` (rings off the plate) | Utah Nanofab's Xradia CT; a micrometer | `ct` | CT: no station in PR 318 |
| `burst` | none | none (an outside hydrostatic rig) | `burst` | burst rig: no station in PR 318 |
| `envelope` | `vlm2` (tray K: VHX 3D profile (small fields only)) | none (thread 3 puts the optical 3D scan at BYU: a scanner DAL does not have yet) | `ct` | 3D scanner: no station in PR 318 |
| `hydraulic` | none | computed from the measured struts (the flow loop is thread 3's, outside) |  | flow loop: outside |

Which part uses which of the wave's own nodes: E1-h2-burner: `holes`, `oxid`; I1-interbody-cage: `reuse`, `strut`, `lat_fat`; E2-cooled-vane: `creep`; N2-irradiation-capsule: `wall`, `burst`; I3-patient-specific: `envelope`; N1-debris-filter: `strut`, `hydraulic`.

## Thread 3's qualification rows: who runs them

From DAL `qualification/cross-field/test_matrix.csv` (thread 3 of the next wave, DAL issue 638; the commit read is in `sources/sources.json`), column `byu_or_outside`. PR 318's vertical lab has no station for the part-level rigs (combustion rigs, ASTM F2077 frames, flow loops, burst rigs, test engines and reactors), so the twin books none of these rows on a station: each runs as its own days and dollars after the FT-1 first article, except G1's powder lots, which the twin's atomizer makes.

| Part | rows | BYU | BYU + outside | outside | rows BYU runs alone |
|---|---|---|---|---|---|
| E1-h2-burner | 26 | 2 | 9 | 15 | E1-M10 Density, porosity and microstructure; E1-T09 Cut-up of one article |
| I1-interbody-cage | 30 | 2 | 18 | 10 | I1-M04 Porous structure characterization; I1-M09 Density, microstructure and alpha case |
| E2-cooled-vane | 24 | 3 | 4 | 17 | E2-P01 Crack-susceptibility screening; E2-M12 Chemistry, density, gamma-prime fraction, grain ; E2-T04 Metallurgical cut-up of one vane |
| N2-irradiation-capsule | 20 | 2 | 9 | 9 | N2-M04 Density, porosity; N2-T02 Dimensional and visual inspection of every compo |
| I3-patient-specific | 18 | 2 | 9 | 7 | I3-M05 Density and microstructure; I3-T02 Optical 3D scan of the test plates against their |
| N1-debris-filter | 25 | 1 | 8 | 16 | N1-M09 Density, porosity and microstructure |
