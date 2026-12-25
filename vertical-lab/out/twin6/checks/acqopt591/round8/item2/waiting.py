"""The copper designs of a run that passed the small screening deposit (Base2.advance2's rule: a block with density
>= 0.98 and cracks < 0.3) and have no large deposit at the run's end; per design the small deposit's day, the lot's
stage and what the planner holds for it (``todo``) or the engine has in flight (``pending``)."""
import sys
sys.path.insert(0, "/tmp/r8/item2")
from load import trace

def waiting(pol, s):
    cu = trace(pol, s)["campaigns"]["onr_cu"]
    out = []
    for d in cu["designs"]:
        if not d["lots"]:
            continue
        small = [b for b in d["builds"] if b["mode"] == "blown_small"]
        large = [b for b in d["builds"] if b["mode"] == "blown_large"]
        passed = [b for b in small if any(m[0] is not None and m[0] >= 0.98 and (m[1] or 0) < 0.3 for m in b["meas"])]
        if passed and not large:
            out.append(dict(id=d["id"], small_d=min(b["t_d"] for b in passed),
                            stages=sorted({l["stage"] for l in d["lots"]}), todo=d["todo"], pending=d["pending"],
                            rem=[round(l["remaining_g"]) for l in d["lots"]]))
    return out

if __name__ == "__main__":
    for pol, s in [("gpbo7", 0), ("gpbo", 0), ("gpbo7", 3)]:
        w = waiting(pol, s)
        print("=====", pol, s, "passed small, no large:", len(w))
        for x in sorted(w, key=lambda x: x["small_d"]):
            print("  ", x)
