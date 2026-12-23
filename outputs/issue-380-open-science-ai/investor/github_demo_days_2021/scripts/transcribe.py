"""Transcribe the talk with faster-whisper, one JSON line per segment (with word timings).

  ffmpeg -i 3WKcYYatWO4.f250.webm -ac 1 -ar 16000 audio16k.wav
  python transcribe.py audio16k.wav whisper_small_en.jsonl small.en

The audio is read with the wave module and passed as an array: faster-whisper 1.2.1 passes a
`metadata_errors` argument that the installed PyAV (av 16) no longer accepts. On the runner's 4 CPUs,
small.en (int8, beam 5, VAD) ran at about 0.2-0.35x real time; distil-large-v3 was slower and dropped
punctuation on a 2-minute test, so small.en was used.
"""
import json, sys, time, wave
import numpy as np
from faster_whisper import WhisperModel

wav, out, model_name = sys.argv[1], sys.argv[2], sys.argv[3]
with wave.open(wav, "rb") as w:
    assert w.getframerate() == 16000 and w.getnchannels() == 1 and w.getsampwidth() == 2
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
m = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=4)
t0 = time.time()
segs, info = m.transcribe(x, language="en", beam_size=5, vad_filter=True, word_timestamps=True,
                          condition_on_previous_text=True)
with open(out, "w") as f:
    for s in segs:
        f.write(json.dumps({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                            "avg_logprob": round(s.avg_logprob, 3), "no_speech_prob": round(s.no_speech_prob, 3),
                            "words": [[round(wd.start, 2), round(wd.end, 2), wd.word, round(wd.probability, 3)]
                                      for wd in (s.words or [])]}) + "\n")
        f.flush()
print(json.dumps({"model": model_name, "seconds": round(time.time() - t0, 1), "audio_s": len(x) / 16000}))
