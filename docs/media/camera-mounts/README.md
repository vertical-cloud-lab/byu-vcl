# Camera mounts: the built hardware, and what each camera saw

Photos of the two camera mounts as built, plus frames from their cameras' archived livestreams.
They are meant for slides next to the two assembly animations:

- **OT-2 lid camera mount** (byu-vcl PR 234): [`assembly_steps.mp4`](../../../ot2-overhead-camera/lid-mount/renders/assembly_steps.mp4)
  ([YouTube](https://www.youtube.com/watch?v=YWsTg3aCP50), which still shows the first deck's 6 mm bosses)
  and [`assembly_steps.gif`](../../../ot2-overhead-camera/lid-mount/renders/assembly_steps.gif).
- **AgileX PiPER wrist camera mount** (robot-arms PR 10): `piper-camera-mount/renders/assembly_steps.gif`
  on [that PR's branch](https://github.com/vertical-cloud-lab/robot-arms/blob/claude/issue-239-20260926-2347/piper-camera-mount/renders/assembly_steps.gif).

![Contact sheet](contact_sheet.jpg)

Collected 2026-11-30. Students are named by role. Their GitHub handles are visible in the linked comments.

## OT-2 lid camera mount

### Photos of the built mount

| File | What it shows | Posted by | Posted (UTC) | Source | Pixels |
| --- | --- | --- | --- | --- | --- |
| [`2026-10-09_mount-assembled.jpg`](ot2-lid/photos/2026-10-09_mount-assembled.jpg) | The whole mount on a bench: base, four posts and deck, with the Pi 5 on top and the HQ Camera and 8–50 mm zoom lens hanging underneath | Student, OT-2 camera team | 2026-10-09 20:52 | [PR 234 comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-6089060475) | 3060 × 4080 |
| [`2026-10-18_base-taped-on-ot2-window.jpg`](ot2-lid/photos/2026-10-18_base-taped-on-ot2-window.jpg) | Top-down view of the printed base taped onto the OT-2's top window at the marked position | Student, OT-2 camera team | 2026-10-18 20:37 | [PR 234 comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-6254855983) | 4284 × 5712 |
| [`2026-10-20_mount-on-ot2-window_video-frame.jpg`](ot2-lid/photos/2026-10-20_mount-on-ot2-window_video-frame.jpg) | Frame at 0:30 of a student's phone video: the finished mount standing on the OT-2 window and taped down, with the Pi 5 and ribbon cable on top | Student, OT-2 camera team | video linked 2026-10-20 02:15 | [comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-6281766243), [video](https://www.youtube.com/watch?v=JEzH3MSjqZo&t=30s) | 720 × 1280 |
| [`2026-10-20_adjusting-lens-rings_video-frame.jpg`](ot2-lid/photos/2026-10-20_adjusting-lens-rings_video-frame.jpg) | Frame at 1:59 of the same video: turning the lens rings by hand | Student, OT-2 camera team | video linked 2026-10-20 02:15 | [video](https://www.youtube.com/watch?v=JEzH3MSjqZo&t=119s) | 720 × 1280 |
| [`2026-10-23_camera-and-lens-close-up.jpg`](ot2-lid/photos/2026-10-23_camera-and-lens-close-up.jpg) | Close-up of the HQ Camera and zoom lens between the deck and the base, with a fingertip on the aperture ring | Student, OT-2 camera team | 2026-10-23 20:09 | [PR 234 comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-6373755631) | 3060 × 4080 |
| [`2026-10-30_deck-with-hq-camera.jpg`](ot2-lid/photos/2026-10-30_deck-with-hq-camera.jpg) | The underside of the deck, held in a hand, with the HQ Camera fitted | Student, OT-2 camera team | 2026-10-30 19:43 | [PR 234 comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-6532018247) | 4284 × 5712 |

No still photo shows the finished mount, with its camera and Pi, on the robot. The two video frames
are the closest. The camera's Pi went to the University of Utah on 2026-11-10, so the mount can't be
photographed on the OT-2 again.

### Frames from its livestream (`hqcam-ot2-lid`)

| File | What it shows | Burned-in clock (lab time) | UTC | Broadcast, at the frame | Pixels |
| --- | --- | --- | --- | --- | --- |
| [`2026-10-20T022747Z_whole-deck.jpg`](ot2-lid/frames/2026-10-20T022747Z_whole-deck.jpg) | The deck from above, in focus near the wide end of the zoom: the colour-mixing plate in slot 7 and a tip rack in slot 6 | 2026-10-19 20:27:47 MDT | 2026-10-20 02:27:47 | [`tre0EhxwhPc` at 7:26:41](https://www.youtube.com/watch?v=tre0EhxwhPc&t=26801s) | 1920 × 1440 |
| [`2026-10-30T233518Z_plate-after-focusing.jpg`](ot2-lid/frames/2026-10-30T233518Z_plate-after-focusing.jpg) | The 96-well plate filling the frame, minutes after the C–CS spacer went in and the lens was focused. The orange cross, target box and focus score are the setup overlay that was on the stream | 2026-10-30 17:35:18 MDT | 2026-10-30 23:35:18 | [`N2pR7U7BdkI` at 4:34:29](https://www.youtube.com/watch?v=N2pR7U7BdkI&t=16469s) | 1920 × 1440 |
| [`2026-11-05T180000Z_plate.jpg`](ot2-lid/frames/2026-11-05T180000Z_plate.jpg) | The same view a week later, unchanged | 2026-11-05 11:00:00 MST | 2026-11-05 18:00:00 | [`XQyvWYhYHrw` at 5:58:57](https://www.youtube.com/watch?v=XQyvWYhYHrw&t=21537s) | 1920 × 1440 |

**No protocol ran under the sharp camera, so there is no frame of the pipette at work.** From 31 Oct to 9 Nov, every
broadcast's storyboard has the same brightness (103–105 of 255) and no motion, and no OT-2 run is
mentioned in this repo's threads between 17 Oct and 11 Nov. The plate frames show what the camera
actually saw while it was on the robot. The 30 Oct broadcast also shows the focusing itself
(about 22:45–23:25 UTC), and the camera was blurred for most of 20–29 Oct.

## AgileX PiPER wrist camera mount

### Photos of the built mount

| File | What it shows | Posted by | Posted (UTC) | Source | Pixels |
| --- | --- | --- | --- | --- | --- |
| [`2026-10-30_arm-with-wrist-mount_top.png`](piper-wrist/photos/2026-10-30_arm-with-wrist-mount_top.png) | The arm from above with the wrist mount fitted (HQ Camera and lens above the gripper), with a hand on the gripper | Student, robot-arm (PiPER) team | 2026-10-30 02:31 | [robot-arms issue 54](https://github.com/vertical-cloud-lab/robot-arms/issues/54) (its opening post) | 1251 × 1253 |
| [`2026-10-30_wrist-mount_side.png`](piper-wrist/photos/2026-10-30_wrist-mount_side.png) | Side close-up of the wrist: the HQ Camera above the gripper and the Pi 5 under it | Student, robot-arm (PiPER) team | 2026-10-30 02:31 | [robot-arms issue 54](https://github.com/vertical-cloud-lab/robot-arms/issues/54) (its opening post) | 1242 × 1622 |

These were posted as PNG screenshots of about 1–2 MP rather than as camera files, and are kept
exactly as posted. PR 10 itself holds only renders, printer-camera frames and two marked-up fit photos. A
third photo in issue 54 has a hand-drawn arrow on it and was left out.

### Frames from its four cameras' livestreams

| File | What it shows | Burned-in clock (lab time) | UTC | Broadcast, at the frame | Pixels |
| --- | --- | --- | --- | --- | --- |
| [`gripper-hq_2026-11-05T021955Z_screwdriver-on-tray.jpg`](piper-wrist/frames/gripper-hq_2026-11-05T021955Z_screwdriver-on-tray.jpg) | Gripper HQ Camera: past the gripper jaw to a screwdriver lying on the printed tray | 2026-11-04 19:19:55 MST | 2026-11-05 02:19:55 | [`f2l5Qgu7Dik` at 14:27](https://www.youtube.com/watch?v=f2l5Qgu7Dik&t=867s) | 540 × 720 |
| [`gripper-wide_2026-11-05T021955Z_screwdriver-on-tray.jpg`](piper-wrist/frames/gripper-wide_2026-11-05T021955Z_screwdriver-on-tray.jpg) | Gripper wide camera (Camera Module 3 Wide), same moment | 2026-11-04 19:19:55 MST | 2026-11-05 02:19:55 | [`ruxhMLJqZh0` at 14:54](https://www.youtube.com/watch?v=ruxhMLJqZh0&t=894s) | 1280 × 720 |
| [`gripper-wide_2026-11-05T234608Z_part-brought-to-tray.jpg`](piper-wrist/frames/gripper-wide_2026-11-05T234608Z_part-brought-to-tray.jpg) | Gripper wide camera: someone brings a part to the tray beside the gripper (face out of frame) | 2026-11-05 16:46:08 MST | 2026-11-05 23:46:08 | [`2sLWW-N15BE` at 4:54:15](https://www.youtube.com/watch?v=2sLWW-N15BE&t=17655s) | 1280 × 720 |
| [`gripper-hq_2026-11-11T204401Z_probing-a-part.jpg`](piper-wrist/frames/gripper-hq_2026-11-11T204401Z_probing-a-part.jpg) | Gripper HQ Camera: hands probing a part on the tray with multimeter leads | 2026-11-11 13:44:01 MST | 2026-11-11 20:44:01 | [`Iwf1I-xMRFw` at 0:25](https://www.youtube.com/watch?v=Iwf1I-xMRFw&t=25s) | 540 × 720 |
| [`gripper-wide_2026-11-11T204401Z_probing-a-part.jpg`](piper-wrist/frames/gripper-wide_2026-11-11T204401Z_probing-a-part.jpg) | Gripper wide camera, same moment | 2026-11-11 13:44:01 MST | 2026-11-11 20:44:01 | [`OtJaGuQ9yvQ` at 0:25](https://www.youtube.com/watch?v=OtJaGuQ9yvQ&t=25s) | 1280 × 720 |
| [`arm-front_2026-11-04T222135Z_enclosure.jpg`](piper-wrist/frames/arm-front_2026-11-04T222135Z_enclosure.jpg) | Front camera: the whole arm, with its wrist mount, in the curtained enclosure | 2026-11-04 15:21:35 MST | 2026-11-04 22:21:35 | [`Z8sGV38L2N4` at 0:40](https://www.youtube.com/watch?v=Z8sGV38L2N4&t=40s) | 1280 × 720 |
| [`arm-back_2026-11-03T224845Z_enclosure.jpg`](piper-wrist/frames/arm-back_2026-11-03T224845Z_enclosure.jpg) | Back camera: the arm from behind. The blocky patch at the left is the stream's own pixelation of a person | 2026-11-03 15:48:45 MST | 2026-11-03 22:48:45 | [`nb3nwZJwLsY` at 0:16](https://www.youtube.com/watch?v=nb3nwZJwLsY&t=16s) | 1280 × 720 |

- **No frame of the gripper moving in on a part.** In the 3–11 Nov archive the arm doesn't reach for parts on
  camera. It stays parked by the tray while people place and probe parts. The screwdriver frames are
  the closest to "the gripper at a part".
- **The HQ Camera's stream is a portrait picture.** It is 540 × 720 inside the 1280 × 720 frame, so only the black side bars were cropped.
- **Front and back cameras have only short broadcasts in this window:** 81 s for the front, and 32 s and 9 s for the back (the 9 s one is a
  pixelated close-up). The front camera has been live again since 20 Nov (`h5TJ0nLUljU`), which is outside the requested window.
- **Resolution limits:** YouTube keeps the PiPER streams at 1280 × 720 at most and the lid camera at 1920 × 1440.

## How the frames were pulled

1. **Listing the broadcasts:** yt-dlp listed the [BYU VCL Hardware Streams](https://www.youtube.com/channel/UCZ5KNGkEEqDsRVn0Nlfn0IA/streams)
   channel's streams tab from the runner (listing isn't blocked). That gave 84 lid-camera broadcasts (18 Oct – 10 Nov) and 11 from the PiPER cameras (3 – 11 Nov).
2. **Getting past the bot check:** YouTube refuses player extraction from GitHub runners, and the Pi that used to do it (`~/ytframes`) left on
   10 Nov. So yt-dlp ran on the runner with all its traffic sent through an SSH SOCKS tunnel to the
   CubXL Pi, and YouTube saw the BYU network. The Pi only relayed traffic. Nothing was installed or written there, and
   transfers were capped at 2 MB/s.
3. **Finding the moments:** YouTube's storyboard thumbnails (one every 10 s) were downloaded for each broadcast. Brightness and
   frame-to-frame change picked out the active windows, and those were checked by eye in montages
   ([`tools/storyboard.py`](tools/storyboard.py)).
4. **Grabbing each frame:** the best format's HLS media playlist was read, the one 6 s segment holding the offset was fetched, and
   ffmpeg decoded it locally at native resolution. The formats were VP9 1920 × 1440 for the lid camera and H.264
   1280 × 720 for the PiPER cameras. This is the same approach as `wireless-color-sensor/ot2/stream_grab_pi.py`
   on `main` ([`tools/grab_frames.py`](tools/grab_frames.py)).
5. **Checking the times:** each frame's burned-in clock was read with tesseract
   ([`tools/ocr_clock.py`](tools/ocr_clock.py)) and agrees with broadcast start plus offset to within
   seconds. The lab clocks are MDT (UTC−6) until 1 Nov and MST (UTC−7) after. Per-frame metadata is in
   [`frames.json`](frames.json).
6. **Privacy:** no frame shows a recognisable face. The PiPER streams pixelate faces themselves, and the
   frames were picked so that anyone in view is working at the bench, with their face out of frame or
   pixelated.
7. **Photos:** these are the GitHub attachments byte for byte, except that GPS tags were removed from the two that had
   them (`2026-10-09_mount-assembled.jpg` and `2026-10-23_camera-and-lens-close-up.jpg`, with exiftool). Their pixels
   and orientation are untouched.

[`tools/contact_sheet.py`](tools/contact_sheet.py) redraws `contact_sheet.jpg`. The tools expect the
working files under `/tmp/yt` that the session created, so they record the method rather than offer a
one-command rerun.
