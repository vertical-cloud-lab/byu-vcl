"""Synthesize the narration in lines.json with Kokoro (local; CPU is fast enough) and check it.

    python narration/synth.py [clip ...] [--voice am_michael] [--speed 1.08] [--asr]

Needs `kokoro` and `soundfile` (and `faster-whisper` for --asr) in the running Python.
Writes narration/cache/<clip>/<i>.wav (24 kHz mono, gitignored) and
narration/cache/<clip>/timing.json. Then, for each line, it checks that the speech ends at
least 0.3 s before the next line, before the end card (end cards stay silent) and before the
clip ends; any overrun is printed and the script exits 1.

--asr transcribes every line back with faster-whisper (small.en) and prints the lines whose
transcript differs from the text, which catches mispronounced names and acronyms.
"""
import argparse, json, re, sys
from pathlib import Path

import numpy as np
import soundfile as sf

R = Path(__file__).resolve().parent
SR = 24000
ap = argparse.ArgumentParser()
ap.add_argument("clips", nargs="*")
ap.add_argument("--voice", default="am_michael")
ap.add_argument("--speed", type=float, default=1.08)
ap.add_argument("--asr", action="store_true")
a = ap.parse_args()

lines = json.loads((R / "lines.json").read_text(encoding="utf-8"))
cues = json.loads((R / "cues.json").read_text(encoding="utf-8"))
clips = a.clips or [k for k in lines if not k.startswith("_")]

from kokoro import KPipeline  # noqa: E402

pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
asr = None
if a.asr:
    from faster_whisper import WhisperModel

    asr = WhisperModel("small.en", device="cpu", compute_type="int8")


def norm(s):
    s = s.lower().replace("-", " ")
    return re.sub(r"[^a-z0-9' ]+", "", s).split()


bad = 0
for clip in clips:
    if clip not in cues:
        sys.exit(f"{clip}: no cues; run `python cues.py {clip}` first (after every change to the scene's timing)")
    c = cues[clip]
    end = min([q["t0"] for q in c["cues"] if q["kind"] == "end"] + [c["duration"]])
    out = R / "cache" / clip
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.wav"):
        f.unlink()
    timing = []
    L = lines[clip]
    for i, ln in enumerate(L):
        text = ln.get("say", ln["text"])
        audio = np.concatenate([r.audio.numpy() for r in pipe(text, voice=a.voice, speed=a.speed)])
        # trim leading/trailing near-silence so 'at' is when the voice starts
        nz = np.flatnonzero(np.abs(audio) > 0.01)
        audio = audio[max(nz[0] - 240, 0): nz[-1] + 1200] if nz.size else audio
        f = out / f"{i:02d}.wav"
        sf.write(f, audio, SR)
        dur = len(audio) / SR
        stop = ln["at"] + dur
        limit = min(L[i + 1]["at"] - 0.3 if i + 1 < len(L) else end, end)
        flag = "" if stop <= limit else f"  OVERRUN by {stop - limit:.2f} s"
        bad += bool(flag)
        heard = ""
        if asr:
            a16 = np.interp(np.arange(0, len(audio), 1.5), np.arange(len(audio)), audio).astype(np.float32)
            segs, _ = asr.transcribe(a16, language="en", beam_size=5)
            heard = " ".join(s.text.strip() for s in segs)
            if norm(heard) != norm(ln["text"]):
                flag += f"\n      heard: {heard}"
        timing.append({"i": i, "at": ln["at"], "dur": round(dur, 3), "text": ln["text"], "heard": heard})
        print(f"{clip:18s} {i}  {ln['at']:6.2f} -> {stop:6.2f} (room to {limit:6.2f}){flag}")
    (out / "timing.json").write_text(json.dumps({"voice": a.voice, "speed": a.speed, "lines": timing}, indent=1), encoding="utf-8")
sys.exit(1 if bad else 0)
