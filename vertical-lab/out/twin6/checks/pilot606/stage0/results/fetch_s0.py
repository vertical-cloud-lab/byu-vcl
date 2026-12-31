"""PR 606 stage 0 and the MS&T level: fetch the hosted runs' artifacts and keep the small files in git.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/results/fetch_s0.py download DL_DIR   # gh api; a token that reads Actions
    python out/twin6/checks/pilot606/stage0/results/fetch_s0.py extract DL_DIR    # stage0/results/runs/, msnt/results/

``DL_DIR/<run id>/<artifact name>/`` holds each artifact unzipped. Stage 0 ran in four dispatches of
``stage0_606.yml`` (``RUNS_S0``) and the MS&T level in one of ``msnt606.yml`` (``RUN_MSNT``), all approved by Sterling
(PR 606, 2026-12-30 and 12-31). Each stage-0 dispatch uploads every run's directory as ``stage0-<run>`` and a
``stage0-collected`` (``status.json``: done, stopped at a day, or nothing). For each run this takes the newest dispatch
whose ``status.json`` calls it done; a run done in none (the crash) is taken from the newest dispatch that has its
artifact, for its logs.

**What goes into git** (``stage0/results/runs/<run>/``): the row (``NAME.row.pkl.xz``), the recommendations
(``NAME.rec.json``), the status, the restarts and in-day saves, the cut's log (``NAME.fast.jsonl``), the console logs,
the memory and CPU log (``NAME.mem.jsonl.xz``, compressed here), the pin, and an extract of the trace with only the
designs that have a lot, a build or a test (``NAME.trace_tested.json.xz``). For a run that raised, the tail of its
decision log too. **What stays in the artifacts:** the full trace (``NAME.trace.json.xz``), the kept checkpoints
(``NAME.d120/d240/dNNN.ckpt.xz``) and the planners' decision logs (``logs_NAME/``). Artifacts are kept 90 days from
upload; ``artifacts_s0.json`` gives each one's run, id and expiry. The MS&T level's run files are small, so all of
them go into ``msnt/results/`` and ``msnt/logs/``.

**The checks of the fixes (added 2026-12-31, after the five dispatches):**

    python out/twin6/checks/pilot606/stage0/results/fetch_s0.py download DL_DIR 52954273732 52954277432 52993682767
    python out/twin6/checks/pilot606/stage0/results/fetch_s0.py extract_checks DL_DIR

Three more dispatches of ``stage0_606.yml`` (``RUNS_CHECKS``), inside the same approval: the 24 ``random_filtered``
runs with aluminum's mineral-burden cap (fault 2's fix) and ``vertical_bofn7_pn_s3_d240`` with fault 3's fix, at
``0adfdbd``; and the ``fullyear`` group (one automated ``gpbo7_cal`` and one ``bofn7``, seed 0, day 0 to 365) at
``84f9393``, in two dispatches (the second carried ``bofn7`` on from its day-333 save). Their runs go into
``runs/`` like the others. The rows they replace, and the two ``pkgfn3_ga`` rows that fault 1's check runs replace
(``faults/fault1/runs/``), moved to ``superseded/`` (``SUPERSEDED``; ``superseded/README.md`` says why for each). A
superseded row is kept for the record and read by nothing that describes an arm. Everything is simulated."""
import json
import lzma
import shutil
import subprocess
import sys
from pathlib import Path

REPO = "vertical-cloud-lab/byu-vcl"
RUNS_S0 = (52906387435, 52916234534, 52926088255, 52933697288)   # oldest first: a later dispatch's done wins
RUN_MSNT = 52905971763
HERE = Path(__file__).resolve().parent
PILOT = HERE.parents[1]
CODE = {52906387435: "ac32eba", 52916234534: "fdbeb9a", 52926088255: "ac32eba", 52933697288: "ac32eba"}
# the checks of the fixes, 2026-12-31 (oldest first; a later dispatch's done wins). The code each checked out is in
# its plan job's log ("ref:"); TWIN_PIN=off and S0_FAST=1 in all three, as in the five before
RUNS_CHECKS = (52954273732, 52954277432, 52993682767)
CODE.update({52954273732: "0adfdbd", 52954277432: "84f9393", 52993682767: "84f9393"})
# rows that no longer describe their arms: name -> (why, what replaces it). They live in superseded/, never runs/
_RF = ("fault 2: the random arms searched without aluminum's mineral-burden cap, which every other method's region "
       "has; rerun with the cap at 0adfdbd (run 52954273732)")
