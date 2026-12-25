# Compare each job's staged slice file with its worktree's (read-only), and count rows, events and checkpoints.
import glob, json, re, sys
from pathlib import Path
base = Path(sys.argv[1])
def rid(line):
    m = re.search(r'"events_file": "out/twin6/events/(.+?)\.json(?:\.xz)?"', line)
    return m.group(1) if m else None
for p in sys.argv[2:]:
    d = base / p
    plan = json.load(open(glob.glob(str(d / "*.json"))[0]))
    for j in plan["jobs"]:
        k = j["job"]; wt = d / "jobs" / f"job-{k}" / "vertical-lab" / "out" / "twin6"
        st = d / "stage" / f"rows-{p}-{k}"
        for f in sorted(wt.glob(f"runs/*.slice-{p}-{k}.jsonl")):
            sf = st / "runs" / f.name
            wl = [l for l in f.read_text().splitlines() if l.strip()]
            sl = [l for l in sf.read_text().splitlines() if l.strip()] if sf.exists() else []
            ids = [rid(l) for l in wl]
            ev = [i for i in ids if (wt / "events" / f"{i}.json.xz").exists()]
            ck = [i for i in ids if (wt / "checkpoints" / f"{i}.ckpt.xz").exists()]
            print(f"{p} job {k}: worktree {len(wl)} rows, stage {len(sl)} rows, same={sf.exists() and sf.read_bytes() == f.read_bytes()}, "
                  f"events for rows {len(ev)}/{len(ids)}, checkpoints left beside a row {len(ck)}, unique ids {len(set(ids))}")
