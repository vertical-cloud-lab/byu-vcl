"""Grab full-resolution frames from archived broadcasts by video offset.

Same approach as byu-vcl's wireless-color-sensor/ot2/stream_grab_pi.py (the documented route):
yt-dlp resolves the HLS media playlist, the segment holding the offset is fetched, and ffmpeg
only ever opens a local file. Difference: this runs on the runner with every request relayed
through a lab Pi (SSH SOCKS tunnel on 127.0.0.1:1080), so YouTube sees the BYU network.

stdin: [{"vid":..., "fmt":"620", "offset": 16469.0, "name": "x.jpg"}, ...]
"""
import json, os, subprocess, sys, re, time
import requests
PROXY = {"http": "socks5h://127.0.0.1:1080", "https": "socks5h://127.0.0.1:1080"}
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
S = requests.Session(); S.headers["User-Agent"] = UA
SEG = "/tmp/yt/seg"; OUT = "/tmp/yt/frames"

def get(url, timeout=120):
    for a in range(3):
        try:
            r = S.get(url, proxies=PROXY, timeout=timeout); r.raise_for_status(); return r.content
        except Exception:
            if a == 2: raise
            time.sleep(3)

def curl(url, path):  # rate-capped, the Pi is on Wi-Fi
    subprocess.run(["curl", "-sS", "-f", "-L", "--retry", "2", "--limit-rate", "2M", "--socks5-hostname", "127.0.0.1:1080",
                    "-A", UA, "-o", path, url], check=True)

def playlist(vid, fmt):
    cache = os.path.join(SEG, f"pl-{vid}-{fmt}.json")
    if os.path.exists(cache):
        return json.load(open(cache))
    info = json.load(open(f"/tmp/yt/info/{vid}.json"))
    f = next(x for x in info["formats"] if x["format_id"] == fmt)
    text = get(f["url"]).decode("utf-8", "replace")
    segs, t, dur, init = [], 0.0, None, None
    for line in text.splitlines():
        if line.startswith("#EXT-X-MAP:"):
            m = re.search(r'URI="([^"]+)"', line); init = m.group(1) if m else None
        elif line.startswith("#EXTINF:"):
            dur = float(line[8:].split(",")[0])
        elif line and not line.startswith("#") and dur is not None:
            segs.append([round(t, 3), dur, line]); t += dur; dur = None
    pl = {"segs": segs, "init": init, "total": t}
    json.dump(pl, open(cache, "w"))
    return pl

def seg_index(segs, off):
    lo, hi = 0, len(segs) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if segs[mid][0] <= off: lo = mid
        else: hi = mid - 1
    return lo

def grab(j):
    vid, fmt, off, name = j["vid"], j["fmt"], float(j["offset"]), j["name"]
    pl = playlist(vid, fmt); segs = pl["segs"]
    i = seg_index(segs, off); start, dur, url = segs[i]
    sp = os.path.join(SEG, f"{vid}-{fmt}-{i}.seg")
    if not os.path.exists(sp):
        raw = sp + ".raw"; curl(url, raw)
        if pl["init"]:
            ip = os.path.join(SEG, f"{vid}-{fmt}-init.mp4")
            if not os.path.exists(ip): curl(pl["init"], ip)
            with open(sp, "wb") as o: o.write(open(ip, "rb").read() + open(raw, "rb").read())
            os.remove(raw)
        else:
            os.rename(raw, sp)
    pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=start_time", "-of",
                         "default=nw=1:nk=1", sp], capture_output=True, text=True).stdout.strip()
    t0 = float(pr) if pr not in ("", "N/A") else 0.0
    within = max(0.0, off - start)
    out = os.path.join(OUT, name)
    # decode from the segment head and step `within` seconds in (robust for TS and fMP4 timelines)
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", sp, "-ss", f"{within:.3f}",
                    "-frames:v", "1", "-q:v", "2", out], check=True)
    wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                         "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
    return {"name": name, "vid": vid, "fmt": fmt, "offset": off, "segment": i, "segment_start": start,
            "segment_dur": dur, "seg_t0": t0, "within": round(within, 3), "size": wh,
            "bytes": os.path.getsize(out), "playlist_total": round(pl["total"], 1)}

res = []
for j in json.load(sys.stdin):
    try:
        r = grab(j); r["ok"] = True
    except Exception as e:
        r = {"name": j["name"], "ok": False, "err": f"{type(e).__name__}: {str(e)[:200]}"}
    print(json.dumps(r), flush=True); res.append(r)
