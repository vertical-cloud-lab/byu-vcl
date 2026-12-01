"""Round 19 (#303, PR #318): the clips that build a floor of their own, drawn again with the lab's floor props, into
out/r19/ (git-ignored). render_r18.py's job table (itself render_r16.py's) with the folder changed; every clip audits
its own frames as it renders (collide.py's strict rules), the turnaround's crucible and container clips included
(round 15's helper audits, which let them skip it, predate the props on their floor).

Sterling, 2026-12-01 (PR #318): "Add `lab_props` to `atom_base.build` and re-render the turnaround's eight clips,
checking its MiR parks against the props. Do the same for floor cleaning, ICP-MS, the machining cell and the scale-up
wherever the lab's floor is in frame. Each clip must pass its own frame audits as before."

Where the lab's floor is in frame (notes/round19.md):
- the turnaround (atom_base.build): the rePowder on a 9 x 7 m patch of the lab's floor round it, so it takes the props
  in atom_base.LAB_PROPS_BOX (the fire point, its kit board, the gas panel, the O2 post, lockout station B, the
  earplug case, the powder point; the vacuum clip all but the powder point);
- floor cleaning (floor_clean_still.build, which floor_clean_people.py stands on): the rePowder, the sieving cell and
  Shuttle 1 on the lab's floor, so it takes the props from the 680R to the gap between the Shuttles;
- the machining cell: its own 4.4 x 5.5 m patch is the lab's floor where the cell stands (machining.FLOOR), with the
  batch's AirGradient on the cell's guard and the battery pail at its north edge;
- the base cameras' atomizer half is an atom_base scene too, so it is drawn again with them;
- not ICP-MS (no place on the floor yet: safety_other.ICPMS_ON_FLOOR) and not the scale-up ("plain floor here"):
  both are drawn on studio floors of their own, so they keep round 16's frames.

    python3 render_r19.py list | queue JOB ... | check [JOB ...] | table
    python3 render_r19.py basecams      # this round's atomizer half after round 18's VLM half -> out/r19/base_cameras.mp4
    LONGFORM_HD_DIR=r19,r18 LONGFORM_RECOVERED_LIST=r18:f6153c0b LONGFORM_AUDIT_TAG=round19 python3 longform.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import render_r16 as R
import render_r17  # noqa: F401  (its job-table changes: the batch's walk, the services clips' memory)

R.R16 = R.OUT / "r19"
R.COMMON["VIZ3D_HD_DIR"] = "r19"
R.LOGS = R.Path("/tmp/rl19")
# round 19: every clip audits itself (round 15's helper audits of the crucible and container clips are from before
# the lab's props were on their floor)
R.AUDITED.clear()

# the longest first, so the three slots finish together
ORDER = ["atom_bn", "atom_plate", "atom_vacuum", "atom_crucible_in", "atom_crucible_out", "atom_cameras",
         "atom_latch", "atom_container", "floorclean", "basecams_atom", "machining", "finale"]

WHAT = {"atom_cameras": "the melt-chamber and melt-stream cameras", "atom_latch": "the furnace latch",
        "atom_container": "the powder container off, a clean one on", "atom_vacuum": "vacuuming the chamber",
        "atom_plate": "swapping the atomizing plate", "atom_crucible_out": "the crucible out",
        "atom_bn": "cleaning the crucible, recoating it with BN", "atom_crucible_in": "the rebuild",
        "floorclean": "floor cleaning: a visible spill, the person's part", "machining": "the charge-cup cell",
        "basecams_atom": "base cameras, the atomizer half",
        "finale": "the whole lab at speed: its video counter for 28 stream cameras (round 17's counted 26)"}


def basecams() -> None:
    """out/r19/base_cameras.mp4: round 18's VLM half (cut from round 18's video into out/r18/base_cameras.mp4: its
    first 2 x 372 frames at 30 fps, out/clean/base_cameras_vlm.json) and this round's atomizer half
    (out/r19/base_cameras_atomizer.mp4, an atom_base scene with the lab's props)."""
    import json
    import subprocess
    n_vlm = json.loads((R.OUT / "clean" / "base_cameras_vlm.json").read_text())["n_frames"]
    src_v, src_a = R.OUT / "r18" / "base_cameras.mp4", R.R16 / "base_cameras_atomizer.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(src_v), "-i", str(src_a), "-filter_complex",
                    f"[0:v]trim=end_frame={2 * n_vlm},setpts=PTS-STARTPTS,fps=30,setsar=1,format=yuv420p[a];"
                    "[1:v]fps=30,setsar=1,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0[o]", "-map", "[o]", "-c:v",
                    "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    str(R.R16 / "base_cameras.mp4")], check=True)
    print("->", R.R16 / "base_cameras.mp4", f"(round 18's VLM half, frames 0-{2 * n_vlm} of {src_v.name}, then "
          f"{src_a.name})")


def table() -> str:
    """The README's table of this round's renders: length, rate, frames checked, arm and moving-part frames in collision
    (each clip's own audit, out/collisions/<clip>.json), and the mover runs that remain."""
    import json
    rows = ["| Clip | What | Length | Drawn at | Frames checked | Arm frames in collision | Moving-part frames |",
            "| --- | --- | --- | --- | --- | --- | --- |"]
    for n in ORDER:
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
    elif cmd == "basecams":
        basecams()
    elif cmd == "queue":
        R.queue(args or ORDER)
    elif cmd == "check":
        R.check(args or ORDER)
    else:
        for n in ORDER:
            argv, env, mem, fps, outs = R.JOBS[n]
            print(f"{n:18s} {' '.join(argv):32s} {R.fps_of(n):3d} fps {mem:5d} MB {env} -> {outs}")
