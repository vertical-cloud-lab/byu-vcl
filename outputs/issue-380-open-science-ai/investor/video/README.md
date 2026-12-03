# The investor's view, narrated (issue #380, round 2)

Sterling asked for *"animated visualization (GIF) and a narrated YouTube video upload"* of this round, and then for a
plainer version: the main points in plain terms, with what each means for someone rather than only the data. This
folder holds the video, the GIF and the code that builds them.

- **Video:** [Open science from an investor's chair, in plain terms: what 17 tests found](https://www.youtube.com/watch?v=w4BNGMO1uYg), 10 min 30 s, 1080p, on the lab's YouTube channel. It's public, which is the lab's
  default for uploads ([`youtube/README.md`](../../../../youtube/README.md)).
- **GIF:** [`investor_view.gif`](investor_view.gif), 194 s, silent, 960×540, 1.5 MB. It shows the six
  charts with the most to say, sped up, without narration.
- **The first version is still up.** An earlier, more technical cut (8 min 47 s, [k0ORcxc9wG8](https://www.youtube.com/watch?v=k0ORcxc9wG8))
  reads out more numbers and includes material since removed from the memo. The lab's upload token can't delete or hide a video, so it stays
  public until someone removes it in YouTube Studio or asks `@claude-youtube`, which holds the full token. Its
  upload record is [`youtube_v1.json`](youtube_v1.json).

![Silent highlights of the investor's view](investor_view.gif)

The [memo](../INVESTOR_MEMO.md) is the reference. The video says less and rounds more, so check a number there or
in the part's findings before you quote it.

## What it says

Twelve scenes, read by a synthetic voice over charts drawn from the same data files as the memo. Each finding is
followed by what it means for someone: a lab that shares its work, a would-be founder, an investor or a funder. The
chapter marks below are also in the YouTube description, so the video has chapters there.

| Time | Chapter | What it shows |
| --- | --- | --- |
| [0:00](https://www.youtube.com/watch?v=w4BNGMO1uYg&t=0s) | What was asked, and the short answer | What the review asked, how it was checked, and the short answer |
| [0:36](https://www.youtube.com/watch?v=w4BNGMO1uYg&t=36s) | Do open-source companies pay off? | How 14 open-source and 25 closed software companies did on the stock market, each against a tech-stock index fund |
| [1:19](https://www.youtube.com/watch?v=w4BNGMO1uYg&t=79s) | What AI and science budgets changed | New questions on Stack Overflow since ChatGPT, and NSF's budget and awards |
| [2:17](https://www.youtube.com/watch?v=w4BNGMO1uYg&t=137s) | Who owns popular open source | Who holds the stars on GitHub's 2,000 most-starred projects |
| [3:11](https://www.youtube.com/watch?v=w4BNGMO1uYg&t=191s) | Does popularity turn into money? | Stars against what companies are worth, and what became of 339 companies |
| [4:01](https://www.youtube.com/watch?v=w4BNGMO1uYg&t=241s) | Science, and the shared projects | Private money in 22 science topics, and the budgets of the nonprofits and community projects behind popular tools |
| [4:53](https://www.youtube.com/watch?v=w4BNGMO1uYg&t=293s) | Who funds open-source ventures | 641 ventures, their 1,654 named funders, and the money nearest to an open, automated lab |
| [6:03](https://www.youtube.com/watch?v=w4BNGMO1uYg&t=363s) | Closed vs. open data | Who holds the likes on Hugging Face's 1,000 most-liked datasets |
| [6:49](https://www.youtube.com/watch?v=w4BNGMO1uYg&t=409s) | Science models and AI bots | What notable AI models for science were trained on and whether they were released, and science websites turning AI bots away |
| [7:47](https://www.youtube.com/watch?v=w4BNGMO1uYg&t=467s) | Does closed data pay? | Income from licensing data to AI, investment in AI-for-science companies by what they do with their data, and open data budgets |
| [8:59](https://www.youtube.com/watch?v=w4BNGMO1uYg&t=539s) | What it means for DAL | Edison's advice, and what to open, what to file first and what to hold back |
| [9:59](https://www.youtube.com/watch?v=w4BNGMO1uYg&t=599s) | All 17 answers, and the limits | All 17 short answers, and the limits |

## Files

| File | What it is |
| --- | --- |
| [`make_video.py`](make_video.py) | The whole pipeline: data, fact check, scenes, narration, encoding, GIF, checks, upload |
| [`investor_view.gif`](investor_view.gif) | The silent highlights |
| [`poster.png`](poster.png) | The title card, taken from the encoded video |
| [`contact_sheet.png`](contact_sheet.png) | One frame from the end of each scene, taken from the encoded video |
| [`investor_readout.json`](investor_readout.json) | Length, loudness, the limiter's work, chapters, the start and length of every scene and line, and the hear-back check of the encoded file |
| [`investor_readout.srt`](investor_readout.srt) | Captions, timed to the narration |
| [`narration_lines.json`](narration_lines.json) | Every line as written, as spoken (numbers spelled out), its phonemes and its length |
| [`narration_check.json`](narration_check.json) | What a speech recogniser heard in each spoken line, against the script |
| [`youtube_description.txt`](youtube_description.txt), [`youtube.json`](youtube.json) | The upload's description and its result |
| [`youtube_v1.json`](youtube_v1.json) | The first version's upload record |

The MP4 (25.1 MB) is not committed. `make_video.py video` rebuilds it.

## How it was made

- **Charts:** matplotlib, drawn frame by frame at 1920×1080 and 25 fps, in the reference palette of the lab's chart
  style (blue, orange, aqua, yellow, magenta, green, in that order; text in ink, never in a series color). Each scene
  is encoded to its own H.264 segment in parallel, and the segments are joined without re-encoding.
- **Voice:** [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) v1.0, an open-weights speech model, run locally
  through `kokoro-onnx` with the stock voice `af_heart` at 0.96 speed. Nobody's voice was cloned. Numbers are spelled
  out in a spoken form of each line (`say` in `make_video.py`) so that, for example, "0.52" is read as "zero point
  five two".
- **Timing:** a scene lasts as long as its lines. Each animation is cued to the start of a line, or to the moment a
  word is spoken, estimated from where the word sits in the line, so a bar or a point appears as the narrator names
  it.
- **Sound:** every line is brought to the same level, then the whole mix to −16.1 LUFS integrated loudness, a usual
  level for speech. A look-ahead limiter holds the highest peak at −1.5 dBFS. It acts on a few consonant
  transients, 0.04% of samples, the highest of which was at +5.8 dBFS before limiting. AAC at 192 kb/s, 48 kHz.

## Checks

1. **The numbers are recomputed from the data.** `make_video.py facts` loads the data files of parts 1–4,
   recomputes 108 values (medians, shares, counts, correlations, totals) and compares each with the figure the
   video shows or says. The build stops on any mismatch, and the charts are drawn from the recomputed values.
2. **Every number in the narration is accounted for.** A scan of the script finds each number and requires it to be
   one of those 108 checked values, or one of these figures quoted from the memo and the parts' write-ups, each
   listed with its source:

   - years (2021–2026) and the issue number, 380
   - 80: Tailwind revenue -80% (INVESTOR_MEMO.md H4 row; evidence/ai_and_funding_evidence.md)
   - 380 million: NSF Programmable Cloud Laboratories test bed, $380M across 20 awardees (funders/FUNDERS.md)
   - 50,000: Tool Foundry awards of $50,000 per team (funders/FUNDERS.md programs table)
   - 1.2: Enveda, 1.2 million mass spectra on Zenodo under CC BY (INVESTOR_MEMO.md, 'What it means for DAL')
   - 36: Isomorphic Labs 36% of H16 capital (closed_vs_open_data/FINDINGS.md; also checked as h16_iso_pct)
3. **The voice says what the script says.** A speech recogniser (faster-whisper `small.en`) transcribed each spoken
   line; its word error rate against the script is 1.5% over 1,490 words
   ([`narration_check.json`](narration_check.json)). On the encoded video as a whole it is 1.8%. Every remaining difference is spelling or a sound-alike, not a misspoken word: numbers written the other way ("17" for "seventeen", "$2.45" for "2.45 dollars"), hyphens dropped ("tech stock"), one dropped plural ("donation site"), and sound-alikes ("weekly" for "weakly", "Excel" for "Accel", "company's" for "companies'", "in Veda" for "Enveda"). Unlike the first version, no line needed respelling after the hear-back.
4. **The frames were looked at.** Every scene was rendered as a still and at several points mid-animation, and checked
   for overlaps, clipped labels and text running off the frame before the video was encoded. The contact sheet is
   taken from the encoded file.

## Limits

- The narration simplifies. The memo, the findings of each part and their limits sections are the record.
- Captions are not on YouTube. The lab's upload token can upload but not add captions. To add them, upload
  [`investor_readout.srt`](investor_readout.srt) in YouTube Studio (*Subtitles → Add language → Upload file*), or ask
  `@claude-youtube`, which holds the full token.
- The voice is synthetic, and the description says so.

## Reproduce

From this folder, with the venv of the [investor README](../README.md) plus the video tools:

```bash
sudo apt-get install -y ffmpeg espeak-ng fonts-inter
PIP_TIMEOUT=600 PIP_RETRIES=2 /tmp/venv/bin/pip install matplotlib numpy pandas scipy pillow kokoro-onnx soundfile \
    pyloudnorm faster-whisper google-api-python-client google-auth google-auth-oauthlib
mkdir -p /tmp/kokoro && for f in kokoro-v1.0.onnx voices-v1.0.bin; do curl -fsSL -o /tmp/kokoro/$f \
    https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; done   # checksums in make_video.py
/tmp/venv/bin/python make_video.py facts         # check every number against the data
/tmp/venv/bin/python make_video.py stills        # one still per scene, for review
/tmp/venv/bin/python make_video.py tts           # speak the narration
/tmp/venv/bin/python make_video.py check-lines   # hear it back
/tmp/venv/bin/python make_video.py video         # render, mix and encode
/tmp/venv/bin/python make_video.py gif           # the silent highlights
/tmp/venv/bin/python make_video.py check         # hear back the encoded file
/tmp/venv/bin/python make_video.py sheet         # poster and contact sheet
/tmp/venv/bin/python make_video.py lines-record  # commit copy of the narration record
/tmp/venv/bin/python make_video.py meta          # the YouTube description, with chapters
/tmp/venv/bin/python make_video.py upload        # needs YOUTUBE_UPLOAD_TOKEN_PICKLE_B64
```

Work files go to `$INV_VIDEO_DIR` (default `/tmp/inv_video`).
