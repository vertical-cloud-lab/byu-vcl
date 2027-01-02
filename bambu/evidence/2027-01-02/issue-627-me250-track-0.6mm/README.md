# ME 250 bond-energy track on the H2D, left 0.6 mm nozzle (2027-01-02)

Asked for in [issue 627](https://github.com/vertical-cloud-lab/byu-vcl/issues/627#issuecomment-8308338740): one plate on
the H2D, [`energy_well_track_gate.stl`](https://github.com/vertical-cloud-lab/byu-vcl/blob/6e2b9de/hardware/me250-bond-energy-track/energy_well_track_gate.stl)
from `me250-bond-energy-track` at `6e2b9de` (the track and its loose release bar, as laid out), on the **0.6 mm Standard
nozzle already in the left position**. The settings were `0.18mm Balanced Quality @BBL H2D 0.6 nozzle`, 2 walls, 12 %
infill, no supports, no scaling, Textured PEI and blue PLA from AMS slot A4. Sterling asked for 0.6 mm explicitly, which
set aside, for this print, CLAUDE.md's rule that every nozzle a print uses be 0.2 or 0.4 mm. The
[morning run](https://github.com/vertical-cloud-lab/byu-vcl/blob/49cdaea/bambu/evidence/2027-01-02/issue-627-me250-track/README.md)
had stopped on that rule.

It was a `@claude-print` run, started at 13:52 UTC. **It printed: sent at 14:16:25 UTC, finished at 17:30:38 UTC**
(07:16 to 10:30 MST), 3 h 14 min from Send. Studio had estimated 2 h 55 min 35 s. The parts were left on the plate.

![The track and bar on the plate, 30 s after the finish](20270102T173104Z_h2d_camera_finished.jpg)

**Recording:** [13 min 39 s on YouTube](https://www.youtube.com/watch?v=11lrMw5to7s) (unlisted), with chapters: the
Device page, slicing and Send at 3x, the start at 8x, the first layer at 4x, the print at 32x and the finish at 2x. The
login is cut out and the camera pane's upper corners are blurred.

| File | What |
|---|---|
| [`20270102T140656Z_h2d_camera_studio.jpg`](20270102T140656Z_h2d_camera_studio.jpg) | The first frame, from the Device page's live view: the plate is empty (mean luma 110/255) |
| [`20270102T140656Z_h2d_control_panel.png`](20270102T140656Z_h2d_control_panel.png) | Temperatures, AMS and nozzles (0.6 Std left, 0.6 UHF right) |
| [`20270102T140656Z_h2d_job_panel.png`](20270102T140656Z_h2d_job_panel.png) | The last job, `pen_holder`, at 100 % |
| [`20270102T140818Z_h2d_hms.png`](20270102T140818Z_h2d_hms.png) | Assistant (HMS): the same two maintenance reminders as the morning run, no faults |
| [`20270102T141542Z_h2d_camera_presend.jpg`](20270102T141542Z_h2d_camera_presend.jpg), [`20270102T141542Z_h2d_control_panel_presend.png`](20270102T141542Z_h2d_control_panel_presend.png) | The frame and nozzles just before Send: unchanged |
| [`send_dialog.png`](send_dialog.png) | The Send dialog as sent |
| [`20270102T141650Z_h2d_job_panel_aftersend.png`](20270102T141650Z_h2d_job_panel_aftersend.png) | The job panel right after Send |
| [`20270102T173104Z_h2d_camera_finished.jpg`](20270102T173104Z_h2d_camera_finished.jpg), [`20270102T173104Z_h2d_job_panel_finished.png`](20270102T173104Z_h2d_job_panel_finished.png), [`20270102T173104Z_h2d_control_panel_finished.png`](20270102T173104Z_h2d_control_panel_finished.png) | The finish: the parts on the plate, the job at 376/376 *Finished*, heaters off |
| [`20270102T173128Z_h2d_hms_after.png`](20270102T173128Z_h2d_hms_after.png) | HMS after the print: the same two reminders, nothing new |
| [`frames/`](frames/) | Camera frames through the print, named by UTC time and layer |
| [`sliced/`](sliced/) | The sent plate ([3MF](sliced/energy_well_track_gate_H2D_left0.6_PLA.gcode.3mf)), [`gcode_check.json`](sliced/gcode_check.json) and Studio's previews |
| [`monitor.jsonl.gz`](monitor.jsonl.gz) | The watcher's readings every 10 s (OCR of the Device page) |
| [`print.json`](print.json) | Source, settings, checks, the go, Send options, estimates against the actual times, timeline, monitor and recording |

## Timeline (UTC)

| Time | What |
|---|---|
| 13:50:13 | `@claude-print` request; the run waited for approval |
| 13:53:22 | Recording started; Studio 02.09.02.65 up 33 s after setup began |
| 14:05:00–14:06:01 | Login: password, then the authenticator code, accepted first try (cut from the video) |
| 14:06:56 | First frame: H2D idle, plate empty, left 0.6 mm Standard, right 0.6 mm High Flow |
| 14:07:32 | Frame posted at the top of the tracking comment; the thread polled about once a minute from here on |
| 14:12:30 | Sliced: 2 h 55 min 35 s, 173.64 g, 376 layers |
| 14:15:42 | Frame before Send: unchanged, still idle, same nozzles |
| 14:16:25 | **Send**, with no replies in the thread after 8 min 53 s |
| 14:16:38 | Upload done; start sequence (foreign-object check, hotend type detection, filament change, flow calibration, bed leveling about 14:22–14:26, vibration compensation) |
| 14:27:33 | Layer 1 |
| 14:48:05–14:56:08 | Layer 18, the solid floor across the base, the longest layer |
| 15:56:54 | Layer 100 |
| 16:49:15 | Layer 200 |
| 17:21:52 | Layer 300 |
| 17:30:38 | **Finished**, 376/376 |
| 17:31:04 | Photo of the parts on the plate |
| 17:33:51 | Signed out of Bambu; Studio closed and its config deleted at 17:34:19 |
| 17:38:14 | Video uploaded (unlisted); raw recording deleted |

## What was new this run

- **Setup:** `main` pins Studio 02.08.02.61, whose AppImage Bambu has taken down. This branch carries the 02.09.02.65 pin
  from `claude/issue-627-20270102-1124` (`49cdaea`). Piping `setup_runner.sh` through `tail` never returned, because
  the recorder's subshell kept stdout open. Killing the `tail` left Studio, Xvfb and ffmpeg running.
- **Studio had the A1 mini open** on the Device page at login. It was showing its last job, finished. Nothing on it was
  touched; the H2D was picked from the printer list.
- **Sync info** opened a *Parameter recommendation* popup (clumping detection), closed without changes, and then asked to
  continue to sync filaments. In *Nozzle and Filament Sync*, filament 1 went to A4 on the Mapping tab, with
  *Add unused AMS filaments* unticked. Filament grouping was set to *Custom*, with filament 1 on the left nozzle.
- **Prime tower:** the box stayed ticked, but with one filament the G-code has none (`enable_prime_tower` 0).
- **Send dialog defaults** were timelapse On, bed leveling Auto, flow calibration Auto and nozzle offset calibration
  Off. It went with timelapse Off, bed leveling On, flow calibration On and nozzle offset Off.
- **Times:** start-up took 11 min from Send to layer 1; the first layer took about 8 min; layer 18 took about 8 min.
  Printing took 3 h 03 min against a model estimate of 2 h 50 min, and Send to finish was 3 h 14 min against 2 h 56 min.
- **Watcher:** `watch_studio.py` needs Pillow and tesseract (`tesseract-ocr`, `tesseract-ocr-eng`), and Pillow
  installed with `pip install --user` isn't seen under `python3 -I`, so run it with plain `python3`. Its OCR read the
  right nozzle's `/0` target as `70` and `100%` as `100«`, so its finish check never fired. The bed and chamber
  temperatures never read on the H2D layout. It ran in 25 min chunks (background commands stop at 30 min), with gaps of
  35 s and 51 s between them.
- **The 3MF's Designer fields** (Designer, DesignerCover, DesignerUserId) were blanked before commit. The plate G-code and
  its MD5 are unchanged.
