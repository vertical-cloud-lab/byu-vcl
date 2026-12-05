"""Build the whole video: render every shot in parallel chunks, join the shots with crossfades, mix the
narration over the music and mux the final MP4.

    python3 make.py render [workers]   # all chunks into /tmp/fsl/clips (finished chunks are skipped)
    python3 make.py join               # one clip per shot, crossfaded join, /tmp/fsl/timeline.json
    python3 make.py audio              # music (music.py) + narration (audio.py mix) -> /tmp/fsl/mix.wav
    python3 make.py mux [out.mp4]      # final MP4, H.264 + AAC
    python3 make.py all

Needs an X display for VTK (Xvfb :99 by default), ffmpeg, and the narration rendered with `python3 audio.py tts`.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = "/tmp/fsl"
CLIPS = f"{WORK}/clips"
SHOTCLIPS = f"{WORK}/shots"
XF = 0.5                     # crossfade between shots, seconds
CHUNK = 150                  # frames per render job
FPS = int(os.environ.get("FSL_FPS", "30"))
SIZE = os.environ.get("FSL_SIZE", "1920x1080")

# Transition into each shot (xfade names). Section breaks dip to black; everything else dissolves.
INTO = {"cfgA": "fadeblack", "cfgB": "fadeblack", "compare": "fadeblack"}

# Music sections, by the shot they start on (music.py takes the times).
MUSIC_CUES = [("title", "intro"), ("system", "build"), ("load", "main"), ("cfgA", "break"), ("cfgA2", "main2"),
              ("compare", "lift"), ("outro", "outro")]


def shots():
    """(name, duration in seconds, frames) for every shot, in order, from film.py."""
    out = subprocess.run([sys.executable, os.path.join(HERE, "film.py"), "list"], capture_output=True, text=True,
                         env=env(), check=True).stdout
    res = []
    for line in out.splitlines():          # "title        5.0s 150 frames"
        p = line.split()
        if len(p) == 4 and p[3] == "frames":
            res.append((p[0], float(p[1][:-1]), int(p[2])))
    return res


def env():
    e = dict(os.environ)
    e.setdefault("DISPLAY", ":99")
    e["FSL_SIZE"] = SIZE
    e["FSL_FPS"] = str(FPS)
    return e


def chunks():
    jobs = []
    for name, _, n in shots():
        for i, f0 in enumerate(range(0, n, CHUNK)):
            jobs.append((name, i, f0, min(n, f0 + CHUNK)))
    return jobs


def nframes(path):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_packets", "-of", "csv=p=0", path], capture_output=True, text=True)
        return int(r.stdout.strip())
    except (ValueError, OSError):
        return -1


def render(workers=4):
    os.makedirs(CLIPS, exist_ok=True)
    jobs = chunks()
    todo = [j for j in jobs if nframes(f"{CLIPS}/{j[0]}_{j[1]:02d}.mp4") != j[3] - j[2]]
    print(f"{len(jobs)} chunks, {len(todo)} to render, {workers} workers", flush=True)
    t0 = time.time()

    def run(job):
        name, i, f0, f1 = job
        out = f"{CLIPS}/{name}_{i:02d}.mp4"
        tmp = out[:-4] + ".part.mp4"
        log = open(f"{CLIPS}/{name}_{i:02d}.log", "w")
        r = subprocess.run([sys.executable, os.path.join(HERE, "film.py"), "render", name, str(f0), str(f1), tmp],
                           env=env(), stdout=log, stderr=subprocess.STDOUT)
        if r.returncode == 0 and nframes(tmp) == f1 - f0:
            os.replace(tmp, out)
            return job, True
        return job, False

    done = 0
    bad = []
    with ThreadPoolExecutor(workers) as ex:
        for fut in as_completed([ex.submit(run, j) for j in todo]):
            job, ok = fut.result()
            done += 1
            if not ok:
                bad.append(job)
            print(f"[{time.time() - t0:6.0f}s] {done}/{len(todo)} {job[0]} {job[2]}-{job[3]} {'ok' if ok else 'FAILED'}",
                  flush=True)
    if bad:
        raise SystemExit(f"failed chunks: {bad}")


def join():
    """Concatenate each shot's chunks, then chain the shots with xfade; write the timeline for the audio."""
    os.makedirs(SHOTCLIPS, exist_ok=True)
    sh = shots()
    by_shot = {}
    for name, i, f0, f1 in chunks():
        by_shot.setdefault(name, []).append(f"{CLIPS}/{name}_{i:02d}.mp4")
    for name, _, n in sh:
        lst = f"{SHOTCLIPS}/{name}.txt"
        with open(lst, "w") as f:
            for p in by_shot[name]:
                f.write(f"file '{p}'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                        f"{SHOTCLIPS}/{name}.mp4"], check=True)
        got = nframes(f"{SHOTCLIPS}/{name}.mp4")
        assert got == n, (name, got, n)
    # shot k starts (begins fading in) at sum(d_i, i<k) - k * XF
    starts, t = {}, 0.0
    for k, (name, d, n) in enumerate(sh):
        starts[name] = round(t, 4)
        t += n / FPS - XF
    total = t + XF
    inputs, graph, prev = [], [], "0:v"
    for k, (name, d, n) in enumerate(sh):
        inputs += ["-i", f"{SHOTCLIPS}/{name}.mp4"]
    for k in range(1, len(sh)):
        name = sh[k][0]
        off = starts[name]
        out = f"v{k}"
        graph.append(f"[{prev}][{k}:v]xfade=transition={INTO.get(name, 'fade')}:duration={XF}:offset={off:.4f}[{out}]")
        prev = out
    graph.append(f"[{prev}]format=yuv420p[vout]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(graph), "-map",
                    "[vout]", "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-tune",
                    "animation", "-pix_fmt", "yuv420p", f"{WORK}/video.mp4"], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                f"{WORK}/video.mp4"], capture_output=True, text=True).stdout)
    timeline = dict(duration=dur, shot_start=starts, music=f"{WORK}/music.wav",
                    cues=[(starts[s], sec) for s, sec in MUSIC_CUES])
    json.dump(timeline, open(f"{WORK}/timeline.json", "w"), indent=1)
    print(f"video {dur:.2f} s (expected {total:.2f}); shot starts: {starts}")


