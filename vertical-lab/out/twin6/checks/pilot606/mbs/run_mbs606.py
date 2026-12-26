"""PR 606, the mineral-burden cap: one ``pilot606.py`` run with the incumbent record of ``mbs_hook606.py`` installed.

    cd vertical-lab
    python out/twin6/checks/pilot606/mbs/run_mbs606.py LAB POLICY SEED DAYS OUT_DIR [pilot606.py's options]

The arguments are ``pilot606.py``'s and are passed to it unchanged: the run is ``pilot606.py``'s with its own settings
(every round 8 switch, the confirmations, both recommendation rules, the checkpoint and the memory restart, which
re-executes this file). The record adds ``OUT_DIR/NAME.inc.jsonl`` and changes nothing the run computes. Run from the
``vertical-lab`` directory of the checkout to be measured: ``pilot606.py`` and ``twin/`` are taken from there, so the
same file measures the code before the fix (a worktree at ``b1696df``) and after it. Everything is simulated."""
import runpy
import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mbs_hook606  # noqa: E402

a = [x for x in sys.argv[1:] if not x.startswith("--") and "=" not in x]
mbs_hook606.install(a[4], f"{a[0]}_{a[1]}_s{int(a[2])}")
pilot = Path("out/twin6/checks/pilot606/pilot606.py").resolve()
sys.argv = [str(pilot)] + sys.argv[1:]
runpy.run_path(str(pilot), run_name="__main__")
