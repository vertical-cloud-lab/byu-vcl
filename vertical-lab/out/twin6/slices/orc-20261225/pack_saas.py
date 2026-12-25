"""ORC session 427-51705904394 (PR 427), 2026-12-25: pack a round 6 plan's rows from its job worktrees, read-only.

    python3 pack_saas.py PLAN_DIR BUNDLE_DIR

For each job of the plan in PLAN_DIR (~/vcl_hpc/twin6/<plan>), BUNDLE_DIR/rows-<plan>-<k>/ gets what twin-slices.yml's
rows-<plan>-<k> artifact holds, so ci/twin_slices.py fold takes it unchanged: runs/ (the job's slice files, rows and
errors), events/ (the event log of every run with a row in the slice, not only the last wave's), and
slices/<plan>/job-<k>/ (the last wave's gpcheck.json and ids.log, and a manifest.json). The manifest is written here
rather than by `ci/twin_slices.py manifest`, which deletes the checkpoints of runs that have rows; this reads only.
A run's checkpoint day is the last "stopped at day N and saved" line for it in the job's kept wave logs
(keep/logs/job-<k>/*/ids.log) and its current ids.log. The staged copy (stage/rows-<plan>-<k>) isn't used: a task
that runs into its time limit can be killed before it re-stages, so it can be older than the worktree.
"""
import glob, json, re, shutil, sys
from pathlib import Path

d, out = Path(sys.argv[1]), Path(sys.argv[2])
plan = json.load(open(glob.glob(str(d / "*.json"))[0]))
name = plan.get("name") or Path(glob.glob(str(d / "*.json"))[0]).stem


def rid_of(row):
    m = re.search(r"events/(.+?)\.json(?:\.xz)?$", row.get("events_file") or "")
    return m.group(1) if m else None


summary = []
for j in plan["jobs"]:
    k = int(j["job"])
    wt = d / "jobs" / f"job-{k}" / "vertical-lab" / "out" / "twin6"
    b = out / f"rows-{name}-{k}"
    (b / "runs").mkdir(parents=True, exist_ok=True)
    rows, errors = {}, []
    for p in sorted(wt.glob(f"runs/*.slice-{name}-{k}.jsonl")) + sorted(wt.glob(f"runs/*.slice-{name}-{k}.errors.jsonl")):
        shutil.copyfile(p, b / "runs" / p.name)
        for line in p.read_text().splitlines():
            if not line.strip():
                continue
            if p.name.endswith(".errors.jsonl"):
                e = json.loads(line)
                errors.append(((e.get("error") or "").strip().splitlines() or [""])[-1])
            else:
                rows[rid_of(json.loads(line))] = p.name
    for r in rows:
        ev = wt / "events" / f"{r}.json.xz"
        if ev.exists():
            (b / "events").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ev, b / "events" / ev.name)
    jd = b / "slices" / name / f"job-{k}"
    jd.mkdir(parents=True, exist_ok=True)
    src = wt / "slices" / name / f"job-{k}"
    for f in ("gpcheck.json", "ids.log"):
        if (src / f).exists():
            shutil.copyfile(src / f, jd / f)
    days = {}
    logs = sorted(glob.glob(str(d / "keep" / "logs" / f"job-{k}" / "*" / "ids.log"))) + [str(src / "ids.log")]
    for lg in logs:
        if Path(lg).exists():
            for m in re.finditer(r"\s(\S+): stopped at day ([0-9.]+) and saved", Path(lg).read_text(errors="replace")):
                days[m.group(1)] = float(m.group(2))
    ck, status = {}, {}
    for r in j["runs"]:
        c = wt / "checkpoints" / f"{r}.ckpt.xz"
        if r in rows:
            status[r] = "row"
        elif c.exists():
            status[r] = "checkpoint"
            ck[r] = dict(day=days.get(r), bytes=c.stat().st_size)
        else:
            status[r] = "no row, no checkpoint"
    m = dict(plan=name, job=k, slice=f"{name}-{k}", runs=status, checkpoints=ck, errors=errors,
             n_rows=sum(1 for v in status.values() if v == "row"),
             n_waiting=sum(1 for v in status.values() if v != "row"),
             packed_by="ORC session 427-51705904394 (PR 427), read from the job's worktree; n_rows counts every row "
                       "of the slice, not only the last wave's")
    (jd / "manifest.json").write_text(json.dumps(m, indent=1) + "\n")
    summary.append(f"{name} job {k}: {m['n_rows']} rows, {len(ck)} checkpoints, {m['n_waiting']} waiting, "
                   f"{len(list((b / 'events').glob('*.json.xz'))) if (b / 'events').exists() else 0} event logs")
print("\n".join(summary))
