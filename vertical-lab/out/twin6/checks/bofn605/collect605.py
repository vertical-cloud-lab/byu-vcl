"""Issue 605: gathers the paired check's runs into the layout ``paired605.py`` and ``cost605.py`` read, and copies
what is kept in the repository.

    cd vertical-lab
    python out/twin6/checks/bofn605/collect605.py SRC RUN_DIR KEEP_DIR

``SRC`` is the runner's working tree for the runs: ``rows/`` (each run's ``.row.pkl.xz``, ``.trace.json.xz``,
``.patches.json`` and ``.stopped.json``), ``decisions/`` (the planners' decision logs, ``TWIN_ACQOPT_LOG``: per lab,
``decisions/<lab>/<campaign>_<policy>_s<seed>/``, and for the first two ``gpbo7`` runs of the automated lab, launched
before the logs were split by lab, ``decisions/<campaign>_gpbo7_s<seed>/``), ``logs/`` (each run's standard output
and error), ``freeze/`` (``bofn7``'s frozen points) and ``queue*.log``. ``RUN_DIR`` gets the rows and traces, the
decision logs as ``logs_<lab>/<campaign>_<policy>_s<seed>/decisions.jsonl`` and ``queue.json``. ``KEEP_DIR`` (in the
repository) gets the rows and traces (``runs/``), each decision log compressed (``decisions/``, without the per-decision
arrays), each run's output compressed (``logs/``), the frozen points (``freeze/``) and ``queue.json``. Everything is
simulated.
"""
from __future__ import annotations

import json
import lzma
import shutil
import sys
from pathlib import Path

LABS = ("vertical", "conventional")
CAMPS = ("flaime_al", "onr_cu")


def main(argv):
    src, run_dir, keep = Path(argv[0]), Path(argv[1]), Path(argv[2])
    run_dir.mkdir(parents=True, exist_ok=True)
    for sub in ("runs", "decisions", "logs", "freeze"):
        (keep / sub).mkdir(parents=True, exist_ok=True)
    queue = {}
    for f in sorted((src / "rows").iterdir()):
        name = f.name.split(".")[0]
        shutil.copy2(f, run_dir / f.name)
        shutil.copy2(f, keep / "runs" / f.name)
        if f.name.endswith(".trace.json.xz"):
            queue.setdefault(name, {})["status"] = "done"
        if f.name.endswith(".stopped.json"):
            queue.setdefault(name, {})["stopped"] = json.loads(f.read_text())
    for f in sorted((src / "logs").glob("*.log")):
        name = f.stem
        txt = f.read_text(errors="replace")
        with lzma.open(keep / "logs" / f"{name}.log.xz", "wt") as fh:
            fh.write(txt)
        q = queue.setdefault(name, {})
        if "Traceback" in txt and q.get("status") != "done":
            q["status"] = "crashed"
            q["error"] = txt.strip().splitlines()[-1][:300]
        q.setdefault("status", "running or killed")
    for f in sorted(src.glob("queue*.log")):
        shutil.copy2(f, keep / "logs" / f.name)
    dec = src / "decisions"
    found = []
    for lab in LABS:
        for d in sorted((dec / lab).glob("*_s*")) if (dec / lab).exists() else []:
            found.append((lab, d))
    for d in sorted(dec.glob("*_gpbo7_s*")):                 # the automated lab's first gpbo7 runs (see above)
        found.append(("vertical", d))
    for lab, d in found:
        f = d / "decisions.jsonl"
        if not f.exists():
            continue
        out = run_dir / f"logs_{lab}" / d.name
        out.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, out / "decisions.jsonl")
        with open(f, "rb") as fi, lzma.open(keep / "decisions" / f"{lab}_{d.name}.decisions.jsonl.xz", "wb") as fo:
            shutil.copyfileobj(fi, fo)
    for lab in LABS:
        for f in sorted((src / "freeze" / lab).glob("*.pkl.xz")) if (src / "freeze" / lab).exists() else []:
            (keep / "freeze" / lab).mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, keep / "freeze" / lab / f.name)
    (run_dir / "queue.json").write_text(json.dumps(queue, indent=1))
    (keep / "runs" / "queue.json").write_text(json.dumps(queue, indent=1))
    print(json.dumps(queue, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
