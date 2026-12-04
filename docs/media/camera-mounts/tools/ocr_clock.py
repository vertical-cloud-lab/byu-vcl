"""OCR the burned-in clock on each frame. Lid cam: top-left, %Y-%m-%d_%H-%M-%S local; PiPER: top-right, 'YYYY-MM-DD HH:MM:SS MST'."""
import sys, re, json, subprocess, os
from PIL import Image, ImageOps
def ocr(im):
    p = "/tmp/yt/_ocr.png"; im.save(p)
    return subprocess.run(["tesseract", p, "-", "--psm", "7"], capture_output=True, text=True).stdout.strip()
res = {}
for f in sys.argv[1:]:
    im = Image.open(f).convert("L"); W, H = im.size
    if W == 1920:
        boxes = [(0, 0, 820, 75)]
    else:
        boxes = [(900, 0, W, 50)]
    txt = ""
    for b in boxes:
        c = im.crop(b); c = c.resize((c.width * 2, c.height * 2))
        for variant in (c, ImageOps.invert(c)):
            t = ocr(variant)
            m = re.search(r"(20\d\d)-(\d\d)-(\d\d)[ _](\d\d)[:\-](\d\d)[:\-](\d\d)", t.replace(" ", " "))
            if m:
                txt = "%s-%s-%s %s:%s:%s" % m.groups(); break
            txt = txt or t
        if re.match(r"20\d\d-", txt): break
    res[os.path.basename(f)] = txt
    print(os.path.basename(f), "|", txt)
json.dump(res, open("/tmp/yt/ocr.json", "w"), indent=1)
