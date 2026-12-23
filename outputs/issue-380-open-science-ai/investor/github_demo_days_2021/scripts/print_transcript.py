"""Print the whisper JSONL transcript as timestamped paragraphs (~45 s each) between two times."""
import json, sys
path, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
segs = [json.loads(l) for l in open(path) if l.strip()]
para, pstart = [], None
def flush():
    if para:
        m, s = divmod(int(pstart), 60)
        print(f"[{m:02d}:{s:02d}] " + " ".join(para))
for sg in segs:
    if sg["start"] < t0 or sg["start"] >= t1: continue
    if pstart is None: pstart = sg["start"]
    para.append(sg["text"])
    if sg["end"] - pstart > 45:
        flush(); para, pstart = [], None
flush()
