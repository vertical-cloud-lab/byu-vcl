# CB154's electrical setup, from seven shorts

![The fly-through's 15 stops, each with the real frame inset; tour.mp4 has the fly-through itself](tour.gif)

On 16 December 2026 Sterling filmed the room's electrical setup in seven unlisted YouTube shorts on the BYU VCL
channel, talking through what is what. This folder turns them into an inventory of every panel, disconnect,
transformer, receptacle, switch, conduit run and cord they show, places it in the walk-based model of the room as its
own layer, and checks it against the R4939 renovation's electrical sheet E1.0.

| Short | Title | Length |
| --- | --- | --- |
| `UXc_xKFjJfM` | electrical setup in the powder Room enclosure | 2:54 |
| `BdAqLFg46QE` | electrical setup 2 | 2:57 |
| `tiKVW2-SjcM` | electrical setup part 3 | 3:01 |
| `lg9oMclvZug` | electrical setup part 4 | 3:01 |
| `HlfalkyseHk` | electrical setup part 4 (second clip) | 1:48 |
| `UZ6DOAEWNPg` | electrical setup part 5 | 3:01 |
| `MBqK8GPwsic` | electrical setup part 6 | 2:14 |

Frames are named `<short>_t<ms>`: the short and the time in milliseconds. Transcript times are `m:ss`.

## The three questions

**1. The transformer's nameplate kVA: 45 kVA.** Federal Pacific, catalog T48LH40-45, 45 kVA, primary 480 V delta,
secondary 400Y/231 V wye, 3-phase, 60 Hz, 4.30 % impedance, 150 °C rise, dry type, 455 lb. "45 KVA" is sharp in
[`evidence/lg9oMclvZug_t114300.jpg`](evidence/lg9oMclvZug_t114300.jpg) (crop:
[`evidence/crop_nameplate.jpg`](evidence/crop_nameplate.jpg)), and the tap table agrees: 54.1 A at 480 V is
45 kVA ÷ (√3 × 480 V). Sterling, `lg9oMclvZug` 1:50: "which looks like is the 45 kVA, which is great", and 1:56:
"so that's great that it's the 45, like it was supposed to be". E1.0 says 30 kVA, so the 45 kVA that was asked for
is what was installed.

**2. Is 1PA-3,5 a two-pole circuit, and is there a free 208/240 V circuit or breaker space? Not visible.** No panel,
breaker or panel directory appears in any of the seven shorts, so neither 1PA-3,5 nor 1PA's spare spaces can be
read. What the shorts do show bears on it:

- **E1.0's Type F receptacle on 1PA-3,5 is not there.** The heat exchanger's cord ends in a Schneider PratiKa
  PKF32F735 plug (32 A, 3P+N+E, 346–415 V) in the atomizer's own lower outlet
  ([`evidence/UXc_xKFjJfM_t047091.jpg`](evidence/UXc_xKFjJfM_t047091.jpg); Sterling traces the cord at `BdAqLFg46QE`
  0:22–0:40), as the atomizer's maker said it would. The junction box beside the heat exchanger, the likely
  spot for that receptacle, has a blank cover, and Sterling says "that's not being used" (`BdAqLFg46QE` 0:45,
  [`evidence/BdAqLFg46QE_t001650.jpg`](evidence/BdAqLFg46QE_t001650.jpg)). If 1PA-3,5 was pulled to that box, it is
  probably a spare two-pole circuit, but its breaker, and whether it was pulled at all, is not shown. No Type F
  (Schuko) receptacle appears anywhere in the seven shorts.
- **A 208 V receptacle already exists:** a Hubbell 30 A twist-lock flush in the backsplash at the sink, under a plate
  engraved "120/208V 3Ø 5W" ([`evidence/tiKVW2-SjcM_t068967.jpg`](evidence/tiKVW2-SjcM_t068967.jpg), crop
  [`evidence/crop_twistlock.jpg`](evidence/crop_twistlock.jpg)). It is a three-phase, five-wire receptacle, so any
  two of its phases give 208 V. Its conduit is in the wall and its panel and circuit are not shown. Sterling,
  `tiKVW2-SjcM` 1:22: "I wonder why there's a 208 volt showing right there."

**3. What's on panel 1PA's directory? Not visible.** No panel appears in the shorts, in the room or the enclosure.

So for the desktop LPBF laser's 208/240 V two-pole circuit, the shorts narrow it to two things to check at panel 1PA
(or with Facilities): whether 1PA-3,5 runs to the blank box beside the heat exchanger, and which panel and breaker
feed the sink's 30 A twist-lock. Neither can be settled from these videos.

## What's here

| File | What |
| --- | --- |
| [`inventory.csv`](inventory.csv), [`inventory.json`](inventory.json) ← [`inventory.py`](inventory.py) | **The inventory: 98 rows**, one per item or run, in the style of [`../populate/inventory.csv`](../populate/inventory.csv). Columns below |
| [`overview.png`](overview.png) | Three-quarter view of the room with the electrical layer, colored by circuit, the key items called out |
| [`plan.png`](plan.png) | The same from above |
| [`tour.mp4`](tour.mp4), [`tour.gif`](tour.gif) | Fly-through (102 s, 1920 × 1080, 12 fps): 15 stops, at each disconnect, the transformer and the receptacles, each with the real frame inset and a caption. The GIF is a slideshow of its stops (960 px, 2.5 s each), since a GIF of the moving camera runs past 20 MB |
| [`compare.jpg`](compare.jpg) ← [`compare.py`](compare.py) | Frames beside the model rendered from the same solved pose: two frames of the shorts, and two of the 30 November walk as a check |
| [`corner.jpg`](corner.jpg) ← [`corner.py`](corner.py) | The enclosure's corner with the page-top wall in three posed frames (two of the walk, one short), with the model's face and x = 5.48 m projected onto each: see [Camera poses](#camera-poses) |
| [`evidence/`](evidence/README.md) ← [`evidence.py`](evidence.py) | 32 frames (720 × 1280) and 6 full-resolution label crops that back the key rows, after a privacy check |
| [`review/`](review) | One file per short: every item the frame review found (223 in all), with frames, transcript times, labels as read, location, links, and privacy flags |
| [`transcript/`](transcript) | Whisper transcripts with word times (`.json`) and as text (`.txt`) |
| [`register.py`](register.py), [`landmarks.json`](landmarks.json) → [`poses.json`](poses.json) | Camera poses of short frames from room features of known position, focal length solved too |
| [`posecheck.mjs`](posecheck.mjs) | Renders the room with the electrical layer from a solved pose (the shorts', or the walk's with `POSES=../populate/sfm_poses.json`) |
| [`tourstill.mjs`](tourstill.mjs) | Single frames of the fly-through, to check the stops before the full render |
| [`fetch.sh`](fetch.sh), [`transcribe.py`](transcribe.py), [`segment.py`](segment.py), [`extract.py`](extract.py), [`sheets.py`](sheets.py), [`crop.py`](crop.py), [`words.py`](words.py) | Download through a lab Pi, transcription, still/video segmentation, frame extraction, contact sheets, label crops, transcript chunks |
| [`walkframes.py`](walkframes.py), [`prep_sfm.py`](prep_sfm.py), [`run_sfm.py`](run_sfm.py), [`match_pairs.py`](match_pairs.py), [`anchor_sfm.py`](anchor_sfm.py), [`align.py`](align.py), [`place.py`](place.py) | The structure-from-motion attempts (rejected, see [Camera poses](#camera-poses)) |
| [`../scene/electrical.html`](../scene/electrical.html), [`electrical.js`](../scene/electrical.js) | The layer: `?mode=overview`, `plan`, `tour` (with `&t=` seconds) or `pose`. `node render.mjs electrical` renders the stills and the fly-through |

## E1.0 against the shorts

E1.0 (R4939, 2026-05-29) as summarized in digital-alloy-lab `day0/cb154-facility.md` and PR 372.

| E1.0 | What the shorts show | Frame |
| --- | --- | --- |
| Transformer 30 kVA, 480 V to 400Y/231 V | **45 kVA**, 480 V delta to 400Y/231 V wye (Federal Pacific T48LH40-45) | [`lg9oMclvZug_t114300`](evidence/lg9oMclvZug_t114300.jpg) |
| Transformer above the door | **On the floor**, in the corner of the page-left (north) block wall and the enclosure's page-bottom face, next to the sealed door 154-1, behind the blue cabinets. Two EMTs come over the enclosure roof, down the wall and change to flex into its side | [`UZ6DOAEWNPg_t024767`](evidence/UZ6DOAEWNPg_t024767.jpg), [`lg9oMclvZug_t102400`](evidence/lg9oMclvZug_t102400.jpg), [`lg9oMclvZug_t106933`](evidence/lg9oMclvZug_t106933.jpg) |
| Fed from panel 1LA through a 40 A 3P breaker | The feeder's disconnect is labeled by hand **"1LH-2,4,6 Feeds X-former"**: panel **1LH**, circuits 2, 4 and 6. Panel and breaker are not shown | [`UZ6DOAEWNPg_t082967`](evidence/UZ6DOAEWNPg_t082967.jpg), [`crop_1lh`](evidence/crop_1lh.jpg) |
| 60 A disconnect on the 480 V side | Square D VisiPacT **VHU362**, 60 A, 600 V, non-fusible (no fuses below the blades), brown/orange/yellow conductors, handle ON | [`UZ6DOAEWNPg_t082967`](evidence/UZ6DOAEWNPg_t082967.jpg), [`BdAqLFg46QE_t151083`](evidence/BdAqLFg46QE_t151083.jpg) |
| 60 A disconnect fused at 40 A | Square D VisiPacT **VH362**, 60 A, 600 V, labeled "from x former to equipment", with three **Bussmann FUSETRON FRS-R-40** (40 A, Class RK5, 600 V), handle ON | [`BdAqLFg46QE_t121620`](evidence/BdAqLFg46QE_t121620.jpg), [`crop_fuses`](evidence/crop_fuses.jpg), [`UZ6DOAEWNPg_t077767`](evidence/UZ6DOAEWNPg_t077767.jpg) |
| Atomizer: IEC 60309 32 A 3P+N+PE receptacle | A **red IEC 60309** receptacle (the 380–415 V color) on the enclosure's page-top wall behind the vacuum pump, fed down the wall in EMT from VH362; the atomizer's supply cord plugs in. Its rating is not legible | [`UXc_xKFjJfM_t038259`](evidence/UXc_xKFjJfM_t038259.jpg) |
| Heat exchanger: Type F (Schuko) on two-pole 1PA-3,5 | **No Type F.** The heat exchanger plugs into the atomizer's lower outlet (32 A, PKF32F735 plug); the box beside it has a blank cover, "not being used" | [`UXc_xKFjJfM_t047091`](evidence/UXc_xKFjJfM_t047091.jpg), [`BdAqLFg46QE_t001650`](evidence/BdAqLFg46QE_t001650.jpg) |
| (the brief) The atomizer videos show a US 120 V duplex in that box | The box beside the heat exchanger now has a **blank cover**. The only US receptacle beside the heat exchanger is a 5-15R flush in the block wall (C4), which charges the AirGradient over USB | [`BdAqLFg46QE_t001650`](evidence/BdAqLFg46QE_t001650.jpg), [`BdAqLFg46QE_t018923`](evidence/BdAqLFg46QE_t018923.jpg) |
| 120 V NEMA 5-20 receptacles on 1PA-4, -10, -14, -16, -18 | 5-20R receptacles under in-use covers inside the enclosure: A1–A3 on the inner page-bottom face and B4 on the page-left wall, one EMT chain ("all on the same breaker", `UXc_xKFjJfM` 1:40); C2 on the page-top wall; G on the inner page-right face; plus one at the top of the enclosure's page-bottom face (the dehumidifier) and one high on the page-top wall. Circuit numbers are not marked | [`UXc_xKFjJfM_t075440`](evidence/UXc_xKFjJfM_t075440.jpg), [`UXc_xKFjJfM_t136217`](evidence/UXc_xKFjJfM_t136217.jpg), [`HlfalkyseHk_t001233`](evidence/HlfalkyseHk_t001233.jpg) |
| Counter GFCI on 1PA-20 | A **Leviton 20 A GFCI** (5-20R) on the sink counter, in a surface box on EMT, protecting a second 5-20R downstream | [`tiKVW2-SjcM_t080433`](evidence/tiKVW2-SjcM_t080433.jpg) |
| Not on E1.0 | A **Hubbell 30 A twist-lock, "120/208V 3Ø 5W"**, flush in the sink backsplash | [`tiKVW2-SjcM_t068967`](evidence/tiKVW2-SjcM_t068967.jpg) |

## The inventory

[`inventory.csv`](inventory.csv) has one row per thing, 98 in all: **55 items** (17 receptacles counting the GFCI,
2 disconnects, 1 transformer, 8 junction boxes, 4 switches, 2 light switches, 3 power strips, 7 labels, 11 other
such as the atomizer's main switch and loose fuses) and **43 runs** (22 EMT, 9 flexible conduit, 12 cords and
what they plug into). The columns:

| Column | |
| --- | --- |
| `id`, `name`, `kind` | `kind` is receptacle, gfci, disconnect, transformer, junction_box, switch, light_switch, power_strip, label, other, emt, flex or cord |
| `circuit` | What it carries, the layer's color: `feeder480` (480 V from 1LH-2,4,6), `atomizer400` (400Y/231 V), `r120` (120 V receptacles), `counter` (the GFCI-protected counter), `tl208` (the twist-lock), `lighting`, `other` (not traced) |
| `x_m`, `y_m`, `elev_m` | Position in plan meters: x from the Facilities plan's page-left wall, y down from its page-top wall, height of the center above the floor. Runs give their midpoint |
| `labels` | Every marking as read: ratings, catalog numbers, handwriting, "not readable" where there is a label that can't be read |
| `status` | `readable` (30 rows): its key marking or rating was read off a frame. For a receptacle the NEMA configuration counts, since the slot shapes fix the rating (a T-shaped neutral slot is a 5-20R, 20 A 125 V). `estimate` (68): inferred, such as a receptacle whose face isn't seen or a conduit's route over the roof |
| `position` | `estimate` for every row: placed by eye from the frames, typically within 0.3 m, a run's hidden stretches inferred. See [Camera poses](#camera-poses) |
| `frames` | Up to five frames that show it |
| `transcript` | Up to four of Sterling's remarks about it, with times |
| `links` | What feeds it and what it feeds, by id |
| `notes`, `sources` | Caveats, and the review items (`review/<short>.json`) merged into the row |

208 of the reviews' 223 items are merged into rows. The other 15 are second sightings of the two disconnects, or
things that carry no circuit of the room's: the desk's control box, a duct damper, loose cords and cables lying
unplugged, two empty tubes and a warning sticker.

## How it was made

1. **Download** ([`fetch.sh`](fetch.sh)). YouTube refuses player extraction from GitHub runners, so `yt-dlp`
   went out through the CubXL Pi's network over an SSH SOCKS tunnel (nothing installed on the Pi), capped at 2 MB/s,
   at 1080 × 1920. No captcha or login came up.
2. **Transcripts** ([`transcribe.py`](transcribe.py)): faster-whisper `large-v3-turbo`, with word times.
3. **Frames** ([`segment.py`](segment.py), [`extract.py`](extract.py)). The brief expected a mix of video and still
   photos, but all seven shorts are continuous video: no stretch holds one image long enough to be a still. So the
   sharpest frame of every 0.5 s was kept at full resolution, 2,038 frames, enough to cover each panel, label and
   outlet several times. They are not committed (`extract.py` re-creates them); [`evidence/`](evidence/README.md) has
   the ones the answers rest on.
4. **Review.** Every frame was read for panels, labels, receptacles, conduit and cords, one short at a time, with
   the transcript beside it, and labels were read off enlarged crops ([`crop.py`](crop.py)). The result is
   [`review/`](review). The transformer's kVA, the "1LH-2,4,6" label and the fuses were checked again at full
   resolution.
5. **Merge** ([`inventory.py`](inventory.py)) into rows, with circuits, links and positions, and the views' settings.
6. **Privacy.** Each review flags frames with a face, a reflection of one, paperwork with a phone number, or a name
   card, and [`evidence.py`](evidence.py) refuses those. Every committed frame was also looked at by eye and run
   through OpenCV's YuNet face detector; its few hits were receptacle faces, screws or strut.

## Camera poses

The brief asked for the frames' poses solved against the walk reconstruction, as the walk frames were. That was tried
three ways, and only the third gives poses worth using:

- **Joint structure from motion** ([`prep_sfm.py`](prep_sfm.py), [`run_sfm.py`](run_sfm.py), [`align.py`](align.py)):
  the shorts' frames together with the 320 posed walk frames ([`walkframes.py`](walkframes.py)). The walk frames fit
  their known poses to 0.15 m, but the shorts landed in the wrong places: the transformer's nameplate and the
  disconnects, 6 m apart, came out at the same spot, most frames outside the room. Only 20 frame pairs tied the shorts
  to the walk, none with more than 33 verified matches. Two weeks apart, the light, the clutter and the lenses all
  differ.
- **Matching the shorts' wide frames against every walk frame** ([`match_pairs.py`](match_pairs.py), 35,520 pairs)
  found no pair with 40 verified matches, and **solving the shorts with the walk frames held fixed**
  ([`anchor_sfm.py`](anchor_sfm.py)) registered 547 frames, but put the nameplate's frames beside the disconnects
  again, and gave the same phone lenses of 1,974 px in one short and 554 px in another (at 720 × 1280). Both
  rejected; [`place.py`](place.py) read positions off those models and is
  kept only as a record.
- **Hand-picked landmarks** ([`register.py`](register.py)), as [`../populate/register.py`](../populate/register.py)
  posed walk frames: pixels on door 154-2's leaf and frame, whose plan position is known, with the focal length
  solved too. Vanishing points in two frames put the shorts' lens near **800 px at 1080 × 1920** (close to 100°
  along the long side), half of the walk phones' 1,560 px at that size, so it is not the walk's lens. (The anchored
  solve's 554 px at 720 × 1280 is 831 px at full size: right lens, wrong place.) Two frames of the disconnect
  wall are posed this way: `tiKVW2-SjcM_t089167` from the door alone, to **0.7 px** mean (f 856 px), and
  `tiKVW2-SjcM_t092633`, 3.5 s later, to 2.1 px (f 813 px), from 2 m away at 1.7–1.8 m height.
  [`compare.jpg`](compare.jpg) renders the model from both.

So **the positions in the inventory are placed by eye**, from the frames, the transcript and the walk model's
furniture, and every row says `estimate`. The posed frames did fix one number: the disconnects' centers are at
1.6 m, not the 1.4 m first guessed.

**They also found the model's enclosure 0.28 m short at that corner.** With `tiKVW2-SjcM_t089167` posed on the door
alone, the enclosure's corner with the page-top wall projects to **x = 5.48 m**, about 0.5 m of block wall from door
154-2's frame, while the model, after [`../populate/`](../populate/README.md#camera-poses-from-the-walk), has the face at
5.20 m (0.85 m). Counting blocks in `tiKVW2-SjcM_t092633` (16 in blocks, 8 in courses, scaled by the door frame)
gives 0.55–0.6 m. **The walk's own poses agree** ([`corner.jpg`](corner.jpg) ← [`corner.py`](corner.py)): in
`t0229_B`, posed by the walk's structure from motion, the disconnects on the face reach x = 5.48 m, where the model
has open block wall. The walk's 0.85 m came from `t0209_B`, whose pose was solved from door 154-2's leaf. That pose
fits phone B's video frame 2075, nine frames (0.3 s) before the frame 2083 that
[`../take2/frames.csv`](../take2/frames.csv) now lists for `t0209`, so its landmarks were presumably picked on an
earlier extraction. On frame 2075 the same pose puts the corner at 5.48 m too: the galvanized face mirrors the trash
can that stands in the corner, the mirror line is where face meets block, and it is on the 5.48 m line, while the
model's 5.20 m falls on the face itself.

![Where the enclosure meets the page-top wall, in three posed frames](corner.jpg)

So the enclosure's face is most likely at x ≈ 5.48 m, and the enclosure about 5.5 m (18 ft) long if its far end is
at the page-left wall. A tape measure from the corner to door 154-2's frame would confirm it before the model's
enclosure ([`../scene/lab.js`](../scene/lab.js), which every render shares) is lengthened. Until then the electrical
layer stays on the model's face: the disconnects and the strip-door light switches are drawn on the face at
x = 5.20 m, at their distances from the page-top wall.

## Not done, and why

- **No still photos to extract:** the shorts are all video (step 3).
- **No panel, breaker or directory** in any short, so the questions on 1PA-3,5, spare breaker space and 1PA's
  directory are "not visible". E1.0's 40 A 3P breaker in the feeder panel isn't seen either.
- **Only two of the shorts' frames have poses,** both of the disconnect wall. Of the fly-through's 15 stops, the first
  looks from one of them; the rest stand 2 m out from their item, or where a chair or bench would block that, at a
  camera set by hand (`STOP_LIST` in [`inventory.py`](inventory.py)), not at the frame's own camera.
- **Ratings not legible:** the red IEC 60309 wall receptacle (E1.0 says 32 A), the loose fuses on the sink counter,
  and a few 5-20R covers.
- **Routes over the enclosure roof and through the ceiling are partly inferred:** the two transformer EMTs are seen
  leaving the disconnects and arriving at the transformer, not the whole way.

## Reproduce

```bash
export WORK=/tmp/elec
bash electrical/fetch.sh                                   # into $WORK/dl and $WORK/walk, through a lab Pi's SOCKS tunnel
python electrical/transcribe.py large-v3-turbo electrical/transcript $WORK/dl/*.a.m4a
for v in $WORK/dl/*.v.mp4; do python electrical/extract.py "$v" $WORK/frames/$(basename "$v" .v.mp4); done
python electrical/walkframes.py $WORK/walk/ThrgsDuzFO0.v.mp4 $WORK/walk/TAVhYo-cam0.v.mp4 $WORK/walkframes
python electrical/inventory.py                             # inventory.csv and inventory.json
python electrical/evidence.py $WORK                        # evidence/
python electrical/register.py                              # poses.json from landmarks.json
node electrical/posecheck.mjs $WORK/renders tiKVW2-SjcM_t089167 tiKVW2-SjcM_t092633
POSES=../populate/sfm_poses.json SIZE=640x360 node electrical/posecheck.mjs $WORK/renders t0208_B t0229_B
python electrical/compare.py $WORK/renders $WORK/walkframes
python electrical/corner.py $WORK/walk/TAVhYo-cam0.v.mp4
EL_FPS=12 node render.mjs electrical                       # overview.png, plan.png, tour.mp4, tour.gif
```
