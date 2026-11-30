"""Contact sheet for docs/media/camera-mounts: one section per mount, rows scaled to fill the width."""
from PIL import Image, ImageOps, ImageDraw, ImageFont
import os, sys
def font(sz, bold=False):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""), sz)
F, FB, FT = font(18), font(18, True), font(28, True)
W, MAXH, PAD, CAP = 2400, 430, 12, 50
S = [
 ("OT-2 lid camera mount (byu-vcl PR 234): the built mount, then frames from its livestream (hqcam-ot2-lid)", [
   [("ot2-lid/photos/2026-10-09_mount-assembled.jpg", "Assembled mount", "photo, student, 9 Oct"),
    ("ot2-lid/photos/2026-10-18_base-taped-on-ot2-window.jpg", "Base taped on OT-2 window", "photo, student, 18 Oct"),
    ("ot2-lid/photos/2026-10-20_mount-on-ot2-window_video-frame.jpg", "Mount on the OT-2", "video frame, student, 20 Oct"),
    ("ot2-lid/photos/2026-10-20_adjusting-lens-rings_video-frame.jpg", "Turning the lens rings", "video frame, student, 20 Oct"),
    ("ot2-lid/photos/2026-10-23_camera-and-lens-close-up.jpg", "HQ Camera + zoom lens", "photo, student, 23 Oct"),
    ("ot2-lid/photos/2026-10-30_deck-with-hq-camera.jpg", "Deck with HQ Camera", "photo, student, 30 Oct")],
   [("ot2-lid/frames/2026-10-20T022747Z_whole-deck.jpg", "Whole deck, wide zoom (in focus)", "livestream, 20 Oct 02:27 UTC, 1920 x 1440"),
    ("ot2-lid/frames/2026-10-30T233518Z_plate-after-focusing.jpg", "96-well plate, just focused", "livestream, 30 Oct 23:35 UTC, 1920 x 1440"),
    ("ot2-lid/frames/2026-11-05T180000Z_plate.jpg", "Same plate, a week later", "livestream, 5 Nov 18:00 UTC, 1920 x 1440")]]),
 ("AgileX PiPER wrist camera mount (robot-arms PR 10): the built mount, then frames from its four cameras", [
   [("piper-wrist/photos/2026-10-30_arm-with-wrist-mount_top.png", "Arm with wrist mount", "photo, student, 30 Oct"),
    ("piper-wrist/photos/2026-10-30_wrist-mount_side.png", "HQ Camera + Pi 5 on the wrist", "photo, student, 30 Oct"),
    ("piper-wrist/frames/arm-front_2026-11-04T222135Z_enclosure.jpg", "Arm front camera", "livestream, 4 Nov 22:21 UTC, 1280 x 720"),
    ("piper-wrist/frames/arm-back_2026-11-03T224845Z_enclosure.jpg", "Arm back camera", "livestream, 3 Nov 22:48 UTC, 1280 x 720")],
   [("piper-wrist/frames/gripper-hq_2026-11-05T021955Z_screwdriver-on-tray.jpg", "Gripper HQ", "5 Nov 02:19 UTC, 540 x 720"),
    ("piper-wrist/frames/gripper-wide_2026-11-05T021955Z_screwdriver-on-tray.jpg", "Gripper wide, same moment", "livestream, 5 Nov 02:19 UTC, 1280 x 720"),
    ("piper-wrist/frames/gripper-wide_2026-11-05T234608Z_part-brought-to-tray.jpg", "Gripper wide: a part brought in", "livestream, 5 Nov 23:46 UTC, 1280 x 720")],
   [("piper-wrist/frames/gripper-hq_2026-11-11T204401Z_probing-a-part.jpg", "Gripper HQ", "11 Nov 20:44 UTC, 540 x 720"),
    ("piper-wrist/frames/gripper-wide_2026-11-11T204401Z_probing-a-part.jpg", "Gripper wide: probing a part", "livestream, 11 Nov 20:44 UTC, 1280 x 720")]]),
]
D0 = ImageDraw.Draw(Image.new("RGB", (1, 1)))
def tw(t, f): return D0.textlength(t, font=f)
out = []
for title, rows in S:
    t = Image.new("RGB", (W, 46), (30, 30, 30)); ImageDraw.Draw(t).text((PAD, 7), title, font=FT, fill="white"); out.append(t)
    for row in rows:
        ims = [(ImageOps.exif_transpose(Image.open(p)).convert("RGB"), c, s) for p, c, s in row]
        capw = [max(tw(c, FB), tw(s, F)) + 6 for _, c, s in ims]
        h = MAXH
        for _ in range(30):  # shrink until slots (max of image width, caption width) fit
            slots = [max(i.width * h / i.height, cw) for (i, _, _), cw in zip(ims, capw)]
            if sum(slots) + PAD * (len(ims) + 1) <= W: break
            h -= 10
        R = Image.new("RGB", (W, int(h) + CAP + PAD), "white"); D = ImageDraw.Draw(R); x = PAD
        for (im, c, s), sw in zip(ims, slots):
            w = round(im.width * h / im.height); R.paste(im.resize((w, int(h)), Image.LANCZOS), (int(x), PAD))
            D.text((x, h + PAD + 3), c, font=FB, fill="black"); D.text((x, h + PAD + 25), s, font=F, fill=(85, 85, 85)); x += sw + PAD
        out.append(R)
M = Image.new("RGB", (W, sum(r.height for r in out)), "white"); y = 0
for r in out: M.paste(r, (0, y)); y += r.height
M.save("contact_sheet.jpg", quality=88); print(M.size, os.path.getsize("contact_sheet.jpg"))
