"""Round 18 (#303, PR #318): the clips round 17 left on round 16's floor, drawn again with the safety batch, into
out/r18/ (git-ignored). render_r17.py's job table (itself render_r16.py's) with the folder changed; every clip audits
its own frames as it renders (collide.py's strict rules), chapter 6 included (round 15's helper audit predates the
batch's props, so it no longer covers the final floor).

Sterling, 2026-12-01 (PR #318): "Re-render every clip that still shows round 16's floor without the safety props: the
waste clip, chapters 1 and 3-7, the turnaround and the rest round 17 listed. Each clip must pass its own frame audits
as before ... If it can't all fit, do the chapters where the safety equipment shows most first."

Which clips draw the batch at all: the props are drawn by setup_lab.build (point_of_use.floor_meshes, VLAB_SAFETY_BATCH),
so only the clips built on it can show them: chapters 1 and 4-7, the 9:22 clip (animate.py workflow), the cabling
clip, the maintenance clip, the waste clip, the set-up movie, the finale and the batch's own walk (the last three
were round 17's). Chapters 2 and 3, the turnaround (atom_base.build), the floor-cleaning scenes, the base-camera,
safety, ICP-MS, machining-cell and scale-up clips build floors of their own that never drew setup_lab's stations, so
drawing them again would give the same frames (round 16 found chapter 2 byte-identical): notes/round18.md. This
round, chapters 3 and 2 take the lab's own floor props on the north row from lab_props.py (#379's Class D posts,
#452's units, the batch's floor props, the powder point), so they are drawn again too, last.

    python3 render_r18.py list | queue JOB ... | check [JOB ...]     # as render_r16.py
    LONGFORM_HD_DIR=r18,r17,r16 LONGFORM_AUDIT_TAG=round18 python3 longform.py
"""
from __future__ import annotations

import sys

import render_r16 as R
import render_r17  # noqa: F401  (its job-table changes: the batch's walk, the services clips' memory)

R.R16 = R.OUT / "r18"
R.COMMON["VIZ3D_HD_DIR"] = "r18"
R.LOGS = R.Path("/tmp/rl18")
# round 18: chapter 6 audits itself again (round 15's helper audit is from before the batch's props were on its floor)
R.AUDITED.discard("ch6")

# the order the safety batch shows most in (notes/round18.md): the waste clip looks at the hood's back, where the
# chemical corner now is; chapter 5 crosses the whole floor (the Aconity, the EDM, the Instrons, the cell behind
# them); chapter 1 and the 9:22 clip stand at Shuttle 1's bay; the cabling clip flies over everything
ORDER = ["waste", "ch5", "ch1", "ch3", "svc_cabling", "svc_baycam", "basecams_vlm", "workflow", "ch4", "ch7", "ch6",
         "upkeep"]
# chapter 2 (with lab_props.py's floor props) is ready to draw (`queue ch2`), but didn't fit round 18's six hours; the
# long-form keeps round 17's render of it. The bay- and base-camera clips are services.build_vlm scenes, which have
# drawn #480's exhaust dock in every exhausted slot and the bay since round 17; round 16's frames don't have it

if __name__ == "__main__":
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("list", [])
    if cmd == "queue":
        R.queue(args or ORDER)
    elif cmd == "check":
        R.check(args or ORDER)
    else:
        for n, (argv, env, mem, fps, outs) in R.JOBS.items():
            print(f"{n:16s} {' '.join(argv):32s} {R.fps_of(n):3d} fps {mem:5d} MB {env} -> {outs}")
