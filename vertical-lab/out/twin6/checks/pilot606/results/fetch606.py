"""PR 606's pilot: fetch every finished run from the workflow's artifacts and keep the small files in git.

    cd vertical-lab
    python out/twin6/checks/pilot606/results/fetch606.py download DL_DIR     # gh api; needs a token that reads Actions
    python out/twin6/checks/pilot606/results/fetch606.py extract DL_DIR      # writes results/runs/ and artifacts606.json

**Which artifact.** ``pilot606.yml`` uploads each job's run directory as the artifact ``pilot606-<job>`` and each
dispatch's ``pilot606-collected`` (``status.json``: done, stopped at a day, or nothing). The pilot ran in ten rounds
(``ROUNDS``, each resuming the last) and then one job at a time (``LATER``). For each job this takes the newest run whose
``status.json`` calls it done; every job finished in exactly one run. ``vertical_gpbo7_cal_s6`` had not finished by
run 52504447820 (stopped at day 359) and is carried on by run 52562755416, which is left alone here.

**What goes into git** (``results/runs/<job>/``): the row (``NAME.row.pkl.xz``), the recommendations and confirmations
(``NAME.rec.json``), the status, the restarts, the console logs, the memory and CPU log (``NAME.mem.jsonl.xz``,
compressed here) and an extract of the trace with only the designs that have a lot, a build or a test
(``NAME.trace_tested.json.xz``; the rest are proposals never made, about 95 % of the trace). **What stays in the
artifacts:** the full trace (``NAME.trace.json.xz``, 164 MB in all) and the planners' decision logs (``logs_NAME/``,
1.5 GB). Artifacts are kept 90 days from upload: ``artifacts606.json`` gives each one's run, id and expiry
(2027-03-26 to 2027-03-29). Everything is simulated."""
import json
import lzma
import shutil
import subprocess
import sys
from pathlib import Path

REPO = "vertical-cloud-lab/byu-vcl"
WORKFLOW = "pilot606.yml"
ROUNDS = (51904188544, 51940666140, 51975801917, 52012320476, 52049808313, 52083932360, 52122031195, 52162677200,
          52198772721, 52239774030)
LATER_UP_TO = 52504447820             # then one job at a time, up to this run
LEAVE_ALONE = 52562755416             # carrying on vertical_gpbo7_cal_s6: not read
HERE = Path(__file__).resolve().parent


def _gh(path):
    out = subprocess.run(["gh", "api", "--paginate", path], check=True, capture_output=True, text=True).stdout
    return out


def runs():
    """Every run of the workflow up to ``LATER_UP_TO`` (ids and dates)."""
    txt = _gh(f"repos/{REPO}/actions/workflows/{WORKFLOW}/runs?per_page=100")
    out = []
    for chunk in txt.replace("}{", "}\n{").splitlines():
        if not chunk.strip():
            continue
        for r in json.loads(chunk)["workflow_runs"]:
            if r["id"] <= LATER_UP_TO and r["id"] >= ROUNDS[0]:
                out.append(dict(id=r["id"], created=r["created_at"], conclusion=r["conclusion"],
                                head_sha=r["head_sha"]))
    return sorted(out, key=lambda r: r["id"])


def artifacts(run_id):
    txt = _gh(f"repos/{REPO}/actions/runs/{run_id}/artifacts?per_page=100")
    out = []
    for chunk in txt.replace("}{", "}\n{").splitlines():
        if chunk.strip():
            out += json.loads(chunk)["artifacts"]
    return out


def _unzip(aid, dest):
    dest.mkdir(parents=True, exist_ok=True)
    z = dest / "a.zip"
    with z.open("wb") as fh:
        subprocess.run(["gh", "api", f"repos/{REPO}/actions/artifacts/{aid}/zip"], check=True, stdout=fh)
    subprocess.run(["unzip", "-o", "-q", str(z), "-d", str(dest)], check=True)
    z.unlink()


def download(dl):
    dl = Path(dl)
    R = runs()
    arts = {r["id"]: artifacts(r["id"]) for r in R}
    done = {}
    for r in R:                                         # oldest first: a later run's done overwrites
        a = next((a for a in arts[r["id"]] if a["name"] == "pilot606-collected"), None)
        if a is None:
            continue
        _unzip(a["id"], dl / "collected" / str(r["id"]))
        st = json.loads((dl / "collected" / str(r["id"]) / "status.json").read_text())
        for job, s in st.items():
            if s.get("status") == "done":
                done[job] = r["id"]
    man = {}
    for job, rid in sorted(done.items()):
        a = next(a for a in arts[rid] if a["name"] == f"pilot606-{job}")
        _unzip(a["id"], dl / "runs" / job)
        man[job] = dict(run_id=rid, artifact_id=a["id"], artifact=a["name"], bytes=a["size_in_bytes"],
                        created=a["created_at"], expires=a["expires_at"])
    (dl / "manifest.json").write_text(json.dumps(dict(runs=R, jobs=man), indent=1))
    print(len(man), "finished jobs downloaded")


def extract(dl):
    dl = Path(dl)
    man = json.loads((dl / "manifest.json").read_text())
    out = HERE / "runs"
    out.mkdir(exist_ok=True)
    for job in sorted(man["jobs"]):
        src, dst = dl / "runs" / job, out / job
        dst.mkdir(exist_ok=True)
        for f in (f"{job}.row.pkl.xz", f"{job}.rec.json", f"{job}.status.json", f"{job}.restarts.jsonl"):
            if (src / f).exists():
                shutil.copy2(src / f, dst / f)
        for f in sorted(src.glob("console_*.log")):
            shutil.copy2(f, dst / f.name)
        if (src / f"{job}.mem.jsonl").exists():
            with lzma.open(dst / f"{job}.mem.jsonl.xz", "wb", preset=9) as fh:
                fh.write((src / f"{job}.mem.jsonl").read_bytes())
        t = json.load(lzma.open(src / f"{job}.trace.json.xz", "rt"))
        t["campaigns"] = {k: dict(c, designs=[d for d in c["designs"] if d.get("lots") or d.get("builds")
                                              or d.get("tests")])
                          for k, c in t["campaigns"].items()}
        t["extract"] = "designs with a lot, a build or a test only (fetch606.extract); the full trace is in the artifact"
        with lzma.open(dst / f"{job}.trace_tested.json.xz", "wt", preset=9) as fh:
            json.dump(t, fh)
    (HERE / "artifacts606.json").write_text(json.dumps(man, indent=1))
    print(len(man["jobs"]), "jobs extracted to", out)


if __name__ == "__main__":
    {"download": download, "extract": extract}[sys.argv[1]](sys.argv[2])
