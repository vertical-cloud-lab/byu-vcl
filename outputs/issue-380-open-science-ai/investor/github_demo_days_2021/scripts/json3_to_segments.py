"""Turn YouTube json3 automatic captions into timed segments: python -I json3_to_segments.py IN.json3 OUT.json"""
import json, sys
d = json.load(open(sys.argv[1]))
out = []
for ev in d.get("events", []):
    segs = ev.get("segs")
    if not segs or "tStartMs" not in ev:
        continue
    text = "".join(s.get("utf8", "") for s in segs).replace("\n", " ").strip()
    if not text:
        continue
    st = ev["tStartMs"] / 1000
    out.append({"start": round(st, 2), "end": round(st + ev.get("dDurationMs", 0) / 1000, 2), "text": text})
json.dump(out, open(sys.argv[2], "w"), indent=0)
words = sum(len(o["text"].split()) for o in out)
print(f"{len(out)} caption events, {words} words, last at {out[-1]['start']:.0f}s")
