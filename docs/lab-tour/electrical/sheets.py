"""Contact sheets: the sharpest kept frame per STEP seconds, COLS x ROWS per sheet, labeled with the time.
usage: sheets.py FRAMEDIR OUTDIR [STEP=1.0] [COLS=4] [ROWS=3] [THUMBW=300]"""
import csv, os, sys
import cv2, numpy as np
fd, od = sys.argv[1:3]
step = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 4
rows_ = int(sys.argv[5]) if len(sys.argv) > 5 else 3
tw = int(sys.argv[6]) if len(sys.argv) > 6 else 300
os.makedirs(od, exist_ok=True)
fr = list(csv.DictReader(open(os.path.join(fd, "frames.csv"))))
groups = {}
for r in fr:
    k = int(float(r["t"]) // step)
    if k not in groups or float(r["sharp"]) > float(groups[k]["sharp"]): groups[k] = r
pick = [groups[k] for k in sorted(groups)]
per = cols * rows_
vid = pick[0]["file"].split("_t")[0]
for si in range(0, len(pick), per):
    tiles = []
    for r in pick[si:si + per]:
        im = cv2.imread(os.path.join(fd, r["file"]))
        h, w = im.shape[:2]; th = int(round(h * tw / w))
        im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
        t = float(r["t"]); lab = "%d:%04.1f" % (t // 60, t % 60)
        cv2.rectangle(im, (0, 0), (tw, 26), (0, 0, 0), -1)
        cv2.putText(im, lab, (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
        tiles.append(im)
    th = tiles[0].shape[0]
    while len(tiles) < per: tiles.append(np.zeros((th, tw, 3), np.uint8))
    grid = np.vstack([np.hstack(tiles[r * cols:(r + 1) * cols]) for r in range(rows_)])
    t0 = float(pick[si]["t"]); t1 = float(pick[min(si + per, len(pick)) - 1]["t"])
    cv2.imwrite(os.path.join(od, "%s_sheet_%03d_%03d.jpg" % (vid, int(t0), int(t1))), grid, [cv2.IMWRITE_JPEG_QUALITY, 85])
print(vid, len(pick), "tiles,", (len(pick) + per - 1) // per, "sheets")
