"""Print a transcript as lines of words grouped into GAP-second chunks with their start times."""
import json, sys
d = json.load(open(sys.argv[1])); gap = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
line = []; t0 = None
for s in d["segments"]:
    for w in s["words"]:
        if t0 is None: t0 = w["start"]
        if w["start"] - t0 > gap and line:
            print("%d:%04.1f %s" % (t0 // 60, t0 % 60, "".join(line).strip())); line = []; t0 = w["start"]
        line.append(w["word"])
if line: print("%d:%04.1f %s" % (t0 // 60, t0 % 60, "".join(line).strip()))
