# Building the vertical cloud lab, prompt by prompt

**[vertical-lab-prompts.pdf](vertical-lab-prompts.pdf)** holds every comment and prompt Sterling wrote while the
vertical-lab visualizations were built, from 27 October to 5 December 2026. They come from issue
[#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303), PR
[#318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318) (rounds 4 to 21) and the threads spun off from them:

- the safety batch, issues #452–#469 and their PRs #470–#487;
- the highlight and overview, #390;
- the digital twin of the manufacturing network: #393, #394, #397, #400, #403, #405, the compute slices #412–#423,
  and #424–#429;
- the floor-space video (#404, #406), "is the vertical lab worth it?" (#407, #410) and the facility threads (#343,
  #344, #489);
- the earlier stacked PRs, the `@claude-super` issues and the procurement and bottleneck PRs;
- the threads the 5 December planning pings went to, which adds #488 (the LPBF videos) and this PR, #385.

Each comment is given whole and linked to the original on GitHub. After each comes what it produced:

- the reply and how its run ended;
- the job run;
- the videos it put on the lab's YouTube channel;
- the PRs and issues it opened;
- the commit it pushed up to;
- a thumbnail of the reply's first figure.

The last part lists related prompts and comments in
[digital-alloy-lab](https://github.com/vertical-cloud-lab/digital-alloy-lab) (DAL), each with a 5–7 word label.

## What's in the PDF

1. **Cover:** the counts, read at 17:59 UTC on 5 December. That's 206 comments in 55 threads (95 are listed), 166
   of them starting a run and one handing off ten more, plus the run time (235 h 22 min), the 123 videos and the 56
   PRs and issues opened, and the latest long-form (round 19's).
2. **Contents:** one row per comment, with its opening words, linked to its entry. A second table lists the threads.
3. **The comments and prompts, in order,** grouped by day (Mountain time, with UTC in brackets). Each entry is the
   comment as GitHub renders it, then a box with what it produced. The `@claude-super` prompt of 20 Nov also lists
   the ten runs it handed off, with each one's reply.
4. **Related prompts and comments in DAL,** 56 in seven groups. Each line has its label, where the link goes, who wrote
   it and when.
5. **How this was made.**

The PDF has 130 pages and an outline (bookmarks) by day and by entry, and every link in it is live.

## Rebuilding it

```bash
pip install playwright pillow            # Playwright drives the installed Chrome; no browser download
python3 docs/vertical-lab-prompts/fetch.py   # gh api -> data/, images/, thumbs/
python3 docs/vertical-lab-prompts/build.py   # data/ -> vertical-lab-prompts.pdf
```

`fetch.py` needs `gh` signed in (any token that reads public repos), plus YouTube's oEmbed endpoint for the titles
and channels of the linked videos.

## Files

| File | What it is |
|---|---|
| `vertical-lab-prompts.pdf` | The log |
| `fetch.py` | Reads the threads, replies, job runs and DAL links with `gh api`, and writes `data/log.json` |
| `build.py` | Renders `data/log.json` to HTML and prints it to PDF with Chrome |
| `dal_links.json` | The DAL links and their labels, picked by hand |
| `data/log.json` | The snapshot the PDF was built from: each comment in markdown and as GitHub's HTML, plus each reply's links |
| `data/youtube.json` | Title and channel of every YouTube video the replies link (from oEmbed) |
| `images/` | The screenshots in Sterling's comments |
| `thumbs/` | The first figure of each reply, shrunk |

## How the pairing works, and its limits

- **The comments:** every issue body, comment, review and review comment by `sgbaird` in the threads listed in
  `fetch.py` (`THREADS`). `fetch.py` warns about any newer thread that names #303 or #318 in its title.
  - The PR bodies of #318 and #489 are left out. Each was opened under Sterling's name from a run's link, and Claude
    wrote its text.
  - Comments that Sterling's own Claude Code wrote from his prompt and posted under his name (they end "Written by
    Claude Code from Sterling's prompt") are kept: he asked for them and posted them.
  - #488 is in only because a 5 December planning ping went there. The rest of the LPBF videos (#444, #448–#451) is a
    separate project and is left out, as are the twin's workflow installs (#430–#432) and threads that draw on the lab
    without building it (#441, #493, #499/#501, #504, #505, #507).
- **The replies:** a run posts its tracking comment within seconds of the prompt, so the reply is the next
  `claude[bot]` comment in the same thread within five minutes. Its job run is the one its own *View job* link names.
  - Five are paired by hand (`REPLY_OVERRIDES`): two pairs of retries written a second or two apart, on 20 and 25 Nov,
    got their replies in the other order, and the first planning ping of 5 Dec was cancelled after a minute and then
    edited into a note, so it no longer holds `@claude`.
  - From 26 Nov, `claude.yml` retries a run that stops with an error, in the same job run, and the retry posts a new
    reply seconds after the first one's last update. That reply is the one shown, with a line about the first attempt.
    Seven runs were retried; one retry refused to start because the PR had changed after the prompt, and says so.
- **What it produced** is read from each reply:
  - **videos:** those on the lab's channel and titled as the vertical lab, the digital twin or the floor-space video
    (not the channel's dated run footage or makers' videos). Each is listed under the first reply that links it,
    since later replies only refer back.
  - **PRs and issues:** those the reply names that a bot opened during the run.
  - **commit:** the one it says it pushed up to.
- **Text and dates:** each comment shows its latest text, and an edited one says when. Issue bodies don't, because
  an issue's update time moves with any activity on it.
- **Runs still going** when the data was read say so, and their replies are as they stood then. Eight were, on
  5 December. `fetch.py` records the GitHub Actions run that read the data (`this_run` in `data/log.json`), and only
  that one is marked as the run that made the PDF. The run time on the cover leaves the unfinished runs out.
