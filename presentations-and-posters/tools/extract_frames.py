"""Extract full-resolution JPEG frames at key timestamps and make a labelled colour contact sheet."""
import json, subprocess, sys, os
from PIL import Image, ImageDraw
video, keys_json, outdir, sheet = sys.argv[1:5]
os.makedirs(outdir, exist_ok=True)
keys = json.load(open(keys_json))
for k in keys:
    fn = os.path.join(outdir, "t%05d.jpg" % round(k["t"]))
    k["file"] = os.path.basename(fn)
    if not os.path.exists(fn):
        subprocess.run(["nice", "-n", "10", "ffmpeg", "-v", "error", "-ss", "%.2f" % k["t"], "-i", video,
                        "-frames:v", "1", "-q:v", "3", "-y", fn], check=True)
json.dump(keys, open(keys_json, "w"), indent=1)
cols, w = 6, 320
ims = [Image.open(os.path.join(outdir, k["file"])) for k in keys]
h = int(w * ims[0].height / ims[0].width)
rows = (len(ims) + cols - 1) // cols
S = Image.new("RGB", (cols * w, rows * (h + 14)), "white"); dr = ImageDraw.Draw(S)
for n, (k, im) in enumerate(zip(keys, ims)):
    x, y = (n % cols) * w, (n // cols) * (h + 14)
    S.paste(im.resize((w, h)), (x, y))
    dr.text((x + 3, y + h + 1), "#%d %d:%02d" % (n, k["t"] // 60, k["t"] % 60), fill="black")
S.save(sheet); print(sheet, S.size, len(keys))