SUPERSEDED = {f"{lab}_random_filtered{v}_s{s}": (_RF, f"runs/{lab}_random_filtered{v}_s{s} (run 52954273732)")
              for lab, n in (("conventional", 8), ("vertical", 4)) for v in ("", "_pn") for s in range(n)}
SUPERSEDED["vertical_bofn7_pn_s3_d240"] = (
    "fault 3: its first 17 decisions refit copper's crack model on a constant column normalized to a 1e-6 range "
    "(no crash, but a wrong covariance); rerun with the fix at 0adfdbd (run 52954273732)",
    "runs/vertical_bofn7_pn_s3_d240 (run 52954273732)")
for _n in ("conventional_pkgfn3_ga_s0", "vertical_pkgfn3_ga_s0_d240"):
    SUPERSEDED[_n] = ("fault 1: the planner lost the CALPHAD result of every lot filed under round 8's lab ids, so it "
                      "printed no new alloy after its start; fixed in d2ffa2d and 5517eff",
                      f"../faults/fault1/runs/{_n} (this repo's session runner, seed 0, fixed code; not a hosted run)")


def _gh_json(path):
    out = subprocess.run(["gh", "api", "--paginate", path], check=True, capture_output=True, text=True).stdout
    res = []
    for chunk in out.replace("}{", "}\n{").splitlines():
        if chunk.strip():
            res += json.loads(chunk)["artifacts"]
    return res


def download(dl, *rids):
    """Every artifact of the given runs (default: the five dispatches), unzipped into ``DL_DIR/<run id>/<name>/``."""
    dl = Path(dl)
    for rid in (tuple(int(r) for r in rids) or RUNS_S0 + (RUN_MSNT,)):
        arts = _gh_json(f"repos/{REPO}/actions/runs/{rid}/artifacts?per_page=100")
        (dl / str(rid)).mkdir(parents=True, exist_ok=True)
        (dl / str(rid) / "artifacts.json").write_text(json.dumps(arts, indent=1))
        for a in arts:
            d = dl / str(rid) / a["name"]
            if (d / ".ok").exists():
                continue
            d.mkdir(parents=True, exist_ok=True)
            z = d.with_suffix(".zip")
            with z.open("wb") as fh:
                subprocess.run(["gh", "api", f"repos/{REPO}/actions/artifacts/{a['id']}/zip"], check=True, stdout=fh)
            subprocess.run(["unzip", "-o", "-q", str(z), "-d", str(d)], check=True)
            z.unlink()
            (d / ".ok").touch()


def _arts(dl, rid):
    p = Path(dl) / str(rid) / "artifacts.json"
    return {a["name"]: a for a in json.loads(p.read_text())} if p.exists() else {}


def extract(dl):
    dl = Path(dl)
    done, seen = {}, {}
    for rid in RUNS_S0:
        st = json.loads((dl / str(rid) / "stage0-collected" / "status.json").read_text())
        for job, s in st.items():
            seen[job] = rid
            if s.get("status") == "done":
                done[job] = rid
    man = {}
    for job in sorted(seen):
        rid = done.get(job)
        if rid is None:                                   # never done: the newest dispatch with its artifact
            rid = max(r for r in RUNS_S0 if (dl / str(r) / f"stage0-{job}").exists())
        src = dl / str(rid) / f"stage0-{job}"
        dst = HERE / ("superseded" if job in SUPERSEDED else "runs") / job
        _copy_run(src, dst, job, job in done)
        a = _arts(dl, rid).get(f"stage0-{job}", {})
        man[job] = dict(run_id=rid, code=CODE[rid], status="done" if job in done else "not done",
                        artifact=f"stage0-{job}", artifact_id=a.get("id"), bytes=a.get("size_in_bytes"),
                        created=a.get("created_at"), expires=a.get("expires_at"))
    _dispatch_records(dl, RUNS_S0)
    _manifest(man, {})
    print(len(man), "stage-0 runs extracted;", sum(v["status"] == "done" for v in man.values()), "done")
    _extract_msnt(dl)


