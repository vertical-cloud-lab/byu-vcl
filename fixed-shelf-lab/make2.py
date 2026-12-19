"""Build the second film (issue 505, 2026-12-05): cut the recap from the first film's shots (now with PR #318's real
models), add the safety scenes (film2.py) and the benchmark charts (charts.py), narrate, score and mux.

    python3 make2.py render [workers]   # every segment in chunks into /tmp/fsl2/clips (finished chunks are skipped)
    python3 make2.py join               # one clip per segment, crossfaded, /tmp/fsl2/timeline.json
    python3 make2.py audio              # narration2.json spoken (audio.py tts), music, the mix
    python3 make2.py mux [out.mp4]
    python3 make2.py all [workers]

Same plumbing as make.py, with an edit list: each segment is a shot (or a chart) and the part of it to use.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("FSL_TMP", "/tmp/fsl2")
CLIPS = f"{WORK}/clips"
SEGS = f"{WORK}/segs"
XF = 0.5
CHUNK = 150
FPS = int(os.environ.get("FSL_FPS", "30"))
SIZE = os.environ.get("FSL_SIZE", "1920x1080")

# (segment id, kind, shot or chart, in, out): kind "3d" renders film2.BY_NAME[shot] from `in` to `out` seconds,
# kind "chart" renders charts.py's chart (its own length; in/out ignored)
EDIT = [
    ("title2", "3d", "title2", 0.0, 6.0),
    ("r_system", "3d", "system", 0.0, 10.5),
    ("r_load", "3d", "load", 1.0, 9.0),
    ("r_deliver", "3d", "deliver", 6.0, 17.0),
    ("r_tech", "3d", "tech", 9.0, 19.5),
    ("r_amm", "3d", "amm", 3.0, 11.0),
    ("r_transfer", "3d", "transfer", 2.5, 12.5),
    ("s_height", "3d", "s_height", 0.0, 30.0),
    ("s_powder", "3d", "s_powder", 0.0, 26.0),
    ("s_robots", "3d", "s_robots", 0.0, 18.0),
    ("s_retrieve", "3d", "s_retrieve", 0.0, 14.4),
    ("s_floor", "3d", "s_floor", 0.0, 12.0),
    ("c_price", "chart", "price", 0.0, 0.0),
    ("c_install", "chart", "install", 0.0, 0.0),
    ("c_campaign", "chart", "campaign", 0.0, 0.0),
    ("versus", "3d", "versus", 0.0, 16.0),
    ("c_verdict", "chart", "verdict", 0.0, 0.0),
    ("outro2", "3d", "outro2", 0.0, 7.0),
]
INTO = {"s_height": "fadeblack", "c_price": "fadeblack", "versus": "fadeblack"}
MUSIC_CUES = [("title2", "intro"), ("r_system", "build"), ("s_height", "break"), ("s_retrieve", "main2"),
              ("c_price", "main"), ("versus", "lift"), ("outro2", "outro")]


def env():
    e = dict(os.environ)
    e.setdefault("DISPLAY", ":99")
    e["FSL_SIZE"] = SIZE
    e["FSL_FPS"] = str(FPS)
    e["FSL_TMP"] = WORK
    return e


def chart_frames(name):
    out = subprocess.run([sys.executable, os.path.join(HERE, "charts.py"), "frames", name], capture_output=True,
                         text=True, env=env(), check=True).stdout
    return int(out.split()[-1])


ONLY = set(filter(None, os.environ.get("FSL_ONLY", "").split(",")))     # render just these segments


def segments():
    """[(id, kind, shot, t_in, frames)]"""
    res = []
    for sid, kind, shot, a, b in EDIT:
        if ONLY and sid not in ONLY:
            continue
        n = chart_frames(shot) if kind == "chart" else int(round((b - a) * FPS))
        res.append((sid, kind, shot, a, n))
    return res


def chunks():
    jobs = []
    for sid, kind, shot, a, n in segments():
        if kind == "chart":
            jobs.append((sid, kind, shot, a, 0, n, 0))
            continue
        for i, f0 in enumerate(range(0, n, CHUNK)):
            jobs.append((sid, kind, shot, a, f0, min(n, f0 + CHUNK), i))
    return jobs


def nframes(path):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_packets", "-of", "csv=p=0", path], capture_output=True, text=True)
        return int(r.stdout.strip())
    except (ValueError, OSError):
        return -1


def render(workers=3):
    os.makedirs(CLIPS, exist_ok=True)
    jobs = chunks()
    todo = [j for j in jobs if nframes(f"{CLIPS}/{j[0]}_{j[6]:02d}.mp4") != j[5] - j[4]]
    print(f"{len(jobs)} chunks, {len(todo)} to render, {workers} workers", flush=True)
    t0 = time.time()

    def run(job):
        sid, kind, shot, a, f0, f1, i = job
        out = f"{CLIPS}/{sid}_{i:02d}.mp4"
        tmp = out[:-4] + ".part.mp4"
        log = open(f"{CLIPS}/{sid}_{i:02d}.log", "w")
        if kind == "chart":
            cmd = [sys.executable, os.path.join(HERE, "charts.py"), "render", shot, tmp]
        else:
            cmd = [sys.executable, os.path.join(HERE, "film2.py"), "render", shot, str(f0), str(f1), tmp, str(a)]
        r = subprocess.run(cmd, env=env(), stdout=log, stderr=subprocess.STDOUT)
        if r.returncode == 0 and nframes(tmp) == f1 - f0:
            os.replace(tmp, out)
            return job, True
        return job, False

    bad, done = [], 0
    with ThreadPoolExecutor(workers) as ex:
        for fut in as_completed([ex.submit(run, j) for j in todo]):
            job, ok = fut.result()
            done += 1
            if not ok:
                bad.append(job)
            print(f"[{time.time() - t0:6.0f}s] {done}/{len(todo)} {job[0]} {job[4]}-{job[5]} {'ok' if ok else 'FAILED'}",
                  flush=True)
    if bad:
        raise SystemExit(f"failed chunks: {bad}")


def join():
    os.makedirs(SEGS, exist_ok=True)
    sg = segments()
    by = {}
    for j in chunks():
        by.setdefault(j[0], []).append(f"{CLIPS}/{j[0]}_{j[6]:02d}.mp4")
    for sid, kind, shot, a, n in sg:
        lst = f"{SEGS}/{sid}.txt"
        with open(lst, "w") as f:
            for p in by[sid]:
                f.write(f"file '{p}'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                        f"{SEGS}/{sid}.mp4"], check=True)
        got = nframes(f"{SEGS}/{sid}.mp4")
        assert got == n, (sid, got, n)
    starts, t = {}, 0.0
    for sid, kind, shot, a, n in sg:
        starts[sid] = round(t, 4)
        t += n / FPS - XF
    inputs, graph, prev = [], [], "0:v"
    for sid, *_ in sg:
        inputs += ["-i", f"{SEGS}/{sid}.mp4"]
    for k in range(1, len(sg)):
        sid = sg[k][0]
        graph.append(f"[{prev}][{k}:v]xfade=transition={INTO.get(sid, 'fade')}:duration={XF}:offset={starts[sid]:.4f}"
                     f"[v{k}]")
        prev = f"v{k}"
    graph.append(f"[{prev}]format=yuv420p[vout]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(graph), "-map",
                    "[vout]", "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-tune",
                    "animation", "-pix_fmt", "yuv420p", f"{WORK}/video.mp4"], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                f"{WORK}/video.mp4"], capture_output=True, text=True).stdout)
    tl = dict(duration=dur, shot_start=starts, music=f"{WORK}/music.wav",
              cues=[(starts[s], sec) for s, sec in MUSIC_CUES])
    json.dump(tl, open(f"{WORK}/timeline.json", "w"), indent=1)
    print(f"video {dur:.2f} s; segment starts: {starts}")


def seg_starts():
    starts, t, ends = {}, 0.0, {}
    for sid, kind, shot, a, n in segments():
        starts[sid] = round(t, 4)
        ends[sid] = round(t + n / FPS - XF, 4)
        t += n / FPS - XF
    return starts, ends


def check():
    """Speak the narration (cached) and list every line's place: overlaps and lines that run past their segment."""
    e = env()
    e["FSL_NARRATION"] = os.path.join(HERE, "narration2.json")
    subprocess.run([sys.executable, os.path.join(HERE, "audio.py"), "tts"], check=True, env=e)
    starts, ends = seg_starts()
    lines = json.load(open(f"{WORK}/durations.json"))
    placed = sorted((starts[ln["shot"]] + ln["at"], starts[ln["shot"]] + ln["at"] + ln["dur"], ln) for ln in lines)
    bad = 0
    for i, (a, b, ln) in enumerate(placed):
        nxt = placed[i + 1][0] if i + 1 < len(placed) else 1e9
        flags = []
        if b + 0.15 > nxt:
            flags.append(f"OVERLAPS next by {b + 0.15 - nxt:.2f}s")
        if b > ends[ln["shot"]] + 0.6:
            flags.append(f"runs {b - ends[ln['shot']]:.2f}s past {ln['shot']}")
        bad += bool(flags)
        print(f"{a:7.2f}-{b:7.2f} {ln['shot']:11s} {ln['dur']:5.2f}s {' '.join(flags):28s} {ln['text'][:60]}")
    print(f"{bad} problem lines")
    return bad


