# The investor's view, narrated (issue #380, round 2)

Sterling asked for *"animated visualization (GIF) and a narrated YouTube video upload"* of this round. This folder
holds both and the code that builds them.

- **Video:** [Open science from an investor's chair: what 17 pre-registered tests found](https://www.youtube.com/watch?v=k0ORcxc9wG8), 8 min 47 s, 1080p, on the lab's YouTube channel. It's public, which is the
  lab's default for uploads ([`youtube/README.md`](../../../../youtube/README.md)).
- **GIF:** [`investor_view.gif`](investor_view.gif), 163 s, silent, 960×540, 1.4 MB. It shows the
  six charts with the most to say, sped up, without narration.

![Silent highlights of the investor's view](investor_view.gif)

The [memo](../INVESTOR_MEMO.md) is the reference. The video says less and rounds more, so check a number there or
in the part's findings before you quote it.

## What it says

Twelve scenes, read by a synthetic voice over charts drawn from the same data files as the memo. The chapter marks
below are also in the YouTube description, so the video has chapters there.

| Time | Chapter | What it shows |
| --- | --- | --- |
| [0:00](https://www.youtube.com/watch?v=k0ORcxc9wG8&t=0s) | What was asked | What the review asked, how it was checked, and the bottom line |
| [0:38](https://www.youtube.com/watch?v=k0ORcxc9wG8&t=38s) | Public listings (H1) | 14 open-source listings against 25 closed software peers, each against QQQ |
| [1:24](https://www.youtube.com/watch?v=k0ORcxc9wG8&t=84s) | Two shocks (H4, H5) | New Stack Overflow questions since 2022, and NSF's awards |
| [2:04](https://www.youtube.com/watch?v=k0ORcxc9wG8&t=124s) | Who owns the stars (H7) | Who owns the stars on GitHub's 2,000 most-starred repositories |
| [2:52](https://www.youtube.com/watch?v=k0ORcxc9wG8&t=172s) | What popularity is worth (H8, H9) | Stars against disclosed value, and what became of 339 companies |
| [3:34](https://www.youtube.com/watch?v=k0ORcxc9wG8&t=214s) | Science and the commons (H10, H11) | Capital in 22 science topics, and the budgets of the nonprofits behind popular projects |
| [4:16](https://www.youtube.com/watch?v=k0ORcxc9wG8&t=256s) | Who funds open-source ventures (part 3) | 641 ventures, their 1,654 named funders, and the money nearest to DAL |
| [5:12](https://www.youtube.com/watch?v=k0ORcxc9wG8&t=312s) | Closed vs. open data (H12) | Who holds the likes on Hugging Face's 1,000 most-liked datasets |
| [5:49](https://www.youtube.com/watch?v=k0ORcxc9wG8&t=349s) | Science models and AI crawlers (H13, H14) | What notable science models were trained on, and science hosts blocking AI crawlers |
| [6:33](https://www.youtube.com/watch?v=k0ORcxc9wG8&t=393s) | Money in data (H15-H17) | AI licensing income, AI-for-science capital by data policy, and open data budgets |
| [7:31](https://www.youtube.com/watch?v=k0ORcxc9wG8&t=451s) | What it means for DAL and the SDL kit | Edison's advice, a middle course for DAL, and the SDL kit |
| [8:21](https://www.youtube.com/watch?v=k0ORcxc9wG8&t=501s) | All 17 verdicts, and the limits | All 17 verdicts, and the limits |

## Files

| File | What it is |
| --- | --- |
| [`make_video.py`](make_video.py) | The whole pipeline: data, fact check, scenes, narration, encoding, GIF, checks, upload |
| [`investor_view.gif`](investor_view.gif) | The silent highlights |
| [`poster.png`](poster.png) | The title card, taken from the encoded video |
| [`contact_sheet.png`](contact_sheet.png) | One frame from the end of each scene, taken from the encoded video |
| [`investor_readout.json`](investor_readout.json) | Length, loudness, chapters, the start and length of every scene and line, and the hear-back check of the encoded file |
| [`investor_readout.srt`](investor_readout.srt) | Captions, timed to the narration |
| [`narration_lines.json`](narration_lines.json) | Every line as written, as spoken (numbers spelled out), its phonemes and its length |
| [`narration_check.json`](narration_check.json) | What a speech recogniser heard in each spoken line, against the script |
| [`youtube_description.txt`](youtube_description.txt), [`youtube.json`](youtube.json) | The upload's description and its result |

The MP4 (21 MB) is not committed. `make_video.py video` rebuilds it.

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
  level for speech. A look-ahead limiter holds the highest peak at −1.5 dBFS; it acts on a few consonant transients,
  0.04% of samples. AAC at 192 kb/s, 48 kHz.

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
   - 1.2: Enveda, 1.2 million mass spectra on Zenodo under CC BY (INVESTOR_MEMO.md, DAL section)
   - 2.24: SDL-demo kit stated profit $2.24 a kit (INVESTOR_MEMO.md concern 2)
   - 39: SDL-demo kit, 39 kits sold (INVESTOR_MEMO.md concern 2)
   - 2.2: Microsoft 2.25M and Alphabet 2.20M stars in Frame A: 'about 2.2M stars each', as in INVESTOR_MEMO.md's H7 row
   - 36: Isomorphic Labs 36% of H16 capital (closed_vs_open_data/FINDINGS.md; also checked as h16_iso_pct)
3. **The voice says what the script says.** A speech recogniser (faster-whisper `small.en`) transcribed each spoken
   line; its word error rate against the script is 3.3% over 1,140 words
   ([`narration_check.json`](narration_check.json)). On the encoded video as a whole it is 3.7%. What remains is spelling, not speech: numbers written the other way ("17" for "seventeen"), "$" for "dollars", words
   split or joined ("testbed", "data sets", "open trons") and sound-alikes ("compliment" for "complement", "Excel" for
   "Accel", "are" for "were"). The first hear-back caught two real slips, both fixed by respelling the spoken form: the
   phonemiser dropped the possessive of "NVIDIA's" and stressed "Preprint" on its second syllable.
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
