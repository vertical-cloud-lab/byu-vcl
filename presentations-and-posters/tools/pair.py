"""Pair Whisper word timings with key frames and YouTube chapters -> draft markdown.

Boundaries = key-frame shot starts U chapter starts, each snapped to the nearest sentence end
(within SNAP s) so paragraphs do not split mid-sentence. Each span gets the words that start inside
it and the key frames whose shot starts inside it.
"""
import json, sys

vid, asr_json, keys_json, meta_json, out_md = sys.argv[1:6]
SNAP = float(sys.argv[6]) if len(sys.argv) > 6 else 6.0
asr = json.load(open(asr_json)); keys = json.load(open(keys_json)); meta = json.load(open(meta_json))
words = [(w[0], w[2]) for s in asr["segments"] for w in s["words"]]
chapters = [(float(c["start_time"]), c["title"].strip("<>")) for c in (meta.get("chapters") or [])]
def ts(t):
    t = int(t); return "%d:%02d" % (t // 60, t % 60) if t < 3600 else "%d:%02d:%02d" % (t // 3600, t % 3600 // 60, t % 60)
def link(t): return "https://www.youtube.com/watch?v=%s&t=%ds" % (vid, int(t))
# candidate cut points: start time of a word that follows a sentence end
cuts = [words[i][0] for i in range(1, len(words)) if words[i - 1][1].rstrip().endswith((".", "?", "!"))]
def snap(t):
    best = min(cuts, key=lambda c: abs(c - t), default=t)
    return best if abs(best - t) <= SNAP else t
raw = [(float(k["shot_start"]), "frame", k) for k in keys] + [(c[0], "chapter", c) for c in chapters]
events = sorted((((snap(t) if t > 0 else 0.0), kind, obj, t) for t, kind, obj in raw), key=lambda e: (e[0], e[1] != "chapter", e[3]))
bounds = sorted({0.0} | {e[0] for e in events}) + [1e9]
lines = []
for a, b in zip(bounds, bounds[1:]):
    for t, kind, obj, t0 in events:
        if t != a: continue
        if kind == "chapter":
            lines.append("\n## %s ([%s](%s))\n" % (obj[1], ts(obj[0]), link(obj[0])))
    for t, kind, obj, t0 in events:
        if t != a or kind != "frame": continue
        lines.append("![%s](frames/%s)" % (ts(obj["t"]), obj["file"]))
    text = "".join(w for t, w in words if a <= t < b).strip()
    if text:
        lines.append("\n[%s](%s) %s\n" % (ts(a), link(a), text))
open(out_md, "w").write("\n".join(lines).strip() + "\n")
print(out_md, "spans", len(bounds) - 1, "words", len(words))
