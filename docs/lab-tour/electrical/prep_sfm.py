"""Pick the shorts' frames for structure from motion: every kept 0.5 s frame with Laplacian sharpness >= MIN,
resized to 720 x 1280 (portrait). Written as /tmp/elec/sfm/images/<VID>_t<ms>.jpg.
usage: prep_sfm.py MIN VID [VID ...]"""
import csv, os, sys, cv2
WORK = os.environ.get("WORK", "/tmp/elec")
mn = float(sys.argv[1]); out = WORK + "/sfm/images"
for vid in sys.argv[2:]:
    rows = list(csv.DictReader(open(WORK + "/frames/%s/frames.csv" % vid)))
    k = 0
    for r in rows:
        if float(r["sharp"]) < mn: continue
        im = cv2.imread(WORK + "/frames/%s/%s" % (vid, r["file"]))
        im = cv2.resize(im, (720, 1280), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(out, r["file"]), im, [cv2.IMWRITE_JPEG_QUALITY, 92]); k += 1
    print(vid, k, "of", len(rows), "frames kept for SfM")
