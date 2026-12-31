"""Mark the pilot's random searches as uncapped in its written reports (2026-12-31).

    cd vertical-lab
    python out/twin6/checks/pilot606/results/mark_uncapped606.py      # idempotent: run again after any generator

The pilot's two random searches, ``random_filtered`` and ``random_uniform``, drew their designs from a region without
aluminum's mineral-burden cap, which every other arm's region has (stage 0's fault 2,
``stage0/faults/faults_s0.md``). They were not rerun. Sterling asked (PR 606, 2026-12-31) that every pilot table and
figure showing them say so.

* The figures and the tables written by ``results/analyze606.py``, ``results/noise/noise606.py``,
  ``plan/reach/target606.py`` and ``plan/mock606.py`` carry the mark themselves (``analyze606.disp``/``cell``).
* The reports below are either written by hand or by scripts of the pilot's preparation that are not re-run. This
  script adds a dated note under each one's title and a dagger after the arm's name in every table row. A run's name
  (``conventional_random_filtered_s0``) is left alone; the note covers it. If one of their generators is re-run, run
  this again.

Nothing here changes a number. Everything is simulated.
"""
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
FAULTS = PILOT / "stage0" / "faults" / "faults_s0.md"
FILES = ("README.md", "confirm_report606.md", "cost606.md", "decision606.md", "mbs/mbs606.md", "mbs/rescore606.md",
         "plan/costs606.md", "plan/reach/target606.md", "plan/seeds606.md", "results/noise/noise606.md",
         "results/results606.md")
TAG = "<!-- uncapped606 -->"
ARM = re.compile(r"(`?)\b(random_filtered|random_uniform)\b(`?)(?!`? †)")


def note(path):
    rel = os.path.relpath(FAULTS, path.parent)
    return (f"{TAG}\n> **Marked on 2026-12-31:** the pilot's random searches (`random_filtered`, `random_uniform`) drew "
            "their designs from a region without aluminum's mineral-burden cap, which every other arm's region has "
            f"(stage 0's fault 2, [`faults_s0.md`]({rel})). They were not rerun. Wherever this report's tables show "
            "them, they are marked † *uncapped*; stage 0's and stage 2's random searches have the cap. Text written "
            "before this note refers to the uncapped versions too.\n")


def mark(path):
    txt = path.read_text()
    lines = txt.split("\n")
    out, changed = [], 0
    for x in lines:
        if x.lstrip().startswith("|"):
            y = ARM.sub(lambda m: f"{m.group(1)}{m.group(2)}{m.group(3)} †", x)
            changed += y != x
            x = y
        out.append(x)
    txt2 = "\n".join(out)
    if TAG not in txt2:
        L = txt2.split("\n")
        k = next((i for i, x in enumerate(L) if x.startswith("# ")), -1)
        L.insert(k + 1, "")
        L.insert(k + 2, note(path))
        txt2 = "\n".join(L)
    if txt2 != txt:
        path.write_text(txt2)
    return changed


def main():
    for f in FILES:
        p = PILOT / f
        n = mark(p)
        print(f"{f}: {n} table rows marked")


if __name__ == "__main__":
    main()