def audio():
    tl = json.load(open(f"{WORK}/timeline.json"))
    cues = ",".join(f"{t:.2f}:{sec}" for t, sec in tl["cues"])
    subprocess.run([sys.executable, os.path.join(HERE, "music.py"), "--duration", f"{tl['duration']:.3f}",
                    "--sections", cues, "--out", tl["music"]], check=True)
    subprocess.run([sys.executable, os.path.join(HERE, "audio.py"), "mix", f"{WORK}/timeline.json"], check=True)


def loudness(path):
    """Integrated loudness (LUFS) and true peak (dBTP), from ffmpeg's loudnorm analysis."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                        "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    j = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    return float(j["input_i"]), float(j["input_tp"])


def mux(out=f"{WORK}/fixed_shelf_lab.mp4", target=-16.0):
    """Bring the mix to about -16 LUFS (a peak limiter catches the voice's transients), then mux with the video."""
    i, tp = loudness(f"{WORK}/mix.wav")
    gain = target - i
    af = f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=0"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{WORK}/video.mp4", "-i", f"{WORK}/mix.wav",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
    i2, tp2 = loudness(out)
    print(f"wrote {out}: mix {i:.1f} LUFS -> {i2:.1f} LUFS, true peak {tp2:.1f} dBTP")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd == "render":
        render(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
    elif cmd == "join":
        join()
    elif cmd == "audio":
        audio()
    elif cmd == "mux":
        mux(*sys.argv[2:3])
    elif cmd == "all":
        render()
        join()
        audio()
        mux()
