# For a twin6 plan directory on ORC: per job, the runs left, their checkpoints, errors recorded and ids.log's tail.
import glob, json, os, sys, time
from pathlib import Path
d = Path(sys.argv[1]); jobs = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
plan = json.load(open(glob.glob(str(d / "*.json"))[0])); name = plan.get("name")
for j in plan["jobs"]:
    k = int(j["job"])
    if jobs and k not in jobs: continue
    wt = d / "jobs" / f"job-{k}" / "vertical-lab"
    sys.path.insert(0, str(wt / "ci"))
    import twin_slices as ts
    done = ts.done_ids(wt / "out" / "twin6" / "runs")
    print(f"--- job {k}: {len(j['runs'])} runs, {len([r for r in j['runs'] if r in done])} with rows")
    for r in j["runs"]:
        ck = wt / "out" / "twin6" / "checkpoints" / f"{r}.ckpt.xz"
        s = "row" if r in done else "LEFT"
        if ck.exists():
            st = ck.stat(); s += f", ckpt {st.st_size/1e6:.0f} MB saved {time.strftime('%m-%d %H:%M', time.gmtime(st.st_mtime))} UTC"
        print(f"   {r}: {s}")
    for f in sorted(glob.glob(str(wt / "out" / "twin6" / "runs" / f"*.slice-{name}-{k}.errors.jsonl"))):
        lines = Path(f).read_text().splitlines()
        print(f"   errors file {Path(f).name}: {len(lines)} lines")
        for ln in lines[-8:]:
            try:
                e = json.loads(ln)
                print("     ", {kk: (str(v)[:160]) for kk, v in e.items() if kk in ("id", "run", "run_id", "error", "type", "day", "t", "exc", "message", "when")})
            except Exception:
                print("      ", ln[:200])
    log = wt / "out" / "twin6" / "slices" / name / f"job-{k}" / "ids.log"
    if log.exists():
        st = log.stat()
        print(f"   ids.log ({time.strftime('%m-%d %H:%M', time.gmtime(st.st_mtime))} UTC), last lines:")
        for ln in log.read_text(errors="replace").splitlines()[-6:]:
            print("     ", ln[:260])
