"""Mix the narration (narration/cache from synth.py) and any tile audio into out/<clip>.mp4.

    python narration/mix.py [clip ...]        # default: every clip in lines.json

Each Kokoro line goes in at its 'at' time; each tile audio cue in narration/cues.json (from
cues.py) brings in its source's sound from..to, high- and low-passed, at the time that keeps it
in sync with the frames. Every element is set to the same loudness (EBU R128, -16 LUFS for the
voice, -17 for the room recordings, which carry their own noise), then a limiter keeps peaks
under -1.5 dBFS. The video stream is copied as is and any old audio is replaced, so the script
can be re-run after a re-render or a new synth. It warns when the voice overlaps a tile's sound.
Needs only ffmpeg on PATH.
"""
import json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
VOICE_LUFS, ROOM_LUFS = -16.0, -17.0
ROOM_CHAIN = "highpass=f=110,lowpass=f=7500"
FADE_IN, FADE_OUT = 0.15, 0.35


def loudness(args, chain):
    """Integrated loudness (LUFS) of one ffmpeg input after the filter chain."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args, "-af", f"{chain + ',' if chain else ''}ebur128=framelog=quiet", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1]) if m else None


def duration(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return float(r.stdout.strip())


if not (HERE / "cues.json").exists():
    sys.exit("no narration/cues.json: run `python cues.py` first")
lines = json.loads((HERE / "lines.json").read_text(encoding="utf-8")) if (HERE / "lines.json").exists() else {}
cues = json.loads((HERE / "cues.json").read_text(encoding="utf-8"))
# --no-voice: only the tiles' own sound (for a slide deck, where the speaker talks); --dir D: mix into D/<clip>.mp4 instead of out/
NO_VOICE = "--no-voice" in sys.argv
OUTDIR = Path(sys.argv[sys.argv.index("--dir") + 1]) if "--dir" in sys.argv else ROOT / "out"
argv = [a for i, a in enumerate(sys.argv[1:], start=1) if a not in ("--no-voice", "--dir") and sys.argv[i - 1] != "--dir"]
clips = argv or [k for k in (cues if NO_VOICE else lines) if not k.startswith("_")]
for clip in clips:
    video = OUTDIR / f"{clip}.mp4"
    dur = duration(video)
    els = []  # (input args, filter chain, target LUFS, start s, end s, label)
    timing = [] if NO_VOICE else json.loads((HERE / "cache" / clip / "timing.json").read_text(encoding="utf-8"))["lines"]
    for ln in timing:
        f = HERE / "cache" / clip / f"{ln['i']:02d}.wav"
        els.append((["-i", str(f)], "", VOICE_LUFS, ln["at"], ln["at"] + ln["dur"], f"voice {ln['i']}"))
    for c in cues[clip]["cues"]:
        if c["kind"] != "audio":
            continue
        span = c["to"] - c["from"]
        chain = f"{ROOM_CHAIN},afade=t=in:d={FADE_IN},afade=t=out:st={span - FADE_OUT:.3f}:d={FADE_OUT}"
        els.append((["-ss", f"{c['from']:.3f}", "-t", f"{span:.3f}", "-i", str(ROOT / c["src"])], chain, ROOM_LUFS + c.get("gain", 0), c["t0"], c["t0"] + span, f"tile {Path(c['src']).stem}"))
    if not els:
        print(f"{clip}: no voice lines and no tile audio, nothing to mix")
        continue
    voice = [e for e in els if e[5].startswith("voice")]
    for e in els:
        if e[5].startswith("tile"):
            for v in voice:
                if v[3] < e[4] and e[3] < v[4]:
                    print(f"  WARNING {clip}: {v[5]} ({v[3]:.2f}-{v[4]:.2f}) overlaps {e[5]} ({e[3]:.2f}-{e[4]:.2f})")
        if e[4] > dur:
            print(f"  WARNING {clip}: {e[5]} runs past the end ({e[4]:.2f} > {dur:.2f})")

    args, parts = ["-i", str(video)], []
    for k, (inp, chain, target, t0, t1, lab) in enumerate(els, start=1):
        meas = loudness(inp, chain)
        gain = 0.0 if meas is None or meas < -70 else target - meas
        args += inp
        ms = max(int(round(t0 * 1000)), 0)
        pre = f"{chain}," if chain else ""
        parts.append(f"[{k}:a]{pre}aresample=48000,volume={gain:.2f}dB,adelay={ms}:all=1,aformat=channel_layouts=stereo[a{k}]")
    mixin = "".join(f"[a{k}]" for k in range(1, len(els) + 1))
    graph = ";".join(parts) + f";{mixin}amix=inputs={len(els)}:normalize=0:dropout_transition=0,apad,atrim=0:{dur:.3f},alimiter=limit=0.84:level=disabled[aout]"
    tmp = video.with_suffix(".tmp.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", graph, "-map", "0:v", "-map", "[aout]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(video)
    print(f"{clip}: {len(voice)} voice lines + {len(els) - len(voice)} tile clips, {loudness(['-i', str(video)], '')} LUFS overall, {dur:.1f} s")
