"""Transcribe each short's audio with faster-whisper, keeping word times.
usage: transcribe.py MODEL OUTDIR AUDIO...   (writes <id>.json and <id>.txt)"""
import json, os, subprocess, sys, time
import numpy as np
from faster_whisper import WhisperModel

PROMPT = ("Sterling walks through the electrical setup of CB154, the powder room: panel 1PA, panel 1LA, "
          "breakers, a two-pole breaker, 20 amp, 30 amp, 40 amp, a 60 amp disconnect, a fused disconnect, "
          "the transformer, 30 kVA, 45 kVA, 480 volts, 400Y/231 volts, 208 volts, 120 volts, receptacles, "
          "a duplex outlet, NEMA 5-20, L6-30, IEC 60309, Schuko, conduit, a junction box, the atomizer "
          "(Amazemet rePowder), the heat exchanger, the induction module, chilled water, argon, the enclosure, "
          "the dehumidifier, the Nilfisk vacuum, the PiPER arm, the CubXL, the OT-2, the Bambu H2D.")

model_name, outdir, *files = sys.argv[1:]
os.makedirs(outdir, exist_ok=True)
model = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "4")))
for f in files:
    vid = os.path.basename(f).split(".")[0]
    t0 = time.time()
    pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"])
    audio = np.frombuffer(pcm, np.float32)
    segs, info = model.transcribe(audio, language="en", beam_size=5, word_timestamps=True,
                                  initial_prompt=PROMPT, vad_filter=True,
                                  vad_parameters=dict(min_silence_duration_ms=700),
                                  condition_on_previous_text=True)
    out = []
    for s in segs:
        out.append(dict(start=round(s.start, 2), end=round(s.end, 2), text=s.text.strip(),
                        avg_logprob=round(s.avg_logprob, 3), no_speech_prob=round(s.no_speech_prob, 3),
                        words=[dict(start=round(w.start, 2), end=round(w.end, 2), word=w.word, p=round(w.probability, 3))
                               for w in (s.words or [])]))
    json.dump(dict(video=vid, model=model_name, duration=info.duration, language=info.language,
                   segments=out), open(os.path.join(outdir, vid + ".json"), "w"), indent=1)
    with open(os.path.join(outdir, vid + ".txt"), "w") as fh:
        for s in out:
            m, sec = divmod(s["start"], 60)
            fh.write("[%d:%05.2f] %s\n" % (m, sec, s["text"]))
    print("%s: %.0f s audio in %.0f s, %d segments" % (vid, info.duration, time.time() - t0, len(out)), flush=True)
