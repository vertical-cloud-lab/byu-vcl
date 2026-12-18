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
| `cryo` | `instron_floor` (3119-608 chamber: -150 C, not 77 K) | none (DAL issue 254: LN2 bath at 77 K) | `cryo` | 77 K: no station (the chamber stops at -150 C) |
| `thermal` | `instron_floor` (3119-608 chamber: hot tensile) | none | `tensile_hot`, `lfa` | conductivity: no station in PR 318 |
| `accept` | `vlm2` (tray I: FT-1 piece); `wire_edm` (off the plate); `vlm` (tray F: heat) | FT-1; Utah Nanofab's Xradia CT | `ft1`, `edm`, `furnace`, `hip`, `ct`, `accept_rig` | CT and the acceptance rig: no station in PR 318 |
| `qual` | `packaging` (pack and ship to the test house) | none (outside test houses) | `qual_ext` | qualification tests: outside |

## Thread 3's qualification rows: who runs them

From DAL `qualification/test_matrix.csv` (thread 3; the commit read is in `sources/sources.json`), column `byu_or_outside`. PR 318's vertical lab has no station for the part-level rigs (proof and burst, vibration, thermal vacuum, the RF range, hot fire, engine tests), so the twin books none of these rows on a station: each runs as its own days and dollars after the FT-1 first article, except G1's powder lots, which the twin's atomizer makes.

| Part | rows | BYU | BYU + outside | outside | rows BYU runs alone |
|---|---|---|---|---|---|
| P1-injector | 29 | 3 | 8 | 18 | P1-M11 Density, porosity and microstructure; P1-P04 Process control reference distributions; P1-T04 Pre-production article cut-up |
| P2-tank | 28 | 2 | 7 | 19 | P2-M07 Density; P2-M10 Thin-wall specimens |
| P3-fuelnozzle | 24 | 0 | 6 | 18 | - |
| P4-pylonbracket | 17 | 0 | 8 | 9 | - |
| P5-kickbracket | 15 | 0 | 7 | 8 | - |
| P6-horn | 17 | 7 | 4 | 6 | P6-P01 FT-1 machine qualification; P6-P02 QMP-C and parameter lock for thin features; P6-P03 Stress relief; P6-M03 Density, porosity and microstructure; P6-M04 Chemistry; P6-T01 Build protoflight and spare horns; P6-T03 Surface roughness of the bore and corrugations |
