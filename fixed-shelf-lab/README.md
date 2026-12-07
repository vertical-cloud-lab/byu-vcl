# Fixed shelves, moving robots

A concept animation for [issue 505](https://github.com/vertical-cloud-lab/byu-vcl/issues/505): instead of an arm
on a tall mobile lift, which sways more the higher it reaches, the shelves stay still and are tied to the ceiling,
and the robots ride rails. Everything here is procedural: the geometry is boxes and cylinders in
[PyVista](https://pyvista.org/), labels and cards are drawn with Pillow, the voice is synthetic, and the music is
synthesized by `music.py`.

**Video:** [Fixed Shelves, Moving Robots: A Vertical Lab Concept](https://www.youtube.com/watch?v=-dwLhk5w7_0)
(3:23, 1920 × 1080, on the BYU Vertical Cloud Lab channel). Frames from it are in [`stills/`](stills).

## A second look: safety, price, installation and two simulated years (2026-12-05)

Sterling asked on the issue for a safety review (a person up high, explosion risk, and the lineman comparison), a
benchmark of total price, installation complexity and the multi-year simulated campaigns, and a narrated video that
reuses PR #318's real models.

**Video:** [Fixed Shelves, Moving Robots: Safety, Cost and Two Simulated Years](https://www.youtube.com/watch?v=ttlOherVDmo)
(4:23, 1920 × 1080, on the BYU Vertical Cloud Lab channel). Frames from it are in [`stills2/`](stills2).

| Part | Where | What it found |
| --- | --- | --- |
| Safety review | [`safety/README.md`](safety/README.md), [`controls.tsv`](safety/controls.tsv), [`numbers.json`](safety/numbers.json) | The lineman comparison fits the height, not the voltage: the line-work rule doesn't cover 120/208 V lab gear, but its second person below, drilled rescue and first aid within 4 minutes carry over. Removing the forks needs Crown's written approval, and Crown says they aren't designed to come off. Getting down takes about 25 s if the truck works; if it fails, a manual valve whose speed Crown doesn't publish. A standard SP may not enter a classified area, so powder belongs on the floor. Hydrogen from wet aluminium collects under the roof, where the gantry parks. The fixed shelf does remove some of the VLM's own hazards (a UPS on every tray, moving couplings, a closed 78 m³ box). One change removes most of the rest: bring pallets down to a floor maintenance bay. |
| Price and installation | [`bench/price/README.md`](bench/price/README.md) | Ten years, mid: VLM lab $2.89M, A $3.83M, B $3.47M. At four labs, eight Shuttles $11.57M against $11.62M (B3) to $14.12M (A2), before $100-130k a year of safety staff time for each fixed lab. Installation scores 23-27 of 27 against 13 for the VLM: about 45 ft to the roof steel, sealed seismic calcs, a high-piled storage permit and a superflat floor. |
| Two simulated years | [`bench/campaign/README.md`](bench/campaign/README.md) | Round 5's two-year campaigns replayed through PR #410's queue model with the fixed layouts added, at 60 % outside load. With the twin's timing, transport doesn't bind in any fixed layout: A, B and A3 serve 99.9 % of outside jobs in 2.3-2.5 h, like flat benches (2.4 h), against 93.8 % in 8.3 h for the VLM, where instruments sharing a tray wait for each other. B3's one portal for two labs is 79 % busy (99.7 %, 4.0 h). With PR 332's attended time the gantries bind: A serves 95 %, B and A3 72 %, B3 48 %, against 60-61 % for VLM and flat with two units. A technician goes above 4 ft about 25 h a year per lab with today's instruments on the low levels, and about 590 h with every level carrying upkeep. Four of round 5's 16 logs per layout (B3: one pair), since the CPU was shared with the render. |

**Which equipment could go on fixed shelves** ([`equipment/README.md`](equipment/README.md), 2026-12-05): instruments
judged on vibration, size and weight, utilities, access and hazards, against a Shuttle tray and a pallet position. A
fixed shelf is clearly better for long, still runs, balances, the SEM and plumbed or hot instruments, and clearly
worse for passive stores. Open powder, heavy machines and the most sensitive metrology belong on the floor in either
design. The campaign's gain comes from fixing the instruments, not from height, which suggests an unpriced hybrid:
Shuttles for storage and fixed positions at working height.

The second film reuses this folder's scenes, with PR #318's models drawn in place of the boxes
([`real_assets.py`](real_assets.py)): the Opentrons OT-2 (its STEP model), Bambu Lab A1 mini and H2D, the CubXL,
the A&D HR-202i balance, the UR12e with a Robotiq 2F-85, MakeHuman people and the Kardex Shuttle XP 500.
`FSL_REAL=0` brings back the boxes.

## The scenario

| Part | What it shows |
| --- | --- |
| Shelf system | Fixed pallet racking, 3 bays × 8 levels × 2 pallets of 48 × 48 in (the widest common US pallet), tied to the ceiling. 120 in beams, 42 in frames, 1.40 m level pitch, bottom beam 0.33 m up so the truck's 0.15 m baselegs slide underneath. |
| Pallet | An OT-2, a Bambu A1 mini, a balance and an SO-101 arm, with a power and data box at the back. Other pallets carry CubXL stations, printers and chemistry benches. |
| Truck | A man-up order picker sized from Crown's SP 1510 spec sheet (64 in wide, 408 in platform height, 48 in forks). It follows cyan guide lines in the floor, turns into a bay and places the pallet. The **removable forks are our proposal**: no maker lists them. |
| Technician | With the forks off, the platform pulls up to the shelf; a harnessed technician swaps a filament spool while the gantry waits parked at the top. |
| Gantry AMM | A UR12e-sized arm hanging from a carriage on an X beam, which climbs two Z rails and parks above the truck's overhead guard at full lift. Locked out while the truck is in the zone, released the moment it leaves. It moves a vial rack from the OT-2 on one pallet to a CubXL one level up. |

Six layouts, all of the same building and the same racks:

| Layout | Arrangement | Pallets | Gantries | Truck aisles | Pallets per gantry | Floor depth |
| --- | --- | --- | --- | --- | --- | --- |
| A | Two systems side by side at the back wall, open floor in front | 96 | 2 | 1 | 48 | 4.9 m |
| A2 | A, four rows deep; every row faces its own aisle | 384 | 8 | 4 | 48 | 19.7 m |
| A3 | A2, but one gantry frame per row rides floor and ceiling rails | 384 | 4 | 4 | 96 | 19.7 m |
| B | Two systems facing each other; one portal gantry works both faces | 96 | 1 | 1 | 96 | 6.5 m |
| B2 | Rows paired face to face, backs touching: an aisle every other row | 384 | 4 | 2 | 96 | 13.2 m |
| B3 | B2, but one travelling portal per aisle reaches both sides | 384 | 2 | 2 | 192 | 13.2 m |

Aisle widths are estimates, not a vendor layout: 3.70 m for A (VDI 2198 style, right-angle stacking with the
truck's length, the 48 in pallet and clearance) and 4.10 m for B, where the truck pivots in the middle of the aisle
to face either side. Floor depth runs from the back of the back row to the front of the front aisle.

## Files

| File | What it does |
| --- | --- |
| [`geom.py`](geom.py) | Dimensions (with sources in the docstring), materials and every mesh: racks, pallets, instruments, the truck, arms, people. |
| [`world.py`](world.py) | The renderer (`Stage`), moving parts (`Dyn`, `ArmActor`, `PersonActor`, `Truck`), rack systems, gantries, guide lines, the building. |
| [`layouts.py`](layouts.py) | The six layouts, their plan views and the numbers in the table above. |
| [`overlay.py`](overlay.py) | Titles, leader-line labels, badges, plan-view insets and cards. |
| [`film.py`](film.py) | The 17 shots: cameras, timing, animation and overlays. `python3 film.py list`, `still <shot> <t>`, `render <shot> <f0> <f1> <out.mp4>`. |
| [`narration.json`](narration.json) | The narration, with the shot and time each line plays at. |
| [`audio.py`](audio.py) | Narration with Kokoro (voice `af_heart`) and the final mix: music ducked under the voice. |
| [`music.py`](music.py) | The instrumental bed, synthesized with numpy and scipy, sections cued to the shots. |
| [`make.py`](make.py) | Renders every shot in parallel chunks, joins them with crossfades, mixes and muxes. |
| [`real_assets.py`](real_assets.py) | PR #318's real models (pinned at cf85d25) in place of the boxes: instruments, the UR12e (with PR #318's closed-form IK), people, the Kardex Shuttle. |
| [`film2.py`](film2.py) | The second film's new shots: the title, the three safety scenes, bringing a pallet down, the floor bay, the VLM beside the racks, the credits. Same commands as `film.py`. |
| [`charts.py`](charts.py), [`charts_campaign.py`](charts_campaign.py) | The animated benchmark charts (price, installation, campaigns) and the verdict card, drawn with matplotlib from `bench/` and `safety/`. `python3 charts_campaign.py summarize` writes `bench/campaign/film.json` from the replay's runs. |
| [`narration2.json`](narration2.json) | The second film's narration, by segment. |
| [`make2.py`](make2.py) | The second film's edit list: renders, joins, narrates (`check` lists every line's place), mixes and muxes. |
| [`safety/`](safety), [`bench/price/`](bench/price), [`bench/campaign/`](bench/campaign) | The safety review and the two benchmarks, each with its own README. |
| [`equipment/`](equipment) | Which equipment could go on fixed shelves: [`equipment.tsv`](equipment/equipment.tsv) (61 rows, with sources), the README's tables and findings, `render_table.py` and `vlm_vibration.py`. |

## Rebuilding

Needs Python 3 with `pyvista` (VTK 9), `numpy`, `scipy`, `pillow`, `soundfile`, `kokoro-onnx`, plus `ffmpeg`, an
X display (Xvfb) and the Kokoro v1.0 model files in `/tmp/kokoro` (see `audio.py`).

```bash
Xvfb :99 -screen 0 1920x1080x24 &
export DISPLAY=:99
python3 audio.py tts          # narration clips and their lengths
python3 make.py all           # render (about 25 min on 4 cores), join, music, mix, mux
```

The result is `/tmp/fsl/fixed_shelf_lab.mp4`, 1920 × 1080 at 30 fps.

The second film needs PR #318's models as well, which `real_assets.py` extracts from this repository's history:

```bash
git fetch origin claude/issue-303-20261103-1736   # PR #318, read at cf85d25
python3 charts_campaign.py summarize               # bench/campaign/runs_r5.jsonl -> bench/campaign/film.json
python3 make2.py check                             # narration clips, and where each line lands
python3 make2.py all 3                             # render, join, music, mix, mux -> /tmp/fsl2/fixed_shelf_lab_2.mp4
```
