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
from pathlib import Path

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

def basecams() -> None:
    """out/r18/base_cameras.mp4: this round's VLM half (out/r18/base_cameras_vlm.mp4) and round 16's atomizer half, cut
    from round 16's recovered clip (out/r16/base_cameras.mp4, 30 fps) after its VLM half: 372 frames at 15 fps
    (out/clean/base_cameras_vlm.json, round 16's), so frame 744 at 30. The atomizer half is an atom_base scene with
    neither docks nor the lab's floor, so it is what round 18 would draw."""
    import json
    import subprocess
    n_old = json.loads((R.OUT / "clean" / "base_cameras_vlm.json").read_text())["n_frames"]
    start = 2 * n_old
    src_v, src_a = R.R16 / "base_cameras_vlm.mp4", R.OUT / "r16" / "base_cameras.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(src_v), "-i", str(src_a), "-filter_complex",
                    f"[0:v]fps=30,setsar=1,format=yuv420p[a];[1:v]trim=start_frame={start},setpts=PTS-STARTPTS,fps=30,"
                    "setsar=1,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0[o]", "-map", "[o]", "-c:v", "libx264",
                    "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    str(R.R16 / "base_cameras.mp4")], check=True)
    print("->", R.R16 / "base_cameras.mp4", f"(the atomizer half from frame {start} of {src_a.name})")


def collect_ch2() -> None:
    """Chapter 2's spliced MP4 (the lab's footage cut in) into out/r18/, and its spliced JSON into out/clean/, as
    render_r16.py's `collect` does for out/r16/."""
    import shutil
    shutil.copy2(R.OUT / "mp4" / "alloy_atomize.mp4", R.R16 / "alloy_atomize.mp4")
    shutil.copy2(R.OUT / "alloy_atomize.json", R.OUT / "clean" / "alloy_atomize.json")
    print("alloy_atomize.mp4 and its spliced JSON ->", R.R16, "and out/clean/")


WHAT = {"waste": "the bottle's trip to the hood, the chemical corner behind it, the liner change at the powder point",
        "ch5": "chapter 5: depowdered, cut on the EDM, heat treated, pulled", "ch1": "chapter 1: the charge",
        "ch3": "chapter 3: sieved and printed, now with the lab's own floor props (lab_props.py)",
        "svc_cabling": "cabling", "svc_baycam": "the bay's cameras", "basecams_vlm": "base cameras, the VLM half",
        "workflow": "9:22, powder dosed for the CubXL", "ch4": "chapter 4: the powder checked",
        "ch7": "chapter 7: characterized", "ch6": "chapter 6: sample prep", "upkeep": "maintenance",
        "ch2": "chapter 2: atomized, now with the lab's own floor props"}


def table() -> str:
    """The README's table of this round's renders: length, rate, frames checked, arm and moving-part frames in collision
    (each clip's own audit, out/collisions/<clip>.json), and the mover runs that remain."""
    import json
    rows = ["| Clip | What | Length | Drawn at | Frames checked | Arm frames in collision | Moving-part frames |",
            "| --- | --- | --- | --- | --- | --- | --- |"]
    for n in ORDER + ["ch2"]:
        for rel in R.JOBS[n][4]:
            mp4 = R.R16 / rel
            if not mp4.exists():
                continue
            a = R.OUT / "collisions" / (rel[:-4] + ".json")
            d = json.loads(a.read_text()) if a.exists() else {}
            secs = float(R.subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                           str(mp4)], capture_output=True, text=True).stdout or 0)
            mv = d.get("movers") or {}
            runs = "; ".join(f"{r['frames']}: " + ", ".join(sorted({f"{q['body'].split('/')[0]} into {q['other']}"
                                                                     for q in r['pairs']}))[:120]
                             for r in mv.get("runs", []))
            rows.append(f"| `{Path(rel).stem}` | {WHAT.get(n, '')} | {secs:.1f} s | {d.get('fps', R.fps_of(n))} fps | "
                        f"{d.get('frames_checked', '-')} | {d.get('frames_with_collisions', '-')} | "
                        f"{d.get('frames_with_collisions_all', '-')}{(' (' + runs + ')') if runs else ''} |")
    return "\n".join(rows)


if __name__ == "__main__":
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("list", [])
    if cmd == "table":
        print(table())
        sys.exit()
    if cmd == "basecams":
        basecams()
        sys.exit()
    if cmd == "collect":
        collect_ch2()
        sys.exit()
    if cmd == "queue":
        R.queue(args or ORDER)
    elif cmd == "check":
        R.check(args or ORDER)
    else:
        for n, (argv, env, mem, fps, outs) in R.JOBS.items():
            print(f"{n:16s} {' '.join(argv):32s} {R.fps_of(n):3d} fps {mem:5d} MB {env} -> {outs}")
