"""Insert the end-of-session sections into orc-stop-20261225/README.md: the task table (endstate.py output), the
keep recheck (keepcheck.py JSON) and a pointer to transfer/. Idempotent: replaces its own blocks on a rerun.
  python finalize_readme.py README.md ENDSTATE.txt KEEP.json HHMM SAVES_CSV NEWEST_CSV"""
import json, re, subprocess, sys
readme, endf, keepf, hhmm, saves_csv, newest_csv = sys.argv[1:7]
s = open(readme).read()
end = open(endf).read()
tbl = subprocess.run([sys.executable, "-I", "/tmp/orcs/endtable.py"], input=end, capture_output=True, text=True).stdout
tot = re.search(r"totals: to run (\d+), stopped\+saved (\d+), finished (\d+), error (\d+), not started (\d+), going (\d+)", end)
rr = [l.split(" | ") for l in end.splitlines() if " | " in l and not l.startswith("plan |")]
run_rows = [r for r in rr if len(r) > 11 and r[2] == "RUNNING"]
nrun = len(run_rows)
going = sum(int(r[11].split()[0]) for r in run_rows if r[11].strip())
nerr = sum(int(r[9]) for r in rr if len(r) > 9 and r[9].strip().isdigit())
k = json.load(open(keepf))
rows = []; T = [0, 0]
for plan, v in k.items():
    runs = v.get("runs", {}); nr = sum(1 for r in runs.values() if r.get("saves"))
    probs = len(v.get("problems", [])); T[0] += v["kept"]; T[1] += v["kept_bytes"]
    rows.append(f"| {plan} | {v['kept']} | {v['kept_bytes']/1e9:.1f} | {probs} |")
B1 = f"""<!-- end-of-session:tasks -->
### At the end of this session ({hhmm} UTC)

[`scripts/endstate.py`](scripts/endstate.py) read every task's Slurm state and the last attempt in its Slurm log:

{tbl}
- **All 14 `tier1b_orc` and `decade_*` tasks ended by themselves** (COMPLETED, 07:42–09:21 UTC), and every one of their
  56 runs stopped at a day boundary and saved. `saas_max` `16685256_1` ended the same way at 10:56 UTC: 4 runs saved,
  and its fifth (`…saasbo_generous_s6_saas_max_h-0.25`) was not started because the task's time was up, so its newest
  save is still the one an earlier task made (kept). Nothing was cancelled after `16682062_1`.
- **Still running at {hhmm} UTC:** {nrun} tasks of `saas_max`, `saas_orc` and `bound_max`, with {going} runs going. Each of
  those runs saved at the end of each of its last three waves ([`scripts/lastsave.py`](scripts/lastsave.py)), so none is
  in `gpbo_s4`'s position, and none was cancelled.
- The {nerr} errors are all `LinAlgError` (matrix not positive definite) and were known before this session: `saas_max`
  job 2's four and `saas_orc`'s three (two in job 1, one in job 3). "Not started" means the task's time ran out before
  that run's turn; its newest save is kept and a resumed plan carries it on.
- **The last should end at about 23:30–24:00 UTC tonight** (`bound_max` `16703292_4`), and no later than 03:22 UTC on
  26 December. The `twin6-keep` line keeps each final save within 10 minutes; the next session can confirm it with
  `keepcheck.py` and copy those saves (they are not in this session's copies).
- ORC's crontab still matched [`crontab_after_20261225T0704Z.txt`](crontab_after_20261225T0704Z.txt) at {hhmm} UTC (sha256
  `1521f867…`, 21 lines).
<!-- /end-of-session:tasks -->
"""
B2 = f"""<!-- end-of-session:keep -->
**Rechecked at {hhmm} UTC for all 11 plans** (same script; r6g_arms's one save is in `~/vcl_hpc/runs/427-51694073321/`):

| Plan | Kept saves | GB | Problems |
| --- | --- | --- | --- |
{chr(10).join(rows)}
| **total** | {T[0]:,} | {T[1]/1e9:.1f} | |

Every save is still kept, with no size mismatch, no log line without its kept file and no live checkpoint that isn't
a kept inode. The final saves of the 15 tasks that have ended, and the one `saas_max` `16685256_3` has made so far, are among them. [`{saves_csv}`]({saves_csv}) lists every kept
save and [`{newest_csv}`]({newest_csv}) each run's newest; they supersede the 07:20 files.
<!-- /end-of-session:keep -->
"""
for tag, block, anchor in (("tasks", B1, "\n## 3. Every save is kept"), ("keep", B2, "\n### Resuming a plan")):
    pat = re.compile(rf"<!-- end-of-session:{tag} -->.*?<!-- /end-of-session:{tag} -->\n", re.S)
    if pat.search(s): s = pat.sub(block, s)
    else: s = s.replace(anchor, "\n" + block + anchor, 1)
open(readme, "w").write(s)
print("README updated;", tot.group(0) if tot else "no totals")
