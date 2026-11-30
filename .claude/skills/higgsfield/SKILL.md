---
name: higgsfield
description: Generate images, video or audio on Higgsfield (higgsfield.ai) with the lab's paid subscription, by driving headed Chromium on the CubXL Pi with mouse and keyboard automation. Use when someone asks for a Higgsfield generation or anything else that needs HIGGSFIELD_EMAIL / HIGGSFIELD_PASSWORD. Covers where the browser runs, signing in without leaking the login, picking a model, prompting, and keeping credit spend down.
---

# Higgsfield

`HIGGSFIELD_EMAIL` and `HIGGSFIELD_PASSWORD` (job env in `.github/workflows/claude.yml`) sign in
to the lab's paid Higgsfield web subscription with e-mail and password. There is no API key: the
web plan does not cover Higgsfield's API (see [The API is a separate product](#the-api-is-a-separate-product)),
so all work goes through the website.

## Credits are real money

- **Generate only what the requester asked for.** No speculative variations or "one more
  try" beyond what they asked for. If they didn't say how many, make one and ask.
- The **Generate button shows the cost** before you click. Read it, and if a single
  generation costs more than about 50 credits, or the whole request more than about 200,
  stop and post the estimate in the thread before you spend it.
- Report the credit balance before and after in your comment.
- Completed but unwanted results are still billed. Failed generations are usually refunded
  within a few minutes, though some models don't refund. Check Manage Account → Usage.
- Subscription credits reset each billing cycle and do not roll over.

## Where the browser runs: the CubXL Pi

Higgsfield runs in headed Chromium on the CubXL Pi 5 (`CUBXL_PI_USERNAME@CUBXL_PI_HOSTNAME`,
see "Reaching the CubXL Pi" in `CLAUDE.md`). It is the only Pi 5 that byu-vcl runs can reach.
Running it there gives the site a residential BYU address instead of a datacenter address.
It also lets a persistent browser profile stay signed in between runs, so there are fewer
fresh logins to look suspicious.

**The Pi is shared with live experiments.** It fronts the CubXL and the EZstat potentiostat
PC. Before starting anything:

- Check `uptime`, `free -h` and `pgrep -a xfreerdp3`, and look for anything that looks like a
  running experiment. If the Pi is busy or tight on memory, stop and say so.
- Run one Chromium window at a time, under `nice -n 10`, and close it when you're done.
- Never touch the physical display's session, and never kill a process you didn't start.

**Display.** Use a dedicated virtual display, not the Pi's desktop: `Xvfb :99 -screen 0
1920x1080x24` (Xvfb is installed, 2026-10-21). If the desktop runs Wayland (labwc on trixie),
`xdotool` can't drive it anyway, and Xvfb is plain X11.

**One-time setup (not yet done as of 2026-11-30).** The first run that uses this skill does
this, then fills in the actual package list, paths and selectors here in a PR:

1. Check read-only first: `apt list --installed 2>/dev/null | grep -E 'chromium|xdotool|imagemagick|xvfb'`.
2. If missing: `sudo -S apt-get install -y --no-install-recommends chromium xdotool imagemagick`
   (password over stdin, as `CLAUDE.md` describes).
3. Put the automation in `~/higgsfield/` on the Pi. Check it into
   `.claude/skills/higgsfield/scripts/` here too, because nothing on the Pi is version-controlled.
4. Use the profile directory `~/.config/higgsfield-chromium` and only that one.

**Driving it.** Launch Chromium on the virtual display with the persistent profile and
DevTools bound to localhost:

```bash
DISPLAY=:99 nice -n 10 chromium --user-data-dir="$HOME/.config/higgsfield-chromium" \
  --remote-debugging-address=127.0.0.1 --remote-debugging-port=9222 \
  --window-size=1920,1080 --no-first-run https://higgsfield.ai/ &
```

- Use real mouse and keyboard input with `xdotool` (`mousemove --sync X Y click 1`,
  `type --delay 80`). Get coordinates from screenshots or from DOM boxes read over CDP.
  Playwright's `connect_over_cdp("http://127.0.0.1:9222")` (run on the Pi) is fine for
  reading the page and taking screenshots.
- Pace yourself like a person: wait for each page to settle, then run one generation at a time.
- Take screenshots with `import -display :99 -window root /tmp/hf.png` on the Pi, then pull
  them to the runner with `scp`. Look at them before you act on them.

## Signing in

1. First check whether the persistent profile is still signed in. Load `https://higgsfield.ai/`
   and look for the account menu instead of a **Sign in** button. Only sign in if it isn't.
