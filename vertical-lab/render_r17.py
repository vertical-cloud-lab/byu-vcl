"""Round 17 (#303, PR #318): the safety batch (PRs #470-#487, point_of_use_batch.py) in the renders. render_r16.py's
job table with the folder changed to out/r17/ (git-ignored) and the batch's own clip added; the long-form takes
out/r17/ first, then round 16's clips recovered from its YouTube copy (out/r16/, r15_recover.py with R15_URL and
R15_COMMIT set to round 16's), then out/mp4/.

Sterling, 2026-12-01 (PR #318): "fold the vertical lab's safety batch into the main renders and the top-level docs".

    python3 render_r17.py list | queue JOB ... | check [JOB ...]     # as render_r16.py
    LONGFORM_HD_DIR=r17,r16 LONGFORM_AUDIT_TAG=round17 python3 longform.py
"""
from __future__ import annotations

import sys

import render_r16 as R

R.R16 = R.OUT / "r17"
R.COMMON["VIZ3D_HD_DIR"] = "r17"
R.LOGS = R.Path("/tmp/rl17")
R.JOBS["safety_batch"] = (["point_of_use_batch.py", "clip"], {"VLAB_ONLY_TRAYS": ""}, 4500, R.FPS_HEAVY,
                          ["safety_batch.mp4"])
# round 17: the memory each actually took here (RSS 3.0-4.0 GB), so they run beside the set-up movie's 7.7 GB
for _k in ("svc_services", "svc_hookups"):
    R.JOBS[_k] = R.JOBS[_k][:2] + (4000,) + R.JOBS[_k][3:]

if __name__ == "__main__":
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("list", [])
    if cmd == "queue":
        R.queue(args)
    elif cmd == "check":
        R.check(args)
    else:
        for n, (argv, env, mem, fps, outs) in R.JOBS.items():
            print(f"{n:16s} {' '.join(argv):32s} {R.fps_of(n):3d} fps {mem:5d} MB {env} -> {outs}")
