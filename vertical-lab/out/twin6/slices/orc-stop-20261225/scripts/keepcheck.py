#!/usr/bin/env python3
"""Read-only: for each twin6 plan on ORC, every save twin_keep.sh kept (keep/index.tsv), matched to the simulated day
its wave's ids.log reports ("stopped at day N and saved ... (X MB)"), checks that every live checkpoint is a kept
inode, that every save line has a kept file, and that each kept file's size matches the index. Writes a CSV of every
kept save and a JSON summary. Usage: keepcheck.py OUT_PREFIX plan [plan ...]"""
import csv, glob, json, os, re, sys, time
from pathlib import Path
from datetime import datetime, timezone
ROOT = Path.home() / "vcl_hpc" / "twin6"
SAVE = re.compile(r"(\S+): stopped at day ([0-9.]+) and saved to out/twin6/checkpoints/\S+ \(([0-9.]+) MB\)")
def ts(s): return datetime.strptime(s, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc).timestamp()
def iso(t): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))
out_prefix, plans = sys.argv[1], sys.argv[2:]
rows, summ = [], {}
for name in plans:
    d = ROOT / name
    pj = json.load(open(sorted(glob.glob(str(d / "*.json")))[0]))
    idx = []
    with open(d / "keep" / "index.tsv") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            idx.append(r)
    moved = {}
    if (d / "keep" / "moved.tsv").exists():
        with open(d / "keep" / "moved.tsv") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                moved[r["path"]] = r
    S = dict(plan=name, kept=len(idx), kept_bytes=0, problems=[], runs={}, live_not_kept=[], lines_without_file=[],
             files_without_line=0, size_mismatch=0, moved=len(moved))
    by_job = {}
    for r in idx:
        by_job.setdefault(int(r["job"]), []).append(r)
    for j in pj["jobs"]:
        k = int(j["job"])
        wt = d / "jobs" / f"job-{k}" / "vertical-lab"
        waves = sorted(p.name for p in (d / "keep" / "logs" / f"job-{k}").glob("*") if re.match(r"^\d{8}T\d{6}Z$", p.name))
        wt_s = [ts(w) for w in waves]
        lines = {}   # wave -> {run: (day, MB)}
        for w in waves:
            f = d / "keep" / "logs" / f"job-{k}" / w / "ids.log"
            if f.exists():
                for ln in f.read_text(errors="replace").splitlines():
                    m = SAVE.search(ln)
                    if m:
                        lines.setdefault(w, {})[m.group(1)] = (float(m.group(2)), float(m.group(3)))
        cur = wt / "out" / "twin6" / "slices" / name / f"job-{k}" / "ids.log"
        g = wt / "out" / "twin6" / "slices" / name / f"job-{k}" / "gpcheck.json"
        if cur.exists() and g.exists():
            w = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(g.stat().st_mtime))
            for ln in cur.read_text(errors="replace").splitlines():
                m = SAVE.search(ln)
                if m:
                    lines.setdefault(w, {})[m.group(1)] = (float(m.group(2)), float(m.group(3)))
            if w not in waves:
                waves.append(w); waves.sort(); wt_s = [ts(x) for x in waves]
        used = set()
        kept_inodes = set()
        for r in sorted(by_job.get(k, []), key=lambda r: r["saved_utc"]):
            p = d / r["path"]
            if not p.exists() and r["path"] in moved:
                where = "archive"
                size = int(moved[r["path"]]["bytes"])
            elif p.exists():
                st = p.stat(); size = st.st_size; kept_inodes.add(st.st_ino); where = "home"
            else:
                where, size = "MISSING", None
                S["problems"].append(f"job {k} {r['run_id']} {r['saved_utc']}: kept file missing")
            if size is not None and size != int(r["bytes"]):
                S["size_mismatch"] += 1
            s_t = ts(r["saved_utc"])
            wi = max([i for i, t in enumerate(wt_s) if t <= s_t], default=None)
            day = mb = None
            if wi is not None:
                w = waves[wi]
                v = lines.get(w, {}).get(r["run_id"])
                if v:
                    day, mb = v; used.add((w, r["run_id"]))
            if day is None:
                for f in sorted((Path.home() / "vcl_hpc" / "logs").glob(f"twin6-{name}_*_{k}.out")):
                    for ln in f.read_text(errors="replace").splitlines():
                        m = SAVE.search(ln)
                        if m and m.group(1) == r["run_id"] and abs(float(m.group(3)) - int(r["bytes"]) / 1e6) < 0.06:
                            day, mb = float(m.group(2)), float(m.group(3))
                    if day is not None:
                        S["from_slurm_log"] = S.get("from_slurm_log", 0) + 1
                        break
            if day is None:
                S["files_without_line"] += 1
            S["kept_bytes"] += int(r["bytes"])
            rows.append(dict(plan=name, job=k, run_id=r["run_id"], saved_utc=r["saved_utc"], day=day,
                             mb_logged=mb, bytes=int(r["bytes"]), sha256=r["sha256"], path=(f"archive:vcl_hpc/twin6/{name}/{r['path']}" if where == "archive" else f"~/vcl_hpc/twin6/{name}/{r['path']}"),
                             where=where, wave=waves[wi] if wi is not None else ""))
        for w, L in lines.items():
            for rid, (day, mb) in L.items():
                if (w, rid) not in used:
                    S["lines_without_file"].append(f"job {k} wave {w} {rid} day {day} ({mb} MB)")
        ck = wt / "out" / "twin6" / "checkpoints"
        for f in sorted(ck.glob("*.ckpt.xz")):
            if f.stat().st_ino not in kept_inodes:
                S["live_not_kept"].append(f"job {k} {f.name} saved {iso(f.stat().st_mtime)}")
    # per run: the newest kept save
    for r in rows:
        if r["plan"] != name:
            continue
        R = S["runs"].setdefault(r["run_id"], dict(job=r["job"], saves=0, bytes=0, last=None))
        R["saves"] += 1; R["bytes"] += r["bytes"]
        if R["last"] is None or r["saved_utc"] > R["last"]["saved_utc"]:
            R["last"] = dict(saved_utc=r["saved_utc"], day=r["day"], bytes=r["bytes"], sha256=r["sha256"], path=r["path"])
    S["runs_in_plan"] = sum(len(j["runs"]) for j in pj["jobs"])
    S["runs_with_saves"] = len(S["runs"])
    summ[name] = S
with open(out_prefix + ".csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, list(rows[0].keys())); w.writeheader(); w.writerows(rows)
json.dump(summ, open(out_prefix + ".json", "w"), indent=1)
for n, S in summ.items():
    print(f"{n}: kept {S['kept']} saves ({S['kept_bytes']/1e9:.1f} GB), runs with saves {S['runs_with_saves']}/{S['runs_in_plan']}, "
          f"moved {S['moved']}, days from Slurm logs {S.get('from_slurm_log', 0)}, size mismatches {S['size_mismatch']}, kept files without a log line {S['files_without_line']}, "
          f"log lines without a kept file {len(S['lines_without_file'])}, live checkpoints not kept {len(S['live_not_kept'])}, problems {len(S['problems'])}")
    for x in (S['lines_without_file'][:6] + S['live_not_kept'][:6] + S['problems'][:6]):
        print("   ", x)
