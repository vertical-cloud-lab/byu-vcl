# ME 250 bond-energy track on the H2D: sliced, not sent (2027-01-02)

Asked for in [issue 627](https://github.com/vertical-cloud-lab/byu-vcl/issues/627): one plate on the H2D,
[`energy_well_track_gate.stl`](https://github.com/vertical-cloud-lab/byu-vcl/blob/6e2b9de/hardware/me250-bond-energy-track/energy_well_track_gate.stl)
from `me250-bond-energy-track` at `6e2b9de`, with one PLA on the left nozzle at 0.4 mm: 0.20 mm Standard, 2 walls,
12 % infill, no supports, no scaling. It was a `@claude-print` run, approved and started at 11:24 UTC.

**It wasn't sent, because both of the H2D's nozzles were 0.6 mm** (left Standard, right High Flow) on Studio's Device
page. CLAUDE.md requires every nozzle a print uses to be 0.2 or 0.4 mm. So the run posted the frame, sliced the file for
a 0.4 mm left nozzle, and waited for a person until the cutoff it had stated in the thread.

| File | What |
|---|---|
| [`20270102T113103Z_h2d_camera_studio.jpg`](20270102T113103Z_h2d_camera_studio.jpg) | The first frame, from the Device page's live view: the plate is empty (mean luma 110/255) |
| [`20270102T113029Z_h2d_control_panel.png`](20270102T113029Z_h2d_control_panel.png) | Temperatures, AMS and nozzles (0.6 Std, 0.6 UHF) |
| [`20270102T113029Z_h2d_job_panel.png`](20270102T113029Z_h2d_job_panel.png) | The last job, `pen_holder`, at 100 % |
| [`20270102T113234Z_h2d_hms.png`](20270102T113234Z_h2d_hms.png) | Assistant (HMS): two maintenance reminders, no faults |
| [`frames/`](frames/) | Later frames and nozzle labels from the wait, all unchanged |
| [`sliced/`](sliced/) | The plate sliced for a 0.4 mm left nozzle, ready to send once one is installed, with [`gcode_check.json`](sliced/gcode_check.json) and Studio's preview |
| [`print.json`](print.json) | Timeline, checks and settings |

| UTC | Step |
|---|---|
| 09:55 | Issue opened; the run waited for approval |
| 11:24 | Approved and started |
| 11:25 | `setup_runner.sh` failed: Bambu has removed the pinned 02.08.02.61 AppImage from its GitHub release (HTTP 404) |
| 11:27 | Studio 02.09.02.65 up instead (the same script with the three pins changed), and the recording started |
| 11:27:54 | *Log In* pressed. Bambu asked for the authenticator code, not an e-mailed one |
| 11:28:11 | Code confirmed (the first `bambu-totp` code worked). *No* to syncing presets |
| 11:29:17 | Device page: Studio had picked an A1 mini, which was mid-print on another job and wasn't touched. Selected the H2D: idle, heaters off, nozzles 0.6 mm and 0.6 mm |
| 11:31:03 | Camera frame: the plate is empty |
| 11:32:34 | HMS: two maintenance reminders (lubricate the threaded rods; clean and lubricate the linear rails and rods) |
| 11:34:09 | Frame and verdict posted at the top of the tracking comment |
| 11:35–11:41 | Sliced for the left nozzle at 0.4 mm and exported |
| 11:43–13:15 | Thread polled every 30 s, with a Device-page frame every 5–6 min: no reply, and the plate, nozzle labels and job panel unchanged |
| 13:15:45 | Signed out of the Bambu account; Studio closed, its config and the raw recording deleted |

## What was new

- **Bambu removed the 02.08.02.61 assets from its GitHub release**, so `setup_runner.sh` on `main` stops at the
  download with a 404. With the three pins changed to `v02.09.02.65`,
  `BambuStudio_ubuntu24.04-v02.09.02.65-20261208142859.AppImage` and its GitHub digest
  `7a94fed5e851157dd6ec18877a7657dd6d6407284c592736d3144555ed5bc04c`, the rest of the script worked unchanged, with
  Studio up in 30 s. The network plug-in came as `linux_02.09.02.50.zip`. The unmerged issue 401 branch had already
  moved the pin to 2.9.2.
- **Studio 2.9.2's login** opened a 499 × 627 window with the e-mail field at (960, 342), the password at (930, 392)
  and *Log In* at (960, 470), with Studio maximized. In the authenticator dialog, the first box was at (778, 544) and
  *Confirm* at (960, 640).
- **Studio 2.9.2's printer panel for the H2D** has a *Single-diameter mode* with a *Left Nozzle* / *Right Nozzle*
  toggle for the nozzle in use. The nozzle's edit icon opens a list of diameters. Under Xvfb, each diameter's submenu
  (*Standard*, *High Flow*, *E3D High Flow*) opened on a click, not on hover or the arrow keys. After picking
  0.4 mm *Standard*, Studio made the right nozzle the one in use. Clicking *Left Nozzle* in the toggle fixed that and
  switched the process preset to `0.20mm Standard @BBL H2D`.
- **The first slice asked to sync the nozzles and AMS from the printer** (*Sync now* / *Later*). *Later* keeps the
  0.4 mm setting; *Sync now* would have read in the printer's 0.6 mm nozzles. A one-time *First Guide* prompt (a tutorial video) followed: *No*.
- **Reading the slice:** in single-diameter mode, `slice_info.config` lists `nozzle_diameters` as `0.4,0.4`. The
  filament still maps to one nozzle (`filament_maps` 1, `first_extruder` 0), and the start G-code names only the left
  one: `T1001`, then `M104 S220 T1` (Studio's left nozzle is physical extruder 1 under `physical_extruder_map` 1,0).
  There's no prime tower. The left-nozzle print of 2026-11-19 on this printer
  ([issue 354](https://github.com/vertical-cloud-lab/byu-vcl/blob/6fa1991/bambu/evidence/2026-11-19/issue-354-cubxl-studio/gcode_check.json))
  had the same tool and heater commands.
- **The live view closes itself** after about 5 minutes with nothing printing. In the taller layout, the green ▶ is
  at (296, 814) and its center is white, so look for the green on its rim, around (295, 805).
- **Recording:** nothing was printed, so it wasn't published. The raw segments include the login, so they were
  deleted.
