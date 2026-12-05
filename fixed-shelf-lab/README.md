# Fixed shelves, moving robots

A concept animation for [issue 505](https://github.com/vertical-cloud-lab/byu-vcl/issues/505): instead of an arm
on a tall mobile lift, which sways more the higher it reaches, the shelves stay still and are tied to the ceiling,
and the robots ride rails. Everything here is procedural: the geometry is boxes and cylinders in
[PyVista](https://pyvista.org/), labels and cards are drawn with Pillow, the voice is synthetic, and the music is
synthesized by `music.py`.

**Video:** [Fixed Shelves, Moving Robots: A Vertical Lab Concept](https://www.youtube.com/watch?v=-dwLhk5w7_0)
(3:23, 1920 × 1080, on the BYU Vertical Cloud Lab channel). Frames from it are in [`stills/`](stills).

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
