# Research browser on the CubXL Pi

Used for [issue 561](https://github.com/vertical-cloud-lab/byu-vcl/issues/561) to read Reddit, YouTube and
search results from a residential IP. It is a throwaway browser, kept apart from the Higgsfield one in
[`.claude/skills/higgsfield/`](../../../.claude/skills/higgsfield/SKILL.md):

| | This browser | Higgsfield |
| --- | --- | --- |
| Display | `:91` | `:90` (and never `:99`, EZware's Remote Desktop) |
| DevTools | `127.0.0.1:9223` | `127.0.0.1:9222` |
| Profile | `~/.cache/issue561-chromium`, deleted on `stop` | `~/.config/higgsfield-chromium`, kept |

```bash
P="$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME"
scp pibrowse.sh pibrowse.py "$P:/tmp/"
ssh "$P" '/tmp/pibrowse.sh start about:blank'
ssh "$P" 'cd /tmp && python3 pibrowse.py nav "https://www.youtube.com/watch?v=Fb-68zqcSVs" && python3 pibrowse.py transcript'
ssh "$P" '/tmp/pibrowse.sh stop; rm -f /tmp/pibrowse.sh /tmp/pibrowse.py'
```

The first SSH from a fresh runner needs `-o StrictHostKeyChecking=accept-new`.

- **Memory.** The Pi has 1 GB, and on 2026-12-11 it also ran a livestream `ffmpeg` (`device.service`) and
  `deckcam`, leaving about 440 to 500 MiB free. `start` refuses below 400 MiB. Chromium runs with images off,
  autoplay blocked and audio muted, under `choom -n 1000` and `nice -n 19`. A watchdog kills this browser's
  session, and nothing else, if free memory drops below 150 MiB. It fired once, on new-style Reddit after a long
  scroll. Start a fresh browser for each heavy page.
- **Processes are tracked by PID and session, not `pgrep -f`.** A pattern naming the profile would also match
  the watchdog's own command line.
- **Reddit (2026-12-11).** old.reddit requires an account, and `.json` endpoints return "blocked by network
  security". After those, www.reddit.com showed a "Prove your humanity" challenge. Don't try to get past it;
  use search-engine previews instead.
- **YouTube** works signed out. `transcript` clicks the description's *...more* and *Show transcript* with the
  X pointer and prints the segments.