2. Send the credentials to the Pi **over stdin only**. Never put them in a command line,
   remote env assignment or file, because the Pi's process list and shell history would show them:

   ```bash
   printf '%s\n%s\n' "$HIGGSFIELD_EMAIL" "$HIGGSFIELD_PASSWORD" |
     ssh "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME" 'python3 ~/higgsfield/sign_in.py'
   ```

   The script reads two lines from stdin and types them with `xdotool type --file -`, or
   fills them over CDP. It must never echo them.
3. **Sign in → e-mail with password.** Don't use Google/Apple/Microsoft. The account was
   made with e-mail, and sign-in must use the method the account was created with. Record
   the selectors here once a run has confirmed them.
4. Never take a screenshot while the form is filled in. The account menu shows the e-mail
   address, and **this repo is public**, so crop it out or skip that screenshot before
   posting anything.
5. **If Higgsfield asks for a 6-digit e-mail code**, stop. Never ask for the code in a
   comment, since anyone can read this repo's issues. Report it and ask Sterling to finish
   that sign-in himself (or to send the code by another channel he chooses). The persistent
   profile should then keep the session alive.

## Picking a model

From Higgsfield's model guide (checked 2026-11-30). Picking a family uses its latest version
automatically.

| Job | Model |
| --- | --- |
| Images, general / fast, reference control | Nano Banana, Soul |
| Same character across shots | Soul with a trained **Soul ID** |
| Film look | Soul Cinema |
| Readable text, exact colors (labels, diagrams) | GPT Image |
| Complex multi-part prompts | Seedream |
| Storyboards, multi-frame edits | Popcorn |
| Realistic human motion | Seedance (the default for video) |
| Longer or multi-shot clips, motion transfer | Kling |
| First- and last-frame control | Wan |
| VFX, camera presets | Higgsfield DOP, or the **Cinema Studio** tool (runs several model families) |
| Video with synchronized audio | Grok Imagine, Veo |
| Fast, high-motion | Minimax Hailuo |
| Sound design / voice | Seed Audio; Eleven (emotional voice); Seed Speech (multilingual) |

For lab content (equipment b-roll, explainer shots), it usually works best to make or upload
a still first, then animate it image-to-video with a first-frame or first/last-frame model.
This keeps the hardware looking like our hardware. That's a working suggestion, not
Higgsfield guidance.

## Prompting

- **Write the whole shot before the first run.** Every refinement costs another generation.
  Use a spec block:
  `SCENE / SUBJECT / LOCATION / CAMERA (one movement) / OPTICS / ACTION / LIGHTING / AUDIO / STYLE`,
  and end with what must not appear, e.g. `no text, no logos, no watermarks`.
- **Use one camera move per shot.** Give its speed, path and end framing, and say what
  shouldn't move. Prefer the UI's camera, lens and lighting **presets** to describing them
  in text, because presets give repeatable results and text varies from run to run.
- Describe behavior more than appearance: give the subject something to do.
- Declare reference images once and refer to them by handle (`<<image 1>>`).

## Keeping spend down

- Draft on the lighter variants at the lowest resolution and shortest duration (e.g.
  Seedance Mini, Kling Turbo, Veo Lite). Render the final on the full model only after the
  requester approves a draft.
- If the plan covers a model as **Unlimited**, turn on the Unlimited toggle in the panel.
  Free-generation pools (e.g. Soul) are one-time and don't renew.

## Outputs

- Download results from the page with the browser on the Pi, then `scp` them to the runner.
- Don't commit video to this repo unless asked, because the files are large and the repo
  is public. Upload with `YOUTUBE_UPLOAD_TOKEN_PICKLE_B64` (lands private) or put them where
  the requester says.
- Higgsfield's terms govern how outputs can be used. Note the model used on anything that
  gets published.

## The API is a separate product

Higgsfield has a developer API (`console.higgsfield.ai`). It is pay-as-you-go in USD, is
**not** included in or shared with the web subscription's credits, and has no key here.
Never sign up for it, create keys or add funds. If a job really needs the API, say so and
let Sterling decide.

## Sources (2026-11-30)

- [Create an account and sign in](https://higgsfield.ai/creator-hub/help-center/getting-started/create-an-account-and-sign-in)
- [How credits work](https://higgsfield.ai/creator-hub/help-center/credits-and-usage/how-credits-work)
- [Which AI model should I use](https://higgsfield.ai/creator-hub/help-center/ai-models/which-ai-model-should-i-use)
- [AI video camera control](https://higgsfield.ai/blog/ai-video-camera-control)
- [Why AI video credits run out](https://higgsfield.ai/blog/why-ai-video-credits-run-out)
- [Higgsfield API](https://higgsfield.ai/blog/higgsfield-api)

The blog posts are vendor marketing. Prefer what the UI shows, such as the cost on the
Generate button and the model list, when it disagrees with them.
