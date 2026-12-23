# GitHub's "Why open source?" Demo Days stream (2021), fetched through a lab Pi and processed

Sterling asked, on [PR 386](https://github.com/vertical-cloud-lab/byu-vcl/pull/386), for
<https://www.youtube.com/watch?v=3WKcYYatWO4> to be downloaded and processed using one of the lab's Pis, with a
report of the findings. **Start with [`FINDINGS.md`](FINDINGS.md).**

| | |
| --- | --- |
| Video | *Why open source? Why would a company want to open source? Why would you? #DemoDays*, GitHub's channel |
| Published | 2021-04-16 (a live stream, posted afterwards), 1 h 13 min 59 s, 9 chapters, English. No human-made captions, only YouTube's automatic ones |
| People | AJ, a GitHub product manager, hosts the opening. Andrea Griffiths (GitHub) interviews Eddie Jaoude, an open-source consultant and community founder (EddieHub). Viewers' comments and questions are shown on screen |
| Reach when fetched | 3,517 views, 94 likes, 15 comments (2026-12-23) |

## How it was fetched

YouTube refuses player requests from GitHub's runners ("Sign in to confirm you're not a bot"), though the watch page
loads. [`scripts/fetch_via_pi.sh`](scripts/fetch_via_pi.sh) opens an SSH SOCKS tunnel over Tailscale to a lab Pi and
sends yt-dlp through it, so YouTube sees BYU's network (AS6510) instead of Microsoft's (AS8075).

- **Which Pi.** On 2026-12-23 the only lab Pi online was the atomizer-room Zero 2 W (picam-ot2), which carries a live
  stream. The CubXL Pi and the Pi behind `OT2_STREAM_CAM_HOSTNAME` had been offline since about 09:00 UTC.
- **What the Pi did.** It relayed traffic and nothing else. Nothing was installed or written on it.
- **Care taken.** A read-only check came first (load 1.7 on 4 cores, 156 MB free, stream and watchdog active,
  Wi-Fi −56 dBm). Downloads ran one at a time, capped at 1 MiB/s: 265 MB in 5 min 18 s. Afterwards the stream's
  upload was steady at about 172 KiB/s, and `device.service` had never restarted
  ([`data/pi_health.csv`](data/pi_health.csv)). The tunnel was closed at the end.
- **Note on the docs.** [`docs/stream-cams.md`](../../../../docs/stream-cams.md) says the Zero 2 W sits behind
  `OT2_STREAM_CAM_HOSTNAME`. That variable now names a different device, a Pi 5 by its name, which joined the
  tailnet on 2026-12-11. No variable names the Zero 2 W any more, so the doc (and CLAUDE.md, which says the same)
  needs updating by whoever set up the new Pi.

## How it was processed (all on the runner)

| Step | Script | Result |
| --- | --- | --- |
| Metadata, comments | [`trim_metadata.py`](scripts/trim_metadata.py) | [`data/metadata.json`](data/metadata.json): public fields only. The full yt-dlp JSON stays out: its media links are signed for the Pi's network address |
| Automatic captions | [`json3_to_segments.py`](scripts/json3_to_segments.py) | 2,471 caption lines, 15,077 words |
| Transcript | [`transcribe.py`](scripts/transcribe.py) | faster-whisper `small.en` with punctuation. It agrees with YouTube's captions word for word except for the rate in [`data/transcript_check.json`](data/transcript_check.json) |
| Stills | [`frames.py`](scripts/frames.py) `extract`, `layout` | 4,435 stills, one a second. One two-camera layout from 03:40 to 73:31, with no slides or screen shares |
| On-screen text | [`frames.py`](scripts/frames.py) `banners` | 14 viewer comments and questions read by OCR (tesseract 5.5) and checked by eye: [`data/banners.csv`](data/banners.csv). Viewers' names and photos are left out |
| Themes | [`analyze.py`](scripts/analyze.py) | Minute-by-minute word-list counts ([`data/themes_by_minute.csv`](data/themes_by_minute.csv), [`data/themes_summary.csv`](data/themes_summary.csv)) and the chapters ([`data/chapters.csv`](data/chapters.csv)) |
| Figure | [`figures.py`](scripts/figures.py) | [`figures/themes.png`](figures/themes.png); [`figures/contact_sheet.jpg`](figures/contact_sheet.jpg) is six stills |

[`data/fetch_log.json`](data/fetch_log.json) records every download with its time, size and sha256, and the tool versions.

## What is not committed, and why

The video, the audio, YouTube's captions and the full transcript are GitHub's work, and the media alone are 265 MB.
[`FINDINGS.md`](FINDINGS.md) quotes only short passages, with times. To rebuild everything, run `fetch_via_pi.sh`
from a session on the tailnet, then the scripts in the order of the table above. The checksums in `fetch_log.json`
show whether a new download matches this one; YouTube can re-encode a video, so a mismatch isn't necessarily an error.

## Reproducing

```bash
export PIP_TIMEOUT=600 PIP_RETRIES=2
pip install "yt-dlp[default]==2026.12.12" faster-whisper==1.2.1 jiwer pillow matplotlib pandas
sudo apt-get install -y ffmpeg tesseract-ocr        # node >= 20 is also needed, for yt-dlp's challenge solver
PI_USER=... PI_HOST=... OUT=/tmp/yt_dl bash scripts/fetch_via_pi.sh
python -I scripts/json3_to_segments.py /tmp/yt_dl/3WKcYYatWO4.en-orig.json3 /tmp/yt_work/yt_autocaptions.json
ffmpeg -i /tmp/yt_dl/3WKcYYatWO4.f250.webm -ac 1 -ar 16000 /tmp/yt_work/audio16k.wav
python scripts/transcribe.py /tmp/yt_work/audio16k.wav /tmp/yt_work/whisper_small_en.jsonl small.en
python scripts/frames.py extract /tmp/yt_dl/3WKcYYatWO4.f247.webm /tmp/yt_work/frames
python scripts/frames.py banners /tmp/yt_work/frames /tmp/yt_work/banners.json
python scripts/analyze.py /tmp/yt_work/whisper_small_en.jsonl /tmp/yt_work/yt_autocaptions.json data/metadata.json data
python scripts/figures.py
```
