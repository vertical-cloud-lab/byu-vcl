"""Stage 0: the run stopped inside a simulated day (stop_h=2700, day 112.5) and carried on, against the unbroken run (both conventional gpbo7 seed 0 to day 130, noise=fixed). Paths are this session's /tmp/s0/smoke. Everything is simulated."""
import json, lzma, pickle, sys
sys.path.insert(0, "/home/runner/work/byu-vcl/byu-vcl/vertical-lab")
A = "/tmp/s0/smoke/conventional_gpbo7_s0"
B = "/tmp/s0/smoke/inday_conventional_gpbo7_s0"
n = "conventional_gpbo7_s0"
ra = pickle.load(lzma.open(f"{A}/{n}.row.pkl.xz"))
rb = pickle.load(lzma.open(f"{B}/{n}.row.pkl.xz"))
out = {}
for k in ra["campaigns"]:
    ca, cb = ra["campaigns"][k], rb["campaigns"][k]
    same = {f: ca.get(f) == cb.get(f) for f in ("best_new", "n_new_alloys", "spent", "demonstrated", "spend_curve")}
    out[k] = same
print("row campaigns identical:", json.dumps(out))
def dec(d):
    rows = []
    import glob
    for f in sorted(glob.glob(f"{d}/logs_{n}/*/decisions.jsonl")):
        for line in open(f):
            r = json.loads(line)
            rows.append((r["campaign"], r["day"], json.dumps([p["z"] for p in r.get("picks", [])])))
    return rows
da, db = dec(A), dec(B)
print("decisions:", len(da), len(db), "picks identical:", da == db)
if da != db:
    for i, (x, y) in enumerate(zip(da, db)):
        if x != y:
            print("first difference at decision", i, x[:2], y[:2]); break
