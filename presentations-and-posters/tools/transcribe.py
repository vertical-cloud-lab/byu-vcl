#!/usr/bin/env python3
"""Transcribe one audio/video file with faster-whisper; write segments + word timings as JSON.

    python transcribe.py VIDEO_ID AUDIO OUT.json [--model large-v3-turbo] [--batched] [--prompt "names, terms"]

Audio is decoded with ffmpeg rather than PyAV (faster-whisper's own decoder broke with PyAV 16:
"open() got an unexpected keyword argument 'metadata_errors'"). On a 4-vCPU GitHub runner,
large-v3-turbo int8 ran at ~2x real time sequentially; --batched (batch 8) is faster for long talks.
"""
import argparse, json, subprocess, time
import numpy as np
from faster_whisper import WhisperModel, BatchedInferencePipeline

ap = argparse.ArgumentParser()
ap.add_argument("video_id"); ap.add_argument("audio"); ap.add_argument("out")
ap.add_argument("--model", default="large-v3-turbo")
ap.add_argument("--batched", action="store_true")
ap.add_argument("--prompt", default=None, help="names and terms to bias spelling (initial_prompt)")
a = ap.parse_args()

model = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=4)
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", a.audio, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, dtype=np.float32)
kw = dict(language="en", beam_size=5, word_timestamps=True, initial_prompt=a.prompt)
t0 = time.time()
if a.batched:
    segs, info = BatchedInferencePipeline(model=model).transcribe(audio, batch_size=8, **kw)
else:
    segs, info = model.transcribe(audio, vad_filter=True, **kw)
out = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
        "avg_logprob": round(s.avg_logprob, 3), "no_speech_prob": round(s.no_speech_prob, 3),
        "words": [[round(w.start, 2), round(w.end, 2), w.word] for w in (s.words or [])]} for s in segs]
json.dump({"video_id": a.video_id, "model": a.model + (" (batched)" if a.batched else ""),
           "duration": info.duration, "segments": out}, open(a.out, "w"), indent=1)
print("done: %.0f s of audio in %.0f s" % (info.duration, time.time() - t0))
