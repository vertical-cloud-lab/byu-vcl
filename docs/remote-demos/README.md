# Remote-access demos: what the lab can run from anywhere

This is the list of cloud-experimentation demos for talks and visitors: hardware in the lab that a
comment on GitHub can drive, from anywhere. It was written for Sterling's MRS talk on **Monday 2026-11-30,
2:00 PM ET (12:00 PM MT in Provo)**, a 30-minute slot ([#437](https://github.com/vertical-cloud-lab/byu-vcl/issues/437)).

**Checked 2026-11-29, 05:58–06:20 UTC (Sat 22:58–23:20 MST), read-only.** I pinged devices, read
service status and logs over SSH, listed the YouTube channels, read the printers' LAN status and read the last
runs in each thread. Nothing moved, nothing printed and no service was restarted. Anything marked
*(from the thread)* was read from GitHub, not checked on the device.

> [!WARNING]
> **Reject [run 46229971966](https://github.com/vertical-cloud-lab/byu-vcl/actions/runs/46229971966).** The first copy
> of the #437 request mentioned the print trigger, so it started a `bambu-print` run that is still waiting for
> approval. If someone approves it, it gets the whole Bambu login. Reject it: open the run, **Review
> deployments**, then **Reject**.

## Ranked for a live slot in a 30-minute talk

The ranking weighs three things: how reliable the demo is, how soon the audience sees something move, and how few
people have to be in the lab. "Ready" means it could be started now. "Ready with a person" means someone has to
be at the device.

| # | Demo | Today | First visible motion after the comment | People in the lab | Approval gate | Where the audience watches | Last verified run |
|---|---|---|---|---|---|---|---|
| 1 | [Print on Thumbelina, the A1 mini in the PiPER cell](#1-print-on-the-a1-mini-in-the-piper-cell-watched-on-the-arms-live-camera) | **Ready** (an approver has to click) | 20–35 min, so start it at about 11:15 MT | None to start. Someone takes the part off later | `@claude-print`: a member of `bambu-print-approvers` approves (the requester can approve their own) | **YouTube live**: the PiPER front cam, which shows the printer | `@claude-print` on an A1 mini: 2026-11-23 (Tinkerbell). Thumbelina's last real print was 2026-11-13 |
| 2 | [PiPER arm lifts and lowers](#2-piper-arm-lifts-and-lowers) | **Ready with a person** (plus a prep run Monday morning) | 2–4 min; one cycle is 32 s | `jss265` at the E-stop | Plain `@claude` (write access). Robot-arms' CLAUDE.md requires the request to ask for motion and to say the workspace is clear | **YouTube live**: the same front cam | 2026-11-03 |
| 3 | [CubXL pipette test](#3-cubxl-pipette-test) | **Ready with a person** (plus a rehearsal Monday morning) | 3–5 min. The run itself is 12 steps in 2¼ min | `benwhitney5463` sets up the deck and stands by | Plain `@claude` in byu-vcl | Deck-camera stills posted in the thread. A live view needs an SSH tunnel, and there is **no YouTube stream** | Full protocol: 2026-11-18 (45/45). Pipette test: 2026-10-20 (12/12) |
| 4 | [Powder doser: dose 0.5 g of salt](#4-powder-doser-dose-05-g-of-salt) | **Not ready**. Ready with a person once the camera is fixed and salt is loaded | 3–10 min. A dose takes 60–114 s | One person fixes the camera, loads salt and empties the beaker. Someone on call during the talk | Plain `@claude` in powder-doser | YouTube live: the powder-doser stream, which is **down** (`No cameras available!`) | 2026-11-24 (3 g of CMC) |
| 5 | [EZstat potentiostat over Remote Desktop](#5-ezstat-potentiostat-over-remote-desktop) | Ready with a person | 5–10 min | `benwhitney5463` wires a resistor or cell | Plain `@claude` in byu-vcl | EZware screenshots in the thread | 2026-10-27 |
| 6 | [OT-2: lights, home, one photo](#6-ot-2-lights-home-and-one-photo) | **Not ready**. Its API returns HTTP 500 | 2–4 min once fixed | A person power-cycles the OT-2 and clears the deck | Plain `@claude` in byu-vcl | Stills from the OT-2's own camera. **No stream**, since its overhead camera left | 2026-11-17 (lights and home) |
| 7 | [Print, then the arm takes it off the plate](#7-print-then-the-arm-takes-it-off-the-plate) | **Not ready** (days of work) | — | — | Both of the above | — | Never on hardware. Simulation only, 2026-11-28 |
| — | [Cloud only: no hardware moves](#cloud-only-nothing-moves-always-ready) | **Ready** | 2–5 min | None | Plain `@claude` | The thread | Air monitor reporting at 06:13 UTC on 11-29 |

**My pick for Monday:** start #1 at about 11:15 MT so the print is under way on the live stream when the talk starts.
Run #2 live during the talk, on the same stream, with `jss265` at the E-stop. If Ben is in the lab, add #3 as a
second live run. If no one can be in the lab, #1 alone still shows real hardware working live, and the cloud-only
demos fill the slot.

### Two-minute recorded fallbacks for the top picks

YouTube won't play video on a CI runner, so I couldn't watch these. Scrub them on a laptop before the talk.

| Pick | Fallback (all public or unlisted) |
|---|---|
| 1. Print | [Programmatic Control of A1 Mini with Bambu Studios](https://www.youtube.com/shorts/1yd6uGEiL3c) (short), then 1–1.5 min of [Teleoperation and Print Removal with SO-101 Leader and PiPER](https://youtu.be/QHEysggd8S4) (5:59). Going by its title, it includes a print being taken off the plate |
| 2. Arm | [PiPER camera-guided tape pick, test 2 run 4](https://www.youtube.com/watch?v=M5MEyZLKfgI) (1:32, 2026-10-16), plus the 32 s real-time [relay run GIF](https://github.com/vertical-cloud-lab/robot-arms/blob/572bf20/PiPER%20Sandbox%20Scripts/runs/2026-11-03_relay/run3_eufi.gif) from the 11-03 `@claude` run. [Teleoperation between SO-101 Leader and PiPER](https://youtu.be/E3Q9NqakqIE) (4:21) is the longer alternative |
| 3. CubXL | [Mix testing protocol on CubXL](https://www.youtube.com/shorts/wLhKt2Qzj70) and [First successful pipette test run](https://www.youtube.com/shorts/wlEIIyHLlxs) (shorts), then the first minute of [Stir Module test on CubXL](https://youtu.be/0IfUjj3Lzdk) (4:02) |
| 4. Powder doser | The 47 s slide video of Claude dosing 8 g of Al 4047 (`docs/videos/2026-09-30-al4047-claude-dose/al4047_claude_dose_slide.mp4` in powder-doser, [PR #174](https://github.com/vertical-cloud-lab/powder-doser/pull/174)), then a remote 1 g salt dose from the 15 Aug livestream ([at 3:33:55](https://www.youtube.com/live/XJ5TRApc6pI?t=12835)). Don't use the 3 Sep clip (`xjtJNMo8DKw`), which shows salt scattered |

## What moved recently

- **The OT-2's overhead camera and its network link left on 2026-11-10.** The Pi 5 and HQ camera behind
  `RPI_STREAM_CAM_HOSTNAME` went to the Borys lab at the University of Utah
  ([PR #340](https://github.com/vertical-cloud-lab/byu-vcl/pull/340),
  [digital-wetlab #92](https://github.com/vertical-cloud-lab/digital-wetlab/issues/92)). **The OT-2 itself is still
  BYU's and still in the lab.** The lab controls it: Timothy Commins worked at it from 11-16 to 11-20 *(from the
  thread)*.
- **The OT-2 is now reached through the CubXL Pi, over USB.** On 2026-11-17 its USB cable went into the CubXL Pi
  (des4), and an `ot2-usb` NetworkManager profile there gives it a link-local network
  ([#349](https://github.com/vertical-cloud-lab/byu-vcl/issues/349#issuecomment-6935312729)). It was still active
  today, on `eth1`. That profile is documented only on unmerged `claude/issue-349-*` branches, and CLAUDE.md's
  "Reaching the OT-2" still describes the old Pi. So des4 now carries three jobs: the CubXL, the OT-2 link, and the
  link to the EZstat PC on `eth0`. Rebooting it takes all three down.
- **The OT-2 was left mid-calibration.** Today `GET /sessions` lists a `pipetteOffsetCalibration` session created
  2026-11-17 00:22 UTC. `GET /robot/lights` says the lights are on, and `GET /health` returns HTTP 500
  (`exceptiongroup.ExceptionGroup: unhandled errors in a TaskGroup`). Per #349, the bare nozzle was left 40 mm above
  slot 8 and the P300 has no tip length or offset saved.
- **The replacement OT-2 camera Pi isn't built.** The Pi 5, its power supply, the card and the lens have arrived.
  The HQ camera and the Cat6 cable are still missing as of 11-24, and none of the 11 rebuild steps are done
  ([digital-wetlab #92](https://github.com/vertical-cloud-lab/digital-wetlab/issues/92), *from the thread*).
- **The atomizer-room camera (`picam-ot2`) is off the tailnet.** `OT2_STREAM_CAM_HOSTNAME` no longer resolves. It
  wasn't visible on 10-30 either ([#312](https://github.com/vertical-cloud-lab/byu-vcl/issues/312)), and its last
  broadcast was on 11-09 (from the playlist).
- **The powder-doser camera (`picam-d1pr`) can't see its camera.** Its Pi is online and `device.service` is running,
  but `rpicam-hello --list-cameras` says `No cameras available!`. So ffmpeg gets text instead of video and the
  stream never starts. Every broadcast since 2026-11-28 12:00 UTC is stuck at "upcoming". The last one that went
  live began 2026-11-24 12:00 UTC.
- **The PiPER arm's front camera has been live since 2026-11-20 15:28 UTC**
  ([watch](https://www.youtube.com/watch?v=h5TJ0nLUljU); stable link: the
  [playlist](https://www.youtube.com/playlist?list=PLEplFHLNPMWo)). The live edge was current at 06:19 UTC today,
  showing the arm and Thumbelina ([frame](#1-print-on-the-a1-mini-in-the-piper-cell-watched-on-the-arms-live-camera)).
  The back cam has been offline since 11-06 and the wrist cams since 11-11 *(from the thread)*.
- **The arm is driven from a different Pi.** The arm's Pi is now the one behind `CAM2_PI_*` (`tag:rpi-5-mpzy`). The
  `ARM_PI_*` Pi (`tag:rpi-5-eufi`) has been offline since 11-06 *(from the thread)*.
- **The CubXL is being rebuilt.** The stir module was added on 11-17, and its Hall sensor still reads 0 rpm
  ([PR #348](https://github.com/vertical-cloud-lab/byu-vcl/pull/348)). On 11-19 a prong broke on the electromagnet
  capper's mount to the gantry. A new gantry bar was printed on the H2D that day, and new deck keys and racks were
  printed on 11-20 and 11-23. Nobody has reported yet whether they fit
  ([#354](https://github.com/vertical-cloud-lab/byu-vcl/issues/354)): Sterling asked on 11-26, and there's no reply.
- **The H2D refuses the stored LAN access code.** It answers on the lab LAN (MQTT, FTPS and RTSP ports open), but
  logging in to its MQTT with `H2D_ACCESS_CODE` returns "Not authorized", so the code has probably changed. Printing
  through Studio, which is what `@claude-print` does, doesn't use it.

## 1. Print on the A1 mini in the PiPER cell, watched on the arm's live camera

- **What the audience sees:** the A1 mini printing, live on YouTube through the PiPER arm's front camera, with
  the thread beside it. The thread shows the plate photo Claude judged, the Send time and progress frames.
- **Devices, repos, workflows:** Thumbelina, the A1 mini beside the arm
  ([robot-arms #86](https://github.com/vertical-cloud-lab/robot-arms/issues/86)). The print workflow is
  `claude-print.yml` (environment `bambu-print`), which robot-arms has as well as byu-vcl. The rules are in
  [CLAUDE.md](../../CLAUDE.md#printing-on-the-labs-bambu-lab-printers-claude-print): read the nozzle off the printer,
  post a fresh plate frame, wait 90 s, take another frame right before Send.
- **Status today:**
  - The A1 mini behind `A1_MINI_*` read `IDLE` at 06:08 UTC: 0.4 mm stainless nozzle, nozzle and bed at 21.6 °C,
    no HMS alerts, SD card in, Wi-Fi −53 dBm. The LAN report doesn't say whether that printer is Thumbelina or
    Tinkerbell.
  - Thumbelina was stuck in PREPARE from 11-17 to 11-25 with the bed at 65 °C. A power cycle on 11-25 fixed its
    screen and camera. It runs firmware 01.08.01.00, and its SD card holds 20.7 GB of video
    ([robot-arms #86](https://github.com/vertical-cloud-lab/robot-arms/issues/86), *from the thread*).
  - The last `@claude-print` on an A1 mini: 4 deck keys on Tinkerbell, finished 2026-11-24 01:07 UTC with no faults
    ([#354](https://github.com/vertical-cloud-lab/byu-vcl/issues/354#issuecomment-7117502966)).
- **Approval gate:** a member of
  [`bambu-print-approvers`](https://github.com/orgs/vertical-cloud-lab/teams/bambu-print-approvers) clicks
  **Review deployments → Approve and deploy** on the run. The requester may approve their own request. Nothing
  happens until someone does, and the run's 6-hour clock starts at approval.
- **Time and staffing:**
  - In past runs, a request took 15–45 min to reach Send: 29 min on 11-20, about 43 min on 11-23 (which included
    measuring the parts).
  - The smallest ready-sliced A1 mini parts take 31–37 min. The worry stone is one
    ([PR #402](https://github.com/vertical-cloud-lab/byu-vcl/pull/402)).
  - Nobody has to be in the lab to start: the run judges the plate from its own frame. Someone takes the part off
    afterwards, once the bed has cooled.
- **Camera:** the PiPER front cam on YouTube, which is live now. Expect several seconds of YouTube delay. The
  printer's own camera is reachable only through Studio or the LAN, so Claude posts its frames in the thread.

  This is the stream's live edge at 06:19 UTC on 11-29, fetched from the CubXL Pi because YouTube blocks the
  runner. On the left is Thumbelina with its AMS lite, idle and with its plate looking clear. In the middle is the
  parked PiPER, with its gripper close to the AMS lite's spools:

  ![The PiPER front cam at 23:19 MST on 2026-11-28: Thumbelina on the left, the parked PiPER in the middle, a box on the right](images/piper-front-cam-2026-11-29T0619Z.jpg)
- **Risks:**
  - Approval is the bottleneck: start early and have an approver on hand.
  - Thumbelina stalled for 8 days the week before.
  - If anyone teleoperates the arm, it borrows the front camera and the stream shows a "camera in use" card.
  - A failed print is visible to everyone, which is the honest version of the demo.
- **Prompt:** open a new issue in [robot-arms](https://github.com/vertical-cloud-lab/robot-arms/issues/new), titled
  `MRS live demo: print on Thumbelina`, with this body, at about **11:15 MT**:

  ```
  @claude-print MRS live demo (Sterling's talk starts 12:00 MT). Print byu-vcl
  `docs/service/2026-christmas-toy-drive/toys/3mf/worry-stone_A1mini_PLA.gcode.3mf`
  (branch `claude/issue-399-20261126-1838`, byu-vcl PR #402) on Thumbelina, the A1 mini
  in the PiPER cell, which the arm's front camera streams live (playlist PLEplFHLNPMWo).
  Read the nozzle off the printer first: it must be 0.4 mm. Follow the plate-check rules:
  fresh frame at the top, the 90 s wait, a second frame right before Send. Don't re-slice
  or change the file. If the printer isn't idle, shows an HMS alert, or the plate isn't
  clear, stop and say so. After Send, post a frame about every 10 minutes until it
  finishes, then the finished frame, then sign out.
  ```
- **To make it more robust (optional, today):** someone near Thumbelina checks that the plate is clear and the
  printer is idle with no HMS alert.

## 2. PiPER arm lifts and lowers

- **What the audience sees:** the AgileX PiPER arm powers up through its relay, levels its wrist, lifts, lowers,
  lands and powers down. That is 32 s per cycle, live on the front camera.
- **Devices, repos, workflows:** [robot-arms](https://github.com/vertical-cloud-lab/robot-arms), plain `@claude`
  (`claude.yml`, which joins the tailnet with the arm Pis' tags). On the arm Pi (`CAM2_PI_*`, `tag:rpi-5-mpzy`), it
  runs `~/arm_power.py run -- ~/Up_and_Down.py`. The repo copies are in `PiPER Sandbox Scripts/Arm Control/`.
- **Status today *(from the thread)*:**
  - The last `@claude` motion was on 2026-11-03, 01:48:24–01:48:56 UTC: it parked and the relay went off
    ([PR #60](https://github.com/vertical-cloud-lab/robot-arms/pull/60#issuecomment-6592765858)).
  - Its last motion of any kind was SO-101 teleop on 11-14, which ended on a J4 over-current stop.
  - The relay has been off since 11-25 and the arm is unpowered.
  - The arm Pi and its stream were up on 11-28. I couldn't check it from byu-vcl's runner, which doesn't carry the
    arm Pis' tag.
- **Approval gate:** none beyond write access. Robot-arms' CLAUDE.md requires the comment to ask for motion
  explicitly and to say the workspace is clear. The draft SOP says no unattended runs
  ([PR #23](https://github.com/vertical-cloud-lab/robot-arms/pull/23), not merged).
- **Time and staffing:** 2–4 min from the comment to motion, then 32 s per cycle. `jss265` has to be at the E-stop
  the whole time, with the workspace (including Thumbelina's bed travel) clear.
- **Camera:** the front cam on YouTube, which is live, the same stream as #1.
- **Risks:**
  - `~/Up_and_Down.py` on the Pi is the 11-06 copy. Its `EnablePiper()` also closes the gripper onto the finger
    sleeves, so swap in main's copy at the prep run.
  - J6 read −22.8° on 11-25, outside `arm_home.json`'s −95° to −45°. A `--go` cycle parks it at −52°.
  - The J4 over-current on 11-14, and the relay's E-stop test was never recorded.
  - A printer is right next to the arm: don't run this while #1's print is hot, unless the arm's whole path stays
    clear of the printer.
  - `@claude` runs in robot-arms hit "Out of usage credits" on 11-25, 11-27 and 11-28. The seat pool retries, but
    that's not a guarantee.
- **Prompts** (in [robot-arms #62](https://github.com/vertical-cloud-lab/robot-arms/issues/62); `jss265` first posts
  "clear, at E-stop", without the trigger word):

  Prep run, Monday at about 10:30 MT, with `jss265` in the lab:
  ```
  @claude Prep for a live arm demo at 12:00 MT today. jss265 is at the E-stop and the
  workspace, including Thumbelina's bed travel, is clear. On the arm Pi (tag:rpi-5-mpzy,
  CAM2_PI_* vars):
  1. `arm_power.py status`.
  2. Compare ~/Up_and_Down.py, ~/arm_power.py and ~/arm_home.json with main's
     `PiPER Sandbox Scripts/Arm Control/`. If ~/Up_and_Down.py is the 2026-11-06 copy,
     back it up as ~/Up_and_Down.py.bak-20261130 and copy main's in.
  3. One rehearsal: `~/piper-venv/bin/python ~/arm_power.py run -- ~/piper-venv/bin/python ~/Up_and_Down.py --go --cycles 1`.
     Confirm it parked and the relay is off.
  4. Confirm the front-cam stream (playlist PLEplFHLNPMWo) is live and post before and
     after frames. Nothing else may move the arm.
  5. Ask jss265 to confirm that the up-and-down path stays clear of Thumbelina's moving
     bed, because Thumbelina will be printing during the live run.
  ```
  Live run, during the talk:
  ```
  @claude Live demo now. jss265 confirmed above: at the E-stop, and the workspace is
  clear. On the arm Pi (tag:rpi-5-mpzy) run exactly once:
  ~/piper-venv/bin/python ~/arm_power.py run -- ~/piper-venv/bin/python ~/Up_and_Down.py --go --cycles 2
  Do nothing else that moves the arm. Reply with the exit status, whether it parked and
  the relay went off, and a front-cam frame.
  ```
- **Fastest fallback:** Sterling has direct Tailscale SSH to the arm Pis *(robot-arms CLAUDE.md)*, so the same
  command can be run by hand in seconds if a run is slow to start.

## 3. CubXL pipette test

- **What the audience sees:** the CubXL gantry homes, the electromagnet capper uncaps a vial, the P20 picks up a
  tip, aspirates 20 µL, recaps, and dispenses into a second vial. Then a reply with deck photos before and after,
  and a table of every step and its time.
- **Devices, repos, workflows:** the CubXL Pi (des4, `CUBXL_PI_*`), plain `@claude` in byu-vcl.
  `cubos/tools/cubxl_run.py` runs a protocol with checks first: a mock run and a shadow run. If either gate
  fails, it exits with code 2 before anything moves. Checkouts on the Pi:
  - `~/CubOS` at `496819c`, plus patches.
  - `~/byu-vcl-pipette`, branch `claude/issue-169-20261009-2151`, at `ed84bba`, with the pipette-test configs.
  - `~/byu-vcl-stir5x`, branch `claude/issue-133-20261116-2143`, at `87e97d5`, with the stirrer configs.
- **Status today (checked on the Pi):**
  - Up 3 weeks 3 days, both CubXL serial devices present by id. `deckcam.service` has been running since 11-04.
    Apart from SSH and Tailscale, the only thing listening is the deck camera, on `127.0.0.1:8743`.
  - The last full protocol ran on 2026-11-18: `stir_transfer_5x_20261118`, 45/45 steps in 308 s, with five
    20 µL transfers ([PR #348](https://github.com/vertical-cloud-lab/byu-vcl/pull/348#issuecomment-6994614654)).
    The stirrer's Hall sensor counted no pulses, so the stirrer only pulsed. The protocol still completed.
  - The last pipette test, `pipette_test_20261020`, ran 12/12 in 135 s
    ([#312](https://github.com/vertical-cloud-lab/byu-vcl/issues/312)).
  - The Lab-o-ween capper loop on 10-30 stopped at its first pass: "sensor did not confirm cap release" on vial 2.
  - Since 11-19 the capper's gantry mount has been reprinted, and the deck keys and racks changed. **Nobody has said
    whether the deck still matches any config**
    ([#354](https://github.com/vertical-cloud-lab/byu-vcl/issues/354)). That is why a rehearsal is needed.
- **Approval gate:** none beyond write access to byu-vcl. Ben Whitney (`benwhitney5463`) runs the CubXL day to day.
- **Time and staffing:** the run starts a few minutes after the comment. The 11-18 protocol took 5 min and the
  pipette test 2¼ min. Before the run, Ben puts a tip in `tip_rack.A1` and two capped vials where the deck config
  expects them, and stays by the machine.
- **Camera:** `deckcam.service` serves MJPEG on the Pi's loopback only. Watch it with
  `ssh -N -L 8743:127.0.0.1:8743 <user>@<pi>`, then open <http://localhost:8743>. That needs the presenting laptop on
  the tailnet with SSH access to des4, which I haven't verified for Sterling's laptop. `rpi-connect` is also running
  on the Pi, and whoever's Raspberry Pi Connect account it is linked to could open it in a browser. **It doesn't
  stream to YouTube.** A run can post `/snapshot.jpg` frames, or a person in the lab can hold up a phone on a
  video call.
- **Risks:**
  - A deck that doesn't match the config. The checks catch geometry errors, not a rack in the wrong slot.
  - The capper's release sensor (10-30) and the new gantry mount (11-19).
  - The stirrer's Hall sensor, so leave the stir module out of a live demo.
  - des4 also carries the OT-2 link and the EZstat PC link, so don't run an OT-2 demo at the same time.
- **Prompts** (in [#133](https://github.com/vertical-cloud-lab/byu-vcl/issues/133), or a new issue for a clean
  thread):

  Rehearsal, Monday at about 10:30 MT, with Ben at the CubXL:
  ```
  @claude:medium CubXL rehearsal for a live demo at 12:00 MT today. benwhitney5463 is at the
  CubXL and has set up the deck for the pipette test (tip in tip_rack.A1, two capped vials).
  On the CubXL Pi: post a deck-camera frame (deckcam /snapshot.jpg), then run this with
  --checks-only added (it moves nothing):
  ~/CubOS/.venv/bin/python ~/byu-vcl-pipette/cubos/tools/cubxl_run.py --name rehearsal_20261130 \
    --gantry ~/byu-vcl-pipette/cubos/configs/gantry/cub_xl_ben_3_instrument.yaml \
    --deck ~/byu-vcl-pipette/cubos/configs/deck/ben_2vials_tiprack.yaml \
    --protocol ~/byu-vcl-pipette/cubos/configs/protocol/vcl/pipette_test.yaml
  If the checks pass and Ben's comment above confirms the deck matches that deck file, run it
  once for real. If the checks fail, or Ben says the deck changed since #354, stop and say
  what doesn't match; don't edit configs. Reply with the frames, the step table and the exact
  command that passed. Never print hostnames, IPs or credentials.
  ```
  Live run, during the talk:
  ```
  @claude:medium Live demo now. benwhitney5463 has reset the deck as for this morning's
  rehearsal and is at the CubXL. On the CubXL Pi, re-run the exact command that passed in
  the rehearsal, with --name mrs_20261130. Post a deck-camera frame before and after and the
  step table. If any check fails, stop and say so; don't edit configs. Never print hostnames,
  IPs or credentials.
  ```

## 4. Powder doser: dose 0.5 g of salt

- **What the audience sees:** the 3D-printed doser tilts and taps its auger tube over a cup on the balance, live
  on YouTube, with the balance reading climbing. Then a reply with a mass-vs-time plot and the final error.
- **Devices, repos, workflows:** [powder-doser](https://github.com/vertical-cloud-lab/powder-doser), plain
  `@claude` (`claude.yml` joins the tailnet as `tag:powder-doser-test`). The Pi Zero is `RPI_POWDER_DOSER_*`, with a
  Pico on USB that drives the balance, servo, Tic stepper and solenoid. The validated script is `scripts/dose.py`
  with profile `bo-005`, on the Zero's branch `claude/issue-164-20260922-1928` at `306bbee`. In validation it
  passed 8 of 8 doses, median 78 s, median error 1.8 mg
  ([PR #166](https://github.com/vertical-cloud-lab/powder-doser/pull/166#issuecomment-6008601186)).
- **Status today:**
  - Last verified run: 2026-11-24, 19:43–20:14 UTC. It dosed 3 g of carboxymethyl cellulose (CMC) and ended at
    2.9989 g ([PR #131](https://github.com/vertical-cloud-lab/powder-doser/pull/131#issuecomment-7142509242)).
  - **The beaker still holds that CMC, and CMC is still in the auger instead of salt** *(from the thread)*.
  - **Camera: down (checked).** The stream Pi `picam-d1pr` is up, and has been reaching the broadcast Lambda since its
    21:00 MST reboot. But it reports `No cameras available!`, so nothing reaches YouTube.
  - Where the doser is now isn't certain. It was last recorded in CB 154 on 10-05, and November frames show a steel
    wall behind it ([#434](https://github.com/vertical-cloud-lab/byu-vcl/issues/434)).
- **Approval gate:** none. Anyone with write access to powder-doser who posts `@claude` can move it.
- **Time and staffing:** 3–6 min before anything moves (an estimate), and 60–114 s per 0.5 g dose. Before the
  talk, someone in the lab:
  - restores the camera;
  - empties the beaker, fits and fills the salt auger (the one with green "Food-Safe" tape) and puts an empty short
    100 mL Griffin beaker under the draft cage;
  - turns the balance on at least 1 h ahead, since it needs to warm up.

  During the talk, someone stays on call for jams. People who have run it recently: `XZaitzeff` (11-24),
  `williamulbz`, `swcharles`, `ethanw-24`.
- **Camera:** the [powder doser playlist](https://www.youtube.com/playlist?list=PLSfMud2F3OaQ), which is live once
  the camera is fixed. A new broadcast starts every 8 h. Check that the clock overlay is moving: YouTube can keep a
  frozen stream marked live.
- **Risks:**
  - Salt bridges at steep angles, and tubes run dry.
  - The balance drifts (0.23 g in 7 min on 11-18).
  - Powder keeps falling after the auger stops, which causes overshoot.
  - The balance goes over range if the beaker isn't emptied.
  - Wi-Fi drops at the bench take out both the Zero and the camera.
  - Use salt only for a demo.
- **To make it ready (who):**
  1. **Someone at the bench:** power the camera Pi down, reseat the camera ribbon at both ends and power it back up.
     `rpicam-hello --list-cameras` should then list the camera. The stream starts on its own when the Pi boots.
     Otherwise it waits for the next scheduled restart: broadcasts begin at 04:00, 12:00 and 20:00 UTC.
  2. **Someone at the bench:** reset the doser to the demo state described above.
  3. **Sterling:** post the preflight below at about 10:30 MT.
- **Prompts** (in [powder-doser #194](https://github.com/vertical-cloud-lab/powder-doser/issues/194)):

  Preflight, read-only:
  ```
  @claude:medium MRS demo preflight (demo 12:00 MT today). Read-only: don't move hardware or run any dose.
  1. tailscale status; SSH to the doser Zero (RPI_POWDER_DOSER_*): uptime, Pico on /dev/ttyACM0 with the
     port free, any RIG-NOTICE not marked done, and the ~/powder-doser commit (expect 306bbee with scripts/dose.py).
  2. Read the balance 10 times over about 60 s without taring; report the reading and drift in mg/min.
     Soft-reboot the Pico back to its power-on main.py afterwards.
  3. From the Zero, check that the picam-d1pr powder doser stream is live and its clock overlay is current.
     Post one frame: is the salt auger (green Food-Safe tape) fitted, is the beaker empty, is the display legible?
  Reply in one short comment with GO / NO-GO per item. Never print hostnames, IPs, usernames or credentials.
  ```
  Live dose:
  ```
  @claude:medium Live MRS demo; the audience is watching the picam-d1pr stream. Dose 0.5 g of salt now:
  - Preflight in under 3 min: tailnet, SSH to the Zero, Pico port free, no open RIG-NOTICE, balance stable.
    Post a RIG-NOTICE.
  - Run exactly the validated bo-005 profile (PR #166) from ~/powder-doser on the Zero:
    ~/powder-doser-venv/bin/python scripts/dose.py --powder-id salt --target-g 0.5 --profile salt-20260929T014732Z-bo-005-20261006T034908Z --takeover
    Don't write or edit scripts or firmware. At most one top-up.
  - Stop and report if the balance is unstable, the port is busy, the dose stalls, or it overshoots by more than 100 mg.
  - Afterwards: plate at 0°, Pico back in main.py, RIG-NOTICE marked done, dose logged to MongoDB
    (note "demo: MRS 2026-11-30"). Put a mass-vs-time plot, the final mass, error and time at the top of your reply.
  Never print hostnames, IPs, usernames or credentials.
  ```

## 5. EZstat potentiostat over Remote Desktop

- **What the audience sees:** Claude drives NuVant's EZware on a Windows 7 PC over Remote Desktop, runs an
  open-circuit or resistor check, and posts the screenshots and a plot.
- **Devices, repos, workflows:** the PC is cabled point-to-point to the CubXL Pi, which runs the RDP client on a
  virtual display. The scripts are [`scripts/ezstat-pc-rdp/`](../../scripts/ezstat-pc-rdp/), and the runbook is
  [`potentiostat/ezstat-pro/README.md`](../../potentiostat/ezstat-pro/README.md). Plain `@claude` in byu-vcl.
- **Status today:** the PC's Remote Desktop port answers from the Pi (it doesn't answer ping), and the
  `ezstat-pc-link` profile is up. The last runs were 2026-10-27: resistor loads from 100 kΩ to 10 MΩ, with Ben
  wiring at the bench ([run log](../../potentiostat/ezstat-pro/run-log.csv)).
- **Approval gate:** none beyond write access.
- **Time and staffing:** 5–10 min. Someone has to wire a resistor or a cell.
- **Camera:** screenshots only.
- **Risks:** a full Remote Desktop session takes over the PC's only desktop and locks out whoever is at the
  console. The PC runs Windows 7 and stays off the network for that reason.
- **Verdict:** real, but slow and not very visual. Better as a recorded clip than a live slot.

## 6. OT-2: lights, home and one photo

- **What the audience sees:** the OT-2's rail lights come on, the gantry homes, and a photo from the robot's
  built-in camera appears in the thread. A 1920×1080 frame was grabbed this way on 11-17 *(from the thread)*.
- **Devices, repos, workflows:** the OT-2 (`OT2_SERIAL`), reached over USB from the CubXL Pi (see
  [What moved recently](#what-moved-recently)). Plain `@claude` in byu-vcl, in
  [#349](https://github.com/vertical-cloud-lab/byu-vcl/issues/349). Send `Opentrons-Version: 3` on every request.
- **Status today (checked from the CubXL Pi, GET requests only):**
  - The link is up.
  - `/health` returns HTTP 500.
  - A pipette-offset calibration session from 11-17 is still open.
  - The lights are on.
  - No maintenance run is open.
  - Last verified motion: 2026-11-17 01:56 UTC, lights flash and home
    ([#349](https://github.com/vertical-cloud-lab/byu-vcl/issues/349#issuecomment-6935312729)).
  - The last colour-sensor scans were 2026-09-09/10, and nobody knows where the Pico W sensor is now *(from the
    thread)*.
- **Approval gate:** none beyond write access, but a person has to be at the robot.
- **Time and staffing:** 2–4 min once it works. **Before then, someone in the lab must:**
  - power-cycle the OT-2, which clears the session and the server error;
  - take the colour sensor and its base off slot 10;
  - confirm the USB cable is still in the CubXL Pi.

  Timothy Commins was the last person at the robot.
- **Camera:** no live view. The overhead camera left with the Pi on 11-10, and the replacement isn't built. The
  [OT2 overhead playlist](https://www.youtube.com/playlist?list=PLM4VC4X_7XKQ) is an archive. Don't use its 11-10
  videos, which were recorded in Utah.
- **Risks:**
  - Liquid handling is unsafe: the P300 has no saved tip length or offset.
  - Two runs at once can crash the robot.
  - It shares des4 with the CubXL.
- **Prompts** (in [#349](https://github.com/vertical-cloud-lab/byu-vcl/issues/349), after the power cycle):

  Read-only check:
  ```
  @claude:medium Read-only OT-2 check for a demo at 12:00 MT today. From the CubXL Pi: confirm the ot2-usb
  link is up, then GET /health and GET /sessions on the OT-2 (header Opentrons-Version: 3). Report robot name,
  API version and any open session. No POST or DELETE. Never print hostnames, IPs or credentials.
  ```
  Live:
  ```
  @claude:medium Live demo: a person is at the OT-2 and the deck is clear. From the CubXL Pi: rail lights on,
  home, take one picture with the robot's built-in camera and post it here, then lights off. No tips, liquid,
  calibration or protocol. If /health doesn't answer within 60 s, stop and say so.
  ```

## 7. Print, then the arm takes it off the plate

- **Status:** it has never run on the real arm. In the MuJoCo twin
  ([robot-arms PR #77](https://github.com/vertical-cloud-lab/robot-arms/pull/77)) and with Apple's AMP1 policy
  ([PR #87](https://github.com/vertical-cloud-lab/robot-arms/pull/87), 11-28), the gripper couldn't hold a 14 mm part
  and pushed it off instead. The back of the plate is out of reach, and the wrist can't point straight down.
  End to end it would take 60–80 min (print, cool-down, removal), so it can't fit in a 30-minute slot.
- **Smallest steps to ready (days, not Monday):**
  1. `jss265` measures the plate height and the arm's position relative to Thumbelina, measures how hard prints
     stick, and brings the wrist cameras back.
  2. An `@claude` run on PR #77 designs a part the gripper can hold and writes a slow, current-limited
     `remove_print.py` that is validated in the twin.
  3. `jss265` rehearses on a cold printer with the E-stop in hand.
  4. Someone updates Thumbelina's firmware and clears its SD card.
  5. Sterling settles the SOP's remote-run item.
- **For the talk:** show the simulation ([AMP1 A1 mini print removal](https://www.youtube.com/watch?v=sYAtdW0rxBI),
  14:40, needs trimming) or the teleoperated removal ([QHEysggd8S4](https://youtu.be/QHEysggd8S4)), and say what it
  is.

## Cloud only (nothing moves, always ready)

These need nobody in the lab. Nothing moves, so present them as cloud work rather than experiments.

- **Air in the atomizer enclosure, right now.** The AirGradient ONE ("CB 154") has been inside the atomizer
  enclosure since 09-29 and was reporting at 06:13 UTC today (PM2.5 0, CO₂ 406 ppm, 24.9 °C). The MRS figures are in
  [`docs/airgradient/`](../airgradient/README.md). Prompt (byu-vcl, [#305](https://github.com/vertical-cloud-lab/byu-vcl/issues/305)):
  ```
  @claude:medium Live: fetch the last 24 h of the lab's AirGradient readings (read-only GETs, as in
  docs/airgradient/fetch_airgradient.py), commit one plot of PM2.5 and CO2 with the current values marked,
  and put it at the top of your reply. Never print the API token.
  ```
- **Digital-twin campaign video:** [a simulated year of alloy discovery](https://www.youtube.com/watch?v=Pz7hxqfODmE)
  (11:41), from [PR #393](https://github.com/vertical-cloud-lab/byu-vcl/pull/393). Don't quote the headline speed-up:
  the audit found it is mostly feedstock already on the shelf
  ([digital-alloy-lab PR #293](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/293)).
- **Tensegrity Bayesian optimisation page:** <https://vertical-cloud-lab.github.io/tensegrity-optimization/>.
- **Livestream archive:** `uptime/fetch_broadcasts.py` in
  [streamingLambda](https://github.com/vertical-cloud-lab/streamingLambda) counted 826 broadcasts on 10-29. A run
  can chart broadcast-hours per camera. Don't redeploy the Lambda before the talk: its deploy workflow has been
  failing since July.

## Monday run of show (MT)

| When | What | Who |
|---|---|---|
| Now | Reject [run 46229971966](https://github.com/vertical-cloud-lab/byu-vcl/actions/runs/46229971966) | Any `bambu-print-approvers` member |
| By 09:30 | In the lab: Ben sets up the CubXL deck. `jss265` clears the arm cell. If the doser is in, someone reseats its camera and loads salt | Ben, `jss265`, a doser person |
| 10:30 | Rehearsal and preflight prompts: arm prep (#2), CubXL rehearsal (#3), doser preflight (#4) | Sterling posts them; people stay at the devices |
| 11:15 | Open the print issue (#1) and approve the run | Sterling (an approver may approve their own request) |
| 11:50 | Check that the front-cam stream shows the print under way. Open the fallback videos in tabs | Sterling |
| 12:00 | Talk. In the demo slot: show the stream (#1) and post the arm's live prompt (#2), which moves in 2–4 min on the same stream. Optionally post the CubXL live prompt (#3) | Sterling, with `jss265` and Ben on a call |
| +5 min | If nothing has moved, switch to the two-minute fallback | Sterling |
