"""Split a short into still-photo segments and moving-video segments.
usage: segment.py VIDEO OUTJSON
Decodes every frame at 135x240 gray, measures frame-to-frame change and sharpness."""
import json, subprocess, sys
import numpy as np, cv2

video, outjson = sys.argv[1:3]
W, H = 135, 240
probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,r_frame_rate,nb_frames,duration", "-of", "json", video]))["streams"][0]
num, den = map(int, probe["r_frame_rate"].split("/")); fps = num / den
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", "scale=%d:%d,format=gray" % (W, H),
                      "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
frames = []
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H: break
    frames.append(np.frombuffer(b, np.uint8).reshape(H, W).astype(np.float32))
n = len(frames)
diff = np.zeros(n)
for i in range(1, n):
    diff[i] = np.abs(frames[i] - frames[i - 1]).mean()
sharp = np.array([cv2.Laplacian(f, cv2.CV_32F).var() for f in frames])
# still = change below threshold; group runs
still = diff < 0.6
segs = []
i = 0
while i < n:
    j = i
    while j + 1 < n and still[j + 1] == still[i]:
        j += 1
    segs.append(dict(kind="still" if still[i] else "move", f0=i, f1=j, t0=round(i / fps, 3), t1=round((j + 1) / fps, 3)))
    i = j + 1
# merge: a "still" run shorter than 0.5 s is part of motion; then merge neighbors of the same kind
for s in segs:
    if s["kind"] == "still" and (s["f1"] - s["f0"] + 1) < 0.5 * fps:
        s["kind"] = "move"
merged = []
for s in segs:
    if merged and merged[-1]["kind"] == s["kind"]:
        merged[-1]["f1"] = s["f1"]; merged[-1]["t1"] = s["t1"]
    else:
        merged.append(dict(s))
# a still that starts with a hard cut is a photo; record the cut size
for s in merged:
    s["cut_in"] = round(float(diff[s["f0"]]), 2)
    s["dur"] = round(s["t1"] - s["t0"], 2)
    s["sharp_med"] = round(float(np.median(sharp[s["f0"]:s["f1"] + 1])), 1)
json.dump(dict(video=video, fps=fps, n=n, width=probe["width"], height=probe["height"], segments=merged,
               diff=[round(float(x), 2) for x in diff], sharp=[round(float(x), 1) for x in sharp]),
          open(outjson, "w"))
print("%s: %d frames at %.2f fps; %d segments: %d still (%.1f s), %d moving (%.1f s)" % (
    video.split("/")[-1], n, fps, len(merged),
    sum(s["kind"] == "still" for s in merged), sum(s["dur"] for s in merged if s["kind"] == "still"),
    sum(s["kind"] == "move" for s in merged), sum(s["dur"] for s in merged if s["kind"] == "move")))
for s in merged:
    print("  %-5s %6.2f-%6.2f (%5.2f s) cut_in=%5.1f sharp=%6.1f" % (s["kind"], s["t0"], s["t1"], s["dur"], s["cut_in"], s["sharp_med"]))