def _copy_run(src, dst, job, done):
    """The small files of one run's artifact into ``dst`` (see the module's docstring)."""
    dst.mkdir(parents=True, exist_ok=True)
    for f in (f"{job}.row.pkl.xz", f"{job}.rec.json", f"{job}.status.json", f"{job}.restarts.jsonl",
              f"{job}.inday.jsonl", f"{job}.fast.jsonl", "pin.txt"):
        if (src / f).exists():
            shutil.copy2(src / f, dst / f)
    for f in sorted(src.glob("console_*.log")):
        shutil.copy2(f, dst / f.name)
    if (src / f"{job}.mem.jsonl").exists():
        with lzma.open(dst / f"{job}.mem.jsonl.xz", "wb", preset=9) as fh:
            fh.write((src / f"{job}.mem.jsonl").read_bytes())
    tp = src / f"{job}.trace.json.xz"
    if tp.exists():
        t = json.load(lzma.open(tp, "rt"))
        t["campaigns"] = {k: dict(c, designs=[d for d in c["designs"] if d.get("lots") or d.get("builds")
                                              or d.get("tests")])
                          for k, c in t["campaigns"].items()}
        t["extract"] = ("designs with a lot, a build or a test only (stage0/results/fetch_s0.extract); "
                        "the full trace is in the artifact")
        with lzma.open(dst / f"{job}.trace_tested.json.xz", "wt", preset=9) as fh:
            json.dump(t, fh)
    if not done:                                      # a run that raised: keep the end of each decision log
        for lg in sorted((src / f"logs_{job}").rglob("*")):
            if lg.is_file() and lg.suffix in (".txt", ".log", ".jsonl"):
                tail = lg.read_bytes()[-200_000:]
                with lzma.open(dst / (lg.name + ".tail.xz"), "wb", preset=9) as fh:
                    fh.write(tail)


def _dispatch_records(dl, rids):
    for rid in rids:                                      # each dispatch's collected record and test logs
        dd = HERE / "dispatch" / str(rid)
        dd.mkdir(parents=True, exist_ok=True)
        for f in ("status.json", "exits.json", "collected.json"):
            p = dl / str(rid) / "stage0-collected" / f
            if p.exists():
                shutil.copy2(p, dd / f)
        for p in sorted((dl / str(rid)).glob("stage0-tests/*.txt")):
            shutil.copy2(p, dd / p.name)
        for name, a in sorted(_arts(dl, rid).items()):
            if name.startswith("stage0rec-"):
                for p in sorted((dl / str(rid) / name).rglob("*")):
                    if p.is_file() and p.name != ".ok":
                        q = dd / name / p.relative_to(dl / str(rid) / name)
                        q.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(p, q)


def _manifest(man, sup):
    """``artifacts_s0.json``: every run in ``runs/`` (``runs``) and every superseded one (``superseded``)."""
    p = HERE / "artifacts_s0.json"
    old = json.loads(p.read_text()) if p.exists() else {}
    runs = dict(old.get("runs", {}))
    sup = dict(old.get("superseded", {}), **sup)
    for k in list(runs) + list(man):                 # an old row of a superseded name moves before a new one lands
        for R in (runs, man):
            if k in R and k in SUPERSEDED and R[k].get("run_id") not in RUNS_CHECKS:
                sup[k] = dict(R.pop(k), why=SUPERSEDED[k][0], replaced_by=SUPERSEDED[k][1])
    runs.update(man)
    disp = {str(r): CODE[r] for r in RUNS_S0 + RUNS_CHECKS if r in CODE}
    p.write_text(json.dumps(dict(dispatches=disp, runs=dict(sorted(runs.items())),
                                 superseded=dict(sorted(sup.items()))), indent=1))