def audio():
    e = env()
    e["FSL_NARRATION"] = os.path.join(HERE, "narration2.json")
    subprocess.run([sys.executable, os.path.join(HERE, "audio.py"), "tts"], check=True, env=e)
    tl = json.load(open(f"{WORK}/timeline.json"))
    cues = ",".join(f"{t:.2f}:{sec}" for t, sec in tl["cues"])
    subprocess.run([sys.executable, os.path.join(HERE, "music.py"), "--duration", f"{tl['duration']:.3f}",
                    "--sections", cues, "--out", tl["music"]], check=True, env=e)
    subprocess.run([sys.executable, os.path.join(HERE, "audio.py"), "mix", f"{WORK}/timeline.json"], check=True,
                   env=e)


def mux(out=None):
    sys.path.insert(0, HERE)
    import make
    out = out or f"{WORK}/fixed_shelf_lab_2.mp4"
    i, tp = make.loudness(f"{WORK}/mix.wav")
    af = f"volume={-16.0 - i:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=0"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{WORK}/video.mp4", "-i", f"{WORK}/mix.wav",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
    i2, tp2 = make.loudness(out)
    print(f"{out}: {i2:.1f} LUFS, {tp2:.1f} dBTP")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "render":
        render(int(sys.argv[2]) if len(sys.argv) > 2 else 3)
    elif cmd == "join":
        join()
    elif cmd == "audio":
        audio()
    elif cmd == "mux":
        mux(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == "all":
        render(int(sys.argv[2]) if len(sys.argv) > 2 else 3)
        join()
        audio()
        mux()
    elif cmd == "check":
        check()
    elif cmd == "list":
        tot = 0.0
        for sid, kind, shot, a, n in segments():
            print(f"{sid:12s} {kind:5s} {shot:10s} {a:5.1f}s +{n / FPS:5.1f}s")
            tot += n / FPS - XF
        print(f"total {tot + XF:.1f} s")
