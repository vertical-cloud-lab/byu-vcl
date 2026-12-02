"""List lab YouTube videos. usage: python3 /tmp/util/scripts/yt.py [TITLE_OR_DESC_REGEX] [--playlist REGEX] [--channel byu_vcl|hardware_streams] [--desc] [--max N]
Prints: published (America/Denver), recorded/live start-end if any, duration, playlist(s), video id, title. --desc adds 400 chars of description."""
import json, re, argparse
import pandas as pd
ap = argparse.ArgumentParser(); ap.add_argument("regex", nargs="?"); ap.add_argument("--playlist"); ap.add_argument("--channel")
ap.add_argument("--desc", action="store_true"); ap.add_argument("--max", type=int, default=300)
a = ap.parse_args()
d = json.load(open("/tmp/util/yt/youtube.json"))
n = 0
for ch, v in d.items():
    if a.channel and ch != a.channel: continue
    member = {}
    for pid, p in v["playlists"].items():
        for vid in p["videoIds"]: member.setdefault(vid, []).append(p["title"])
    for x in sorted(v["videos"], key=lambda x: x["snippet"]["publishedAt"]):
        sn = x["snippet"]; pls = member.get(x["id"], [])
        text = sn["title"] + "\n" + sn.get("description", "")
        if a.regex and not re.search(a.regex, text, re.I): continue
        if a.playlist and not any(re.search(a.playlist, p, re.I) for p in pls): continue
        pub = pd.Timestamp(sn["publishedAt"]).tz_convert("America/Denver")
        live = x.get("liveStreamingDetails", {})
        ls = live.get("actualStartTime"); le = live.get("actualEndTime")
        lstr = ""
        if ls: lstr = f" live {pd.Timestamp(ls).tz_convert('America/Denver'):%m-%d %H:%M}->{pd.Timestamp(le).tz_convert('America/Denver'):%m-%d %H:%M}" if le else f" live {pd.Timestamp(ls).tz_convert('America/Denver'):%m-%d %H:%M}->(ongoing)"
        rec = (x.get("recordingDetails") or {}).get("recordingDate", "")
        print(f"{pub:%Y-%m-%d %H:%M} {ch[:8]} {x['contentDetails'].get('duration','')}{lstr}{' rec '+rec[:10] if rec else ''} https://youtu.be/{x['id']} [{'; '.join(pls)[:60]}] {sn['title'][:110]}")
        if a.desc: print("    ", re.sub(r"\s+", " ", sn.get("description", ""))[:400])
        n += 1
        if n >= a.max: break
print(n, "videos")