def extract_checks(dl):
    """The three dispatches that checked the fixes (``RUNS_CHECKS``): their runs into ``runs/``, the rows they
    replace already in ``superseded/`` (moved with git mv, 2026-12-31)."""
    dl = Path(dl)
    done, seen = {}, {}
    for rid in RUNS_CHECKS:
        st = json.loads((dl / str(rid) / "stage0-collected" / "status.json").read_text())
        for job, s in st.items():
            seen[job] = rid
            if s.get("status") == "done":
                done[job] = rid
    man = {}
    for job in sorted(seen):
        rid = done.get(job) or max(r for r in RUNS_CHECKS if (dl / str(r) / f"stage0-{job}").exists())
        src, dst = dl / str(rid) / f"stage0-{job}", HERE / "runs" / job
        if dst.exists() and job not in SUPERSEDED and not (dst / "dispatch.txt").exists():
            raise SystemExit(f"{dst} exists and is not superseded: refusing to overwrite it")
        if job in SUPERSEDED and not (HERE / "superseded" / job).exists():
            raise SystemExit(f"{job}: move its old row to superseded/ first")
        if dst.exists():
            shutil.rmtree(dst)
        _copy_run(src, dst, job, job in done)
        (dst / "dispatch.txt").write_text(f"{rid}\n")
        a = _arts(dl, rid).get(f"stage0-{job}", {})
        man[job] = dict(run_id=rid, code=CODE[rid], status="done" if job in done else "not done",
                        artifact=f"stage0-{job}", artifact_id=a.get("id"), bytes=a.get("size_in_bytes"),
                        created=a.get("created_at"), expires=a.get("expires_at"),
                        replaces=f"superseded/{job}" if job in SUPERSEDED else None)
    _dispatch_records(dl, RUNS_CHECKS)
    _manifest(man, {})
    L = ["# Stage 0: superseded rows", "",
         "Written by `fetch_s0.py extract_checks` (2026-12-31). Each row here no longer describes its arm, because a "
         "fault found by stage 0 was fixed after it ran. It is kept for the record; nothing that describes an arm "
         "reads it (`paired_s0.py`, `reprice_s0.py` and stage 2's analysis read `runs/`). Everything is simulated.",
         "", "| Run | Why | Replaced by |", "|---|---|---|"]
    for k in sorted(SUPERSEDED):
        L.append(f"| `{k}` | {SUPERSEDED[k][0]} | `{SUPERSEDED[k][1]}` |")
    L += ["", "**Not superseded but partly out of date** (their B, R and picks stand):", "",
          "- the CPU of every `gpbo7` and `gpbo7_score` row and of `vertical_gpbo7_s0_cf`: they carry the speed cut's "
          "fallback (fault 5, fixed in 183b3d3), about +16 % in the one pair measured. `reprice_s0.py` corrects for it;",
          "- `conventional_bofn7_pn_s2` raised on day 315 (fault 3); its row is the rerun with the fix "
          "(`../faults/fault3/runs/`), which `paired_s0.py` uses in its place.",
          "", "**The pilot's random-search rows** (`../../results/runs/*_random_filtered_s*`, `*_random_uniform_s*`, "
          "32 runs) searched without the cap too (fault 2). They are not rerun; every pilot table and figure that shows "
          "them marks them *uncapped*."]
    (HERE / "superseded" / "README.md").write_text("\n".join(L) + "\n")
    print(len(man), "check runs extracted;", sum(v["status"] == "done" for v in man.values()), "done")


def _extract_msnt(dl):
    # MS&T: every run file and log
    ms = PILOT / "msnt"
    n_res = n_log = 0
    mman = {}
    for d in sorted((dl / str(RUN_MSNT)).iterdir()):
        if not d.is_dir():
            continue
        a = _arts(dl, RUN_MSNT).get(d.name, {})
        mman[d.name] = dict(run_id=RUN_MSNT, artifact_id=a.get("id"), bytes=a.get("size_in_bytes"),
                            expires=a.get("expires_at"))
        for p in sorted((d / "results").rglob("*.json")) if (d / "results").exists() else []:
            q = ms / "results" / p.relative_to(d / "results")
            q.parent.mkdir(parents=True, exist_ok=True)
            if q.exists() and q.read_bytes() != p.read_bytes():
                raise SystemExit(f"{q} differs from the artifact's copy")
            if not q.exists():
                shutil.copy2(p, q)
                n_res += 1
        for p in sorted((d / "logs").glob("*")) if (d / "logs").exists() else []:
            q = ms / "logs" / ("hosted" if p.name.startswith("console_") else "") / p.name
            q.parent.mkdir(parents=True, exist_ok=True)
            if not q.exists():
                shutil.copy2(p, q)
                n_log += 1
        if d.name == "msnt606-collected":
            q = ms / "hosted"
            q.mkdir(exist_ok=True)
            for f in ("status.json", "collected.json", "analysis.txt"):
                if (d / f).exists():
                    shutil.copy2(d / f, q / f)
    (ms / "artifacts_msnt606.json").write_text(json.dumps(mman, indent=1))
    print("MS&T:", n_res, "run files and", n_log, "logs added")


if __name__ == "__main__":
    {"download": download, "extract": extract, "extract_checks": extract_checks}[sys.argv[1]](*sys.argv[2:])
