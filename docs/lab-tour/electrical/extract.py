"""Keep the sharpest full-resolution frame of every WIN-second window of a short.
usage: extract.py VIDEO OUTDIR [WIN=0.5]
Writes OUTDIR/<id>_t<ms>.jpg (q93) and OUTDIR/frames.csv (t, frame, sharpness, mean change)."""
import csv, json, os, subprocess, sys
import numpy as np, cv2

video, outdir = sys.argv[1:3]
win = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
vid = os.path.basename(video).split(".")[0]
os.makedirs(outdir, exist_ok=True)
pr = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                "stream=width,height,r_frame_rate", "-of", "json", video]))["streams"][0]
W, H = pr["width"], pr["height"]; num, den = map(int, pr["r_frame_rate"].split("/")); fps = num / den
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                     stdout=subprocess.PIPE, bufsize=W * H * 3 * 4)
best = None; cur_w = 0; rows = []; n = 0; prev = None
def flush(b):
    t, i, s, ch, img = b
    name = "%s_t%06d.jpg" % (vid, round(t * 1000))
    cv2.imwrite(os.path.join(outdir, name), img, [cv2.IMWRITE_JPEG_QUALITY, 93])
    rows.append(dict(file=name, t=round(t, 3), frame=i, sharp=round(s, 1), change=round(ch, 2)))
while True:
    buf = p.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    img = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    g = cv2.cvtColor(cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    s = float(cv2.Laplacian(g, cv2.CV_32F).var())
    small = cv2.resize(g, (W // 8, H // 8)).astype(np.float32)
    ch = 0.0 if prev is None else float(np.abs(small - prev).mean()); prev = small
    t = n / fps; w = int(t // win)
    if w != cur_w and best is not None:
        flush(best); best = None
    cur_w = w
    if best is None or s > best[2]:
        best = (t, n, s, ch, img.copy())
    n += 1
if best is not None: flush(best)
with open(os.path.join(outdir, "frames.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
sh = np.array([r["sharp"] for r in rows])
print("%s: %d frames read, %d kept (one per %.2f s); sharpness p10/p50/p90 = %.0f/%.0f/%.0f" % (
      vid, n, len(rows), win, *np.percentile(sh, [10, 50, 90])))
