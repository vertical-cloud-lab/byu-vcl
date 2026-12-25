"""Round 8's paired runs, a few at a time (issue 591, item 7).

    cd vertical-lab
    python out/twin6/checks/acqopt591/round8/queue8.py OUT_DIR SLOTS JOB [JOB ...]

Each JOB is ``LAB:POLICY:SEED`` (one year). Runs ``run8.py`` for each, at most SLOTS at once, each one thread (torch and
OpenBLAS) under a
memory cap (``MEM_KB``) at low priority, longest first, and keeps ``OUT_DIR/queue.json`` up to date (start, end, return
code, wall minutes; ``QUEUE_TAG`` names a second queue's file; ``QUEUE_MAX_TOTAL`` holds new jobs while that many
``run8.py`` run, this queue's or another's; ``QUEUE_ORDER=given`` keeps the jobs' order instead of longest first). A job whose row exists is skipped. Logs go to ``OUT_DIR/log_NAME.txt``. Everything is simulated.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MEM_KB = 3_500_000
DAYS = 365
COST = {"gpbo7": 10.0, "saasbo7": 30.0, "gpbo": 2.0, "random_filtered": 1.5, "random_uniform": 1.0}


def main(argv):
    out, slots, jobs = Path(argv[0]), int(argv[1]), argv[2:]
    out.mkdir(parents=True, exist_ok=True)
    tag = os.environ.get("QUEUE_TAG")
    qp = out / (f"queue_{tag}.json" if tag else "queue.json")
    Q = json.loads(qp.read_text()) if qp.exists() else {}
    todo = []
    for j in jobs:
        lab, pol, seed = j.split(":")
        name = f"{lab}_{pol}_s{seed}"
        if (out / f"{name}.row.pkl.xz").exists():
            continue
        todo.append((COST.get(pol, 1.0) * (1.0 if lab == "vertical" else 0.25), lab, pol, seed, name))
    if os.environ.get("QUEUE_ORDER") != "given":               # "given": the jobs in the order named
        todo.sort(key=lambda x: -x[0])
    live = {}

    def save():
        qp.write_text(json.dumps(Q, indent=1))

    max_total = int(os.environ.get("QUEUE_MAX_TOTAL", "0"))     # > 0: no new job while this many run8.py run in all

    def n_running():
        n = 0
        for d in Path("/proc").iterdir():
            if d.name.isdigit():
                try:
                    n += b"run8.py" in (d / "cmdline").read_bytes()
                except OSError:
                    pass
        return n

    while todo or live:
        while todo and len(live) < slots and (not max_total or n_running() < max_total):
            _, lab, pol, seed, name = todo.pop(0)
            log = open(out / f"log_{name}.txt", "w")
            cmd = ["bash", "-c", f"ulimit -v {MEM_KB}; exec nice -n 8 python {HERE / 'run8.py'} {lab} {pol} {seed} "
                                 f"{DAYS} {out}"]
            # one thread a run: torch is set to one thread in run8.py, and numpy's OpenBLAS would otherwise start one
            # thread a core (round 8's first start ran at a load of 13 on 4 cores)
            env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
            p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env)
            live[name] = (p, time.time(), log)
            Q[name] = dict(status="running", start=time.strftime("%H:%M:%S", time.gmtime()), pid=p.pid)
            save()
        time.sleep(20)
        for name, (p, t0, log) in list(live.items()):
            rc = p.poll()
            if rc is None:
                continue
            log.close()
            Q[name].update(status="done" if rc == 0 else "crashed", rc=rc, end=time.strftime("%H:%M:%S", time.gmtime()),
                           wall_min=round((time.time() - t0) / 60.0, 1))
            del live[name]
            save()


if __name__ == "__main__":
    main(sys.argv[1:])
