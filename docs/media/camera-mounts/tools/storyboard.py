"""Download a broadcast's storyboard sprite sheets through the Pi relay and build a timeline.

Usage: storyboard.py <video_id> [sb2|sb1|sb0]
Writes /tmp/yt/sb/<id>/timeline.json  [{t, mean, diff_prev, diff_med}] and thumbs.npy
"""
import json, os, sys, io, time
import numpy as np, requests
from PIL import Image
PROXY = {"http": "socks5h://127.0.0.1:1080", "https": "socks5h://127.0.0.1:1080"}
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
vid = sys.argv[1]; fmt = sys.argv[2] if len(sys.argv) > 2 else "sb2"
info = json.load(open(f"/tmp/yt/info/{vid}.json"))
f = next(x for x in info["formats"] if x["format_id"] == fmt)
rows, cols, w, h, fps = f["rows"], f["columns"], f["width"], f["height"], f["fps"]
d = f"/tmp/yt/sb/{vid}/{fmt}"; os.makedirs(d, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = UA
thumbs = []
for j, frag in enumerate(f["fragments"]):
    p = os.path.join(d, f"{j:04d}.img")
    if not os.path.exists(p):
        url = frag.get("url") or (f["fragment_base_url"] + frag["path"])
        for attempt in range(3):
            try:
                r = S.get(url, proxies=PROXY, timeout=60); r.raise_for_status(); break
            except Exception as e:
                if attempt == 2: raise
                time.sleep(2)
        open(p, "wb").write(r.content)
    im = Image.open(p).convert("RGB")
    W, H = im.size
    if j == 0:
        tw, th = W // cols, H // rows
    n = round(frag["duration"] * fps)
    for k in range(min(n, rows * cols)):
        r_, c_ = divmod(k, cols)
        if (r_ + 1) * th > H or (c_ + 1) * tw > W:
            break
        thumbs.append(np.asarray(im.crop((c_ * tw, r_ * th, c_ * tw + tw, r_ * th + th))))
T = np.stack(thumbs).astype(np.float32)
g = T.mean(axis=3)
med = np.median(g, axis=0)
tl = []
for i in range(len(g)):
    tl.append({"t": round(i / fps, 1), "mean": round(float(g[i].mean()), 1),
               "diff_prev": round(float(np.abs(g[i] - g[i - 1]).mean()), 2) if i else 0.0,
               "diff_med": round(float(np.abs(g[i] - med).mean()), 2)})
np.save(f"/tmp/yt/sb/{vid}/{fmt}_thumbs.npy", T.astype(np.uint8))
json.dump({"vid": vid, "fmt": fmt, "fps": fps, "tw": int(T.shape[2]), "th": int(T.shape[1]),
           "release_timestamp": info.get("release_timestamp"), "duration": info.get("duration"),
           "title": info.get("title"), "timeline": tl}, open(f"/tmp/yt/sb/{vid}/{fmt}_timeline.json", "w"))
print(vid, fmt, len(tl), "thumbs", T.shape[1:3], "sheets", len(f["fragments"]),
      "bytes", sum(os.path.getsize(os.path.join(d, x)) for x in os.listdir(d)))
