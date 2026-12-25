"""One row of issue 605's paired check: round 7's ``trace_row.py`` with ``bofn7`` registered and copper's open
CALPHAD node given its own error (``twin/opt/calphad7.py``) for every planner.

    cd vertical-lab
    python out/twin6/checks/bofn605/run605.py LAB POLICY SEED DAYS OUT_PREFIX [key=value ...]

The arguments are ``trace_row.py``'s (round 7: ``out/twin6/checks/acqopt591/round7/trace_row.py``), and the row and
trace it writes are the same. ``OUT_PREFIX.patches.json`` records what this script changed before the run. The paired
check passes ``a7=edge,lots,targets``. Everything is simulated.
"""
import json
import os
import runpy
import sys
from pathlib import Path

a = [x for x in sys.argv[1:] if not x.startswith("--") and "=" not in x]
os.environ["TWIN6_DAYS"] = str(int(a[3]))              # read when bench6 is imported
sys.path.insert(0, ".")
from twin.opt import bofn7, calphad7                    # noqa: E402

bofn7.install()
if os.environ.get("TWIN605_CALPHAD7", "1") == "1":
    calphad7.install()
Path(a[4] + ".patches.json").write_text(json.dumps(dict(bofn7="registered in bench6.make_policies",
                                                        calphad7=calphad7.installed(), shift_K=calphad7.SHIFT_K,
                                                        kappa_rms=calphad7.KAPPA_RMS, argv=sys.argv[1:]), indent=1))
runpy.run_path(str(Path("out/twin6/checks/acqopt591/round7/trace_row.py")), run_name="__main__")
