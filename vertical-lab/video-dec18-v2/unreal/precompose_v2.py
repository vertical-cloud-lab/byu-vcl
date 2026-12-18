"""Composite the Unreal parts that have arrived, so that the final compose_final_v2.py run finds their frames cached
and only has to encode. Never composites a fallback frame. Usage: python3 precompose_v2.py [parts_dir] [work_dir]"""
import sys, time
from pathlib import Path
from multiprocessing import Pool
U = Path(__file__).resolve().parent
sys.path.insert(0, str(U)); sys.path.insert(0, str(U.parent))
import compose_final_v2 as CF
def main():
    parts = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/v2u/parts")
    work = Path(sys.argv[2] if len(sys.argv) > 2 else "/tmp/v2u/compose")
    lab, fb, frames = work / "lab", work / "fb", work / "frames"
    for d in (lab, frames):
        d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    todo = []
    for tag, (r0, r1) in CF.PARTS.items():
        p = parts / f"v2{tag}.mp4"
        if not p.exists():
            continue
        if not (lab / f"lab_{CF.F0 + r0:05d}.png").exists():
            CF.extract(p, lab, CF.F0 + r0, "lab", count=r1 - r0)
        got = [n for n in range(CF.F0 + r0, CF.F0 + r1) if (lab / f"lab_{n:05d}.png").exists()]
        if len(got) != r1 - r0:
            print(f"{tag}: {len(got)} of {r1 - r0} frames", flush=True)
        todo += [n for n in got if not (frames / f"f_{n:05d}.jpg").exists()]
    print(f"{len(todo)} lab frames to composite ({time.time() - t0:.0f} s for extraction)", flush=True)
    with Pool(4) as pool:
        res = pool.map(CF._one, [(n, str(lab), str(fb), str(frames)) for n in todo], chunksize=8)
    src = {}
    for n, s in res:
        src[s] = src.get(s, 0) + 1
    print(f"done in {time.time() - t0:.0f} s: {src}", flush=True)
    assert "fallback" not in src, "a fallback frame was composited"


if __name__ == "__main__":
    main()
