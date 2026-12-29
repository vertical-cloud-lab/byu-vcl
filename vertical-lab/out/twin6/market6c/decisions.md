# What round 6c's trade-off rule buys used

Made by `python out/twin6/market6c/decisions.py` --against on this folder's `summary.csv` (round 6's survey refreshed on 2026-12-05). In expectation, item by item, for the automated lab (the conventional lab buys nothing). *s*: the expected saving as a share of the new price, net of the chance of a dud and of a repairable fault; *d*: the expected days sooner it is online (negative: later); *w*: the days' weight by how much the station binds; score = *s*/0.20 + *w*·*d*/15, bought at 2 or more with *d* ≥ −30 (notes 14.1). Pickup: collected ourselves within North America, where that scores better than freight. 15 of 31 items are bought used. Everything is simulated.

| Item | New price | Used market | w | s | d (days) | Score | P(dud) | P(fault) | How | Bought used | Before the refresh: bought / s / d |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Instron 3119-608 environmental chamber (to 600 C) (`chamber`) | $50k | yes | 0.10 | +0.84 | +23 | 4.35 | 0.045 | 0.26 | freight | **yes** | no / +0.85 / +24 |
| Instron 68FM-100 floor frame with grips and extensometer (`instron`) | $175k | yes | 0.10 | +0.81 | +13 | 4.14 | 0.067 | 0.24 | freight | **yes** | yes / +0.78 / +12 |
| Mitutoyo HM-220 micro-Vickers with AVPAK (`hardness`) | $70k | yes | 0.10 | +0.83 | -6 | 4.12 | 0.042 | 0.23 | freight | **yes** | yes / +0.84 / -6 |
| Bruker S2 PUMA Series 2 EDXRF with XY autochanger (`xrf`) | $120k | yes | 0.10 | +0.74 | -18 | 3.58 | 0.129 | 0.27 | freight | **yes** | yes / +0.75 / -17 |
| CombiTac docks and tray plates on 12 powered trays and 2 bays (notes/coupling.md) (`couplings`) | $56k | yes | 1.00 | +0.75 | -3 | 3.57 | 0.045 | 0.25 | freight | **yes** | yes / +0.75 / -3 |
| FANUC ROBOCUT wire EDM (`edm`) | $230k | yes | 0.10 | +0.68 | +18 | 3.53 | 0.103 | 0.30 | freight | **yes** | yes / +0.65 / +18 |
| Nabertherm NAT 15/65 forced-convection furnaces (tray F) (`furnaces`) | $40k | yes | 0.10 | +0.67 | -6 | 3.30 | 0.044 | 0.29 | freight | **yes** | yes / +0.74 / -6 |
| LECO PX500 grinder/polisher, MX400 mounting press, sectioning saw (`polish`) | $55k | yes (polisher, press, saw) | 0.31 | +0.66 | -7 | 3.17 | 0.050 | 0.48 | freight | **yes** | yes / +0.65 / -7 |
| Malvern Mastersizer 3000 with Aero S (`mastersizer`) | $110k | yes | 0.10 | +0.66 | -21 | 3.17 | 0.134 | 0.26 | freight | **yes** | yes / +0.66 / -20 |
| Makera Carvera desktop CNC (tray M) (`carvera`) | $6k | yes | 0.10 | +0.63 | -5 | 3.09 | 0.073 | 0.40 | freight | **yes** | no / +0.48 / -5 |
| Hitachi TM4000PlusII benchtop SEM (`sem`) | $100k | yes | 0.30 | +0.69 | -21 | 3.04 | 0.132 | 0.20 | freight | **yes** | yes / +0.71 / -17 |
| KLA iMicro nanoindenter (`nanoindenter`) | $250k | yes | 0.10 | +0.61 | +0 | 3.04 | 0.180 | 0.35 | freight | **yes** | no / +0.65 / -2 |
| Rigaku MiniFlex 600-C benchtop XRD with prep station (`xrd`) | $105k | yes | 0.10 | +0.62 | -21 | 2.98 | 0.134 | 0.26 | freight | **yes** | yes / +0.61 / -20 |
| Inert PureLab HE glovebox with purifier, O2 and dew-point sensors (`glovebox`) | $55k | yes | 0.10 | +0.58 | -10 | 2.82 | 0.074 | 0.26 | freight | **yes** | yes / +0.60 / -10 |
| Oxford Instruments AZtecOne EDS for the TM4000 (`eds`) | $55k | yes | 0.30 | +0.61 | -22 | 2.59 | 0.165 | 0.30 | freight | **yes** | no / +0.38 / -21 |
| InssTek MX-Lab blown-powder DED (`mxlab`) | $300k | none | 1.00 | +0.44 | +40 | 4.89 | 0.100 | 0.25 | freight | no | no / +0.44 / +40 |
| EBSD detector on the SEM (assumed in the lab's plan) (`ebsd`) | $120k | thin | 0.10 | +0.76 | +4 | 3.84 | 0.150 | 0.30 | freight | no | no / +0.76 / +4 |
| Tray, bay and security cameras with their Pi 5s and switches (notes/security_cameras.md, notes/base_cameras.md) (`cameras`) | $19k | n/a (new only) | 0.10 | +0.48 | -1 | 2.40 | 0.050 | 0.25 | freight | no | no / +0.48 / -1 |
| UPSs on the powered trays (six PSI5-800, five GXT5LI-1500, one GXT5LI-3000; notes/ups.md) (`ups`) | $22k | n/a (new only) | 0.10 | +0.48 | -2 | 2.40 | 0.050 | 0.25 | freight | no | no / +0.48 / -2 |
| Plastometrex PLX-Benchtop (indentation plastometry) (`pip`) | $130k | none | 0.10 | +0.48 | -4 | 2.38 | 0.050 | 0.25 | freight | no | no / +0.48 / -4 |
| Aconity3D AconityMIDI+ laser powder-bed fusion (`midi`) | $700k | none | 0.10 | +0.45 | -9 | 2.19 | 0.091 | 0.25 | freight | no | no / +0.46 / -7 |
| Keyence VHX-7000 with VHX-S750E stand and EA-300 LIBS head (`vhx`) | $190k | yes (microscope) | 0.10 | +0.33 | -6 | 1.64 | 0.050 | 0.27 | freight | no | no / +0.24 / -6 |
| Third MiR250 unit for the floor, with a Nilfisk CFM 118EXP explosion-proof vacuum (notes/floor_cleaning.md) (`floor_unit`) | $155k | yes (mir, arm, vacuum) | 0.10 | +0.29 | -18 | 1.35 | 0.100 | 0.60 | freight | no | no / +0.16 / -18 |
| Kardex Shuttle XP 500, 9.15 m (30 ft), 2450 x 864 mm trays (`shuttle`) | $420k | thin | 1.00 | +0.45 | -14 | 1.31 | 0.087 | 0.27 | freight | no | no / +0.46 / -13 |
| Agilent 7850 ICP-MS with SPS 4, chiller, trace-metals hood, hot block and dilutor (notes/icpms.md) (`icpms`) | $260k | yes (instrument, autosampler) | 0.10 | +0.25 | -30 | 1.04 | 0.150 | 0.43 | freight | no | no / +0.27 / -30 |
| Ducted 6 ft fume hoods, installed (`hoods`) | $70k | yes (hood) | 0.10 | +0.12 | -13 | 0.53 | 0.080 | 0.29 | freight | no | no / +0.16 / -13 |
| MiR250 + UR12e + Robotiq 2F-85 mobile manipulator, with cabinet, cameras, Class D unit, integration (`units`) | $280k | yes (mir, arm) | 1.00 | +0.32 | -18 | 0.45 | 0.100 | 0.40 | freight | no | no / +0.21 / -18 |
| Machining cell (PR 373): lathe, pedestal UR10e, wash and accumulator (notes/machining.md) (`machining`) | $275k | yes (lathe, bar_feeder, robot_arm) | 0.10 | +0.13 | -31 | 0.42 | 0.100 | 0.66 | freight | no | no / -0.04 / -31 |
| Sieve cell: Retsch AS 200, tipper, wash module, downdraft enclosure (`sieve_cell`) | $60k | yes (shaker) | 0.10 | -0.02 | -8 | -0.16 | 0.050 | 0.27 | freight | no | no / -0.03 / -8 |
| Multi-doser carousel, A&D HR-202i balance, Specac Atlas Autotouch 15T with vacuum dies and an Edwards RV3 pump (`doser`) | $50k | yes (balance, pump) | 0.21 | -0.03 | -9 | -0.30 | 0.050 | 0.44 | freight | no | no / -0.00 / -9 |
| ZwickRoell zwickiLine Z5.0 TN with testControl II (`zwick`) | $35k | yes | 0.10 | -0.07 | -6 | -0.37 | 0.036 | 0.19 | freight | no | yes / +0.52 / -7 |
