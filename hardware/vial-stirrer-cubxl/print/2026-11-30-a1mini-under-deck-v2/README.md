# Two under-deck stir modules (v2) on the A1 mini, black PLA (2026-11-30)

@benwhitney5463 asked on [PR #348](https://github.com/vertical-cloud-lab/byu-vcl/pull/348) with
`@claude-print`: *"use an A1 mini to print two new stir modules. Include supports where needed, and
use white PLA."* A module here is the [under-deck](../../under-deck/README.md) design with the
[v2 frame](../../under-deck/README.md#v2-of-the-frame-2026-11-24-the-hall-sensors-hole-the-cable-a-wider-bore)
of 2026-11-24 and the 2026-11-04 base, so each one takes four printed parts.

**Outcome: printed, with no pause, dialog or HMS alert.** Sent from Bambu Studio at 22:37:21 UTC.
Layer 1 at 22:44:17, layer 100/100 at 00:38:04, and the print ended at about 00:38:26: 121 min
after Send, against Studio's 1 h 59 min 45 s plus start-up. The parts were still on the plate at
00:40:05, when the run signed out.

| The parts on the plate, 00:40:05 UTC | Layer 13, 23:32:01 UTC |
|---|---|
| <img src="frames/20261201T004005Z_finished_parts_zoom.jpg" width="440"> | <img src="frames/20261130T233201Z_L13.jpg" width="400"> |

*Left: the bed forward after the print, from Studio's live view, enlarged. Front, the two bases
with their vents. Left, the two v2 frames with their bores and bosses. Middle, the two collars,
fingers up, still on their tree supports. Back, the two magnet carriers. Right: the frames at
layer 13, with the toolhead behind them.*

## What was printed

| | |
|---|---|
| Parts, two of each | [`base_compact.stl`](../../stl/compact/base_compact.stl) (the 11-04 base: cable notch in −X, no board stop; `424cd46`), [`frame_v2.stl`](../../stl/under-deck/frame_v2.stl) (`e8db091`), [`collar.stl`](../../stl/under-deck/collar.stl) (unchanged since the 11-20 print, `20c21e6`) and [`magnet_carrier.stl`](../../stl/magnet_carrier.stl). All in their STL orientation: base floor down, frame fan face down with the bosses up, collar keys down, carrier pockets up |
| Printer | "Thumbelina, the A1 Mini": 0.4 mm stainless nozzle, standard flow, read off the printer ([Printer Parts](20261130T222205Z_thumbelina_printer_parts.png)). Textured PEI plate |
| Filament | **Black PLA**, AMS Lite A3, Studio's `Bambu PLA Basic @BBL A1M` profile. Nozzle 220 °C, bed 65 °C |
| Process | `0.20mm Standard @BBL A1M` with `BUILD.md`'s changes: 4 walls (from 2), 30 % grid infill (from 15 %), 0.15 mm elephant-foot compensation (from 0). Per object: the two **collars** with tree supports (auto, 30°, on the build plate only), the two **carriers** at 100 % rectilinear infill (`BUILD.md`: "It has to come out flat") |
| Left as Bambu has them | no supports on the other parts; auto brim, which made none; circle compensation off; 0.2 mm layers |
| Studio's estimate | 100 layers to 20.0 mm, 53.68 g (17.71 m, 1.66 g of it support), 2 h 0 min ([result](20261130T223430Z_slice_result.png), [preview](20261130T223430Z_slice_preview.jpg)) |
| Send options | job `under_deck_stirrer_v2_x2`, PLA → A3, timelapse off, bed levelling and flow dynamics calibration on ([dialog](20261130T223720Z_send_dialog.png)) |
| File sent | [`sent/under_deck_stirrer_v2_x2_A1mini_0.4_PLA_black.3mf`](sent/under_deck_stirrer_v2_x2_A1mini_0.4_PLA_black.3mf): Studio's own upload copy, with only `DesignerUserId` blanked. Plate G-code MD5 `0ac048318d2a15e16ee1347e40cb1852`, the same as the slice checked in [`gcode_check_presend.json`](gcode_check_presend.json) |

**Where supports were needed, and where not.** Ben asked for supports where needed. Read off the
STLs (downward faces below 30° from horizontal, other than the bed face):

- **Collar: 444 mm² over the bed**, the undersides of its bars and ring, 3 mm up on the keys. This
  is the one part that needs supports, as on 2026-11-20. The G-code has them under the two collars
  only, z 0.2–2.8 mm.
- **Base: none that needs supports.** Its downward faces are the roofs of the +X and +Y vent slots
  (26 mm bridges through the 1.6 mm walls, z 12.1, 15.1 and 18.1) and the two key pockets in its
  bed face (2.1 mm deep, about 7 mm across). Both bridge, as on the 10-28 base, which printed
  without supports. Switched on for the whole plate, supports could also have gone into the key
  pockets, since the preset doesn't skip bridges (`bridge_no_support` 0). So they are switched on
  for the collars alone.
- **Frame v2 and carrier: no overhangs.**

**Black PLA, not white.** Neither A1 mini had white PLA loaded. Thumbelina's AMS Lite had blue PLA
(A1), nothing in A2, black PLA (A3) and white PETG (A4). Tinkerbell had only blue PLA, on its
external spool. The tracking comment asked for white PLA in A2 or another choice, and Ben replied at
22:27:24 UTC: *"Print with black PLA"*.

**PLA, not PETG.** `BUILD.md` asks for PETG and warns that PLA can warp when the stirrer runs warm.
Ben asked for PLA, as on 2026-11-20, so this is a deliberate choice.

**After the parts come off:**
- Cut the collars' tree supports away from under their bars and ring. The keys printed on the
  plate, so their fit in the slots isn't affected.
- Assemble each frame on four 0.5 mm M3 washers at the fan's corners, since v2 has no pads
  ([Building v2](../../under-deck/README.md#building-v2)).
- The heat-set inserts go into the frame's two bosses (from the top) and the base's fan posts.

## The plate check

This followed the 2026-10-23 rule: the frame comes first, the run reads the plate, the thread
gets at least 90 s to object, and a fresh frame is taken before Send.

| First frame, 22:21:49 UTC | Before Send, 22:36:03 UTC |
|---|---|
| <img src="20261130T222149Z_thumbelina_camera_first.jpg" width="400"> | <img src="20261130T223603Z_thumbelina_camera_presend.jpg" width="400"> |

- **22:21:26 and 22:21:49, the first frames:** Studio's live view of Tinkerbell
  ([frame](20261130T222126Z_tinkerbell_camera_first.jpg), [Device page](20261130T222126Z_tinkerbell_device_page.jpg))
  and of Thumbelina ([Device page](20261130T222149Z_thumbelina_device_page.jpg)).
  - Both plates were empty and bright enough to tell: only the textured plate and faint outlines
    of an old first layer.
  - Behind Thumbelina's bed, off the plate: a red bin of black parts, a black perforated platform
    and AprilTag markers.
  - Thumbelina was idle with no job, heaters off, HMS empty ([HMS](20261130T222225Z_thumbelina_hms_empty.png)).
    Tinkerbell was idle, its last job (`pocket_fit_keys_2T_2V`) finished.
- **22:23:38, posted** at the top of the tracking comment, with the state, the files, the nozzle,
  the plate type and my read of the plate, and the question about white PLA.
- **22:27:24, Ben's reply:** *"Print with black PLA"*.
- **22:36:03, the second frame:** unchanged. Over the plate, the mean absolute difference from the
  first frame was 7.4 of 255 (mean luma 115.1 and 117.9), from lighting and the live view's
  different scale. A person in the background is blurred in the committed copy. HMS was still
  empty at 22:35:42 ([HMS](20261130T223542Z_thumbelina_hms_presend.png)).
- **22:37:21, Send,** 13.7 min after the post. The thread was polled at 22:23:48, 22:25:28,
  22:26:49, 22:29:02, 22:32:22, 22:34:30, 22:35:35, 22:36:40 and 22:37:18. Nothing else came in.

## Timeline (UTC)

| | |
|---|---|
| 22:16:10 | Request. The run waited for approval in the `bambu-print` environment, and its first command ran at 22:17:41 |
| 22:18:15–22:18:56 | `setup_runner.sh`: apt (18.5 s this time), the AppImage, the plug-in. Screen recorder started at 22:18:42. Studio up, logged out |
| 22:19:17–22:19:57 | Logged in with the password and an authenticator code from `bambu-totp`. No e-mailed code |
| 22:20:12–22:22:25 | Device page: Thumbelina and Tinkerbell, live views, Printer Parts (0.4 mm), HMS (empty) |
| 22:23:38 | Frames posted at the top of the tracking comment, with the question about white PLA |
| 22:24–22:32 | Prepare: *Sync info* (0.4 mm), the four STLs imported, copied and arranged; 4 walls, 30 %, 0.15 mm EFC; supports on the collars, carriers at 100 % |
| 22:27:24 | Ben: *"Print with black PLA"* |
| 22:32:44 | First slice: Studio warned of G-code path conflicts between a collar and a base at layer 2. The default Arrange had left the collars' supports too close to the bases |
| 22:34:30 | Arranged with 8 mm gaps and sliced again: 2 h 0 min, 53.68 g, no warnings. G-code checked |
| 22:36:03 | Second frame, unchanged |
| 22:37:21 | *Send* |
| 22:38–22:44 | Filament change to A3, nozzle clean (22:40:58), bed levelling (22:41:31), flow calibration (22:42:48) |
| 22:44:17 | Layer 1 |
| 23:01:33 | Layer 4, 19 % |
| 23:20:55 | Layer 11, 35 % |
| 23:58:53 | Layer 24, 66 % |
| 00:18:09 | Layer 44, the frames' last |
| 00:28:55 | Layer 73, 91 % |
| 00:38:04 | Layer 100/100 |
| 00:38:26 | Print ended: the *Printing* label gone, heaters set to 0 |
| 00:40:05 | The parts on the plate, from the live view |
| 00:40:37 | HMS: empty ([after](20261201T004020Z_thumbelina_hms_after.png)) |
| 00:40:59 | Signed out of the Bambu account. Studio closed, and its config and slice cache deleted, at 00:41:24 |

The nozzle held 218–221 °C and the bed 65 °C throughout. The GitHub token was re-minted at
22:57, 23:44 and 00:30 with `scripts/refresh_github_app_token.py`.

The last watcher chunk stopped at 00:39:55 on "hard limit: nozzle 541 °C". That was an OCR misread
of the cooling nozzle after the print had ended: its target was 0, it read 140 °C at 00:39:44,
and the screen showed 148 °C at 00:40:05.

## Files

| File | What |
|---|---|
| [`print.json`](print.json) | The request, the printers checked, the plate check and the reply, the slice and what was changed in the GUI, the Send options, the watch and the timeline |
| `*_camera_first.jpg`, `*_camera_presend.jpg` | The frames before Send: Thumbelina's two, and Tinkerbell's first |
| `*_device_page.jpg`, `*_printer_parts.png`, `*_hms_*.png` | The printers' state, Thumbelina's nozzle, and HMS before Send and after the print |
| `*_slice_result.png`, `*_slice_preview.jpg`, [`gcode_check_presend.json`](gcode_check_presend.json), [`check_gcode.py`](check_gcode.py) | The slice, and the check of its G-code: settings, the 8 objects, supports only in the collars (z 0.2–2.8 mm), the heaters (220 °C, bed 65 °C) and the single filament (`M620 S0A`, `T0`) |
| `*_send_dialog.png`, `*_started_job_panel.png`, `*_job_panel_finished.png` | Send, the start and the finish |
| [`sent/`](sent/) | The file Studio uploaded |
| [`frames/`](frames/) | Five frames from the live view during the print (`watch_studio.py`), and the finished parts. The room is blurred in all of them |
| [`recording/`](recording/) | The cut screen recording, [`under_deck_stirrer_v2_A1mini_2026-11-30.mp4`](recording/under_deck_stirrer_v2_A1mini_2026-11-30.mp4), 7.1 min, with [chapters](recording/under_deck_stirrer_v2_A1mini_2026-11-30_chapters.txt): Studio's setup, the printers, slicing and Send at 2–8×, then the print at 30–60×. The login, the account's home page and menu, and the sign-out aren't in it, and the room is blurred in the camera pane. It's made by [`cut_recording.py`](recording/cut_recording.py) (the 2026-11-20 cutter) from the two cut plans, and an OCR pass over every half second found no account name in it. The raw recording was deleted. It isn't on YouTube, because a print run has no YouTube token |
