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
them go into ``msnt/results/`` and ``msnt/logs/``. Everything is simulated."""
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


def _gh_json(path):
    out = subprocess.run(["gh", "api", "--paginate", path], check=True, capture_output=True, text=True).stdout
    res = []
    for chunk in out.replace("}{", "}\n{").splitlines():
        if chunk.strip():
            res += json.loads(chunk)["artifacts"]
    return res


def download(dl):
    dl = Path(dl)
    for rid in RUNS_S0 + (RUN_MSNT,):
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
    out = HERE / "runs"
    out.mkdir(exist_ok=True)
    man = {}
    for job in sorted(seen):
        rid = done.get(job)
        if rid is None:                                   # never done: the newest dispatch with its artifact
            rid = max(r for r in RUNS_S0 if (dl / str(r) / f"stage0-{job}").exists())
        src, dst = dl / str(rid) / f"stage0-{job}", out / job
        dst.mkdir(exist_ok=True)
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
        if job not in done:                               # a run that raised: keep the end of each decision log
            for lg in sorted((src / f"logs_{job}").rglob("*")):
                if lg.is_file() and lg.suffix in (".txt", ".log", ".jsonl"):
                    tail = lg.read_bytes()[-200_000:]
                    with lzma.open(dst / (lg.name + ".tail.xz"), "wb", preset=9) as fh:
                        fh.write(tail)
        a = _arts(dl, rid).get(f"stage0-{job}", {})
        man[job] = dict(run_id=rid, code=CODE[rid], status="done" if job in done else "not done",
                        artifact=f"stage0-{job}", artifact_id=a.get("id"), bytes=a.get("size_in_bytes"),
                        created=a.get("created_at"), expires=a.get("expires_at"))
    for rid in RUNS_S0:                                   # each dispatch's collected record and test logs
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
    (HERE / "artifacts_s0.json").write_text(json.dumps(dict(dispatches={str(r): CODE[r] for r in RUNS_S0},
                                                            runs=man), indent=1))
    print(len(man), "stage-0 runs extracted;", sum(v["status"] == "done" for v in man.values()), "done")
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
    {"download": download, "extract": extract}[sys.argv[1]](sys.argv[2])
