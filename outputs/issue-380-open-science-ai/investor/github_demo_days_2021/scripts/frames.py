"""Frame work for 3WKcYYatWO4: 1 fps stills, layout changes, audience banners (OCR), contact sheet.

  python frames.py extract VIDEO.webm FRAMES_DIR       # every 30th frame of 29.97 fps -> f_K.jpg, t = 1.001*K s
  python frames.py layout FRAMES_DIR OUT.json          # mean change between consecutive stills (64x36 gray)
  python frames.py banners FRAMES_DIR OUT.json         # find the viewer-comment box, OCR one still per showing
  python frames.py sheet FRAMES_DIR OUT.jpg K1,K2,...  # contact sheet of chosen stills with their times

Notes from the run on 2026-12-23:
- ffmpeg's -skip_frame nokey was ignored for this VP9 stream and wrote all 133,039 frames, hence the
  explicit select filter here. Name stills by K (one per 1.001 s), not by ffmpeg's frame number: past
  frame 99,999 the number grows a digit, which broke a parser that read five.
- The talk is one two-camera layout from 03:40 to 73:31. The only large layout changes are the countdown
  -> host (02:04), host -> guests (03:17-03:40) and the end card (73:31). Viewer comments come up as a
  gray box across the lower band (y 580-706 of 720), always starting at the left edge; 14 showings,
  2 s or longer. A first pass that tested the whole band missed the one short box (59:22).
"""
import json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def stills(d):
    return sorted(n for n in os.listdir(d) if n.startswith("f_") and n.endswith(".jpg"))

def extract(video, d):
    os.makedirs(d, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-an", "-vf", r"select=not(mod(n\,30))",
                    "-fps_mode", "vfr", "-q:v", "3", "-start_number", "0", os.path.join(d, "f_%05d.jpg")], check=True)

def layout(d, out):
    names = stills(d)
    th = np.stack([np.asarray(Image.open(os.path.join(d, n)).convert("L").resize((64, 36)), dtype=np.float32) for n in names])
    diff = np.r_[0, np.abs(np.diff(th, axis=0)).mean(axis=(1, 2))]
    rows = [{"k": int(n[2:7]), "t": round(int(n[2:7]) * 1.001, 1), "diff": round(float(x), 2)} for n, x in zip(names, diff)]
    json.dump(rows, open(out, "w"))
    print("stills", len(rows), "| changes > 20:", [(r["t"], r["diff"]) for r in rows if r["diff"] > 20])

def banners(d, out):
    names = stills(d)
    Y0, Y1, X0, X1 = 580, 706, 16, 1264
    share = []
    for n in names:
        # Every box starts at the left edge, but a short comment's box ends early, so test the left third only.
        a = np.asarray(Image.open(os.path.join(d, n)).convert("RGB").crop((X0, Y0, 480, Y1)).resize((58, 16)), dtype=np.int16)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        share.append(float(((abs(r - g) < 10) & (abs(g - b) < 12) & (r > 22) & (r < 70)).mean()))
    on = np.array(share) > 0.35
    eps, start = [], None
    for i, v in enumerate(on):
        if v and start is None: start = i
        if (not v or i == len(on) - 1) and start is not None:
            end = i if v else i - 1
            if end - start >= 1: eps.append((start, end))
            start = None
    res = []
    for s, e in eps:
        mid = names[(s + e) // 2]
        im = Image.open(os.path.join(d, mid)).convert("L").crop((X0 + 130, Y0, X1, Y1))
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        with tempfile.NamedTemporaryFile(suffix=".png") as tf:
            im.save(tf.name)
            txt = subprocess.run(["tesseract", tf.name, "-", "--psm", "6"], capture_output=True, text=True).stdout
        res.append({"t_start": round(int(names[s][2:7]) * 1.001, 1), "t_end": round(int(names[e][2:7]) * 1.001, 1),
                    "still": mid, "ocr": " ".join(txt.split())})
    json.dump(res, open(out, "w"), indent=1)
    print(len(res), "showings (any before 03:17 are the host's gray webcam, not banners)")

def sheet(d, out, ks, cols=3, width=426):
    tiles = []
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for k in ks:
        im = Image.open(os.path.join(d, "f_%05d.jpg" % k)).convert("RGB")
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        t = int(k * 1.001); label = "%d:%02d:%02d" % (t // 3600, t % 3600 // 60, t % 60)
        dr = ImageDraw.Draw(im); w = dr.textlength(label, font=font)
        dr.rectangle((6, 6, 16 + w, 32), fill=(0, 0, 0)); dr.text((11, 9), label, fill=(255, 255, 255), font=font)
        tiles.append(im)
    rows = (len(tiles) + cols - 1) // cols; gap = 4
    W = cols * width + (cols + 1) * gap; H = rows * tiles[0].height + (rows + 1) * gap
    s = Image.new("RGB", (W, H), (255, 255, 255))
    for i, im in enumerate(tiles):
        s.paste(im, (gap + (i % cols) * (width + gap), gap + (i // cols) * (im.height + gap)))
    s.save(out, quality=85); print("wrote", out, s.size)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "extract": extract(sys.argv[2], sys.argv[3])
    elif cmd == "layout": layout(sys.argv[2], sys.argv[3])
    elif cmd == "banners": banners(sys.argv[2], sys.argv[3])
    elif cmd == "sheet": sheet(sys.argv[2], sys.argv[3], [int(x) for x in sys.argv[4].split(",")])
