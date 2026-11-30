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
- Report the credit balance before and after in your comment. `status.py` lists the page
  texts that mention credits; the first signed-in run should pin down which one is the balance.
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
  running experiment (`fuser -v /dev/ttyACM0 /dev/ttyUSB0` shows whether anything holds the
  CubXL's serial ports). If the Pi is busy or tight on memory, stop and say so.
  `deckcam.service` (the deck camera, an MJPEG stream on loopback) runs all the time and is
  not an experiment.
- Run one Chromium window at a time, under `nice -n 10`, and close it when you're done.
- Never touch the physical display's session, and never kill a process you didn't start.

**It has 1 GB of RAM.** Measured on 2026-11-30: about 717 MiB available at idle (1 GB of zram
swap); about 500 MiB with Chromium on a blank page; 250–370 MiB, with up to 420 MiB of swap in
use and a load average near 4, on higgsfield.ai with the sign-in dialog open. The kernel boots
with `cgroup_disable=memory`, so a `systemd-run -p MemoryMax=` cap does nothing. Instead
`hf.sh` launches Chromium under `choom -n 1000`. If memory runs out, the OOM killer then takes
Chromium first, never `deckcam` or `tailscaled`. `hf.sh start` refuses to start with less than
450 MiB available or while `xfreerdp3` is running.

**Display `:90`, never `:99`.** On this Pi, `~/ezrdp/x` is the xdotool wrapper for the
potentiostat PC's Remote Desktop session, and it is hard-wired to `DISPLAY=:99`. If Higgsfield
shared that display, its clicks could land in EZware mid-run. `hf.sh` uses its own
`Xvfb :90 -screen 0 1440x900x24` and refuses to start if `:90` exists and isn't its own.
1440×900 rather than 1920×1080 saves memory, and Higgsfield's desktop layout fits it. The Pi
boots to `multi-user.target`, so there is no desktop session to stay away from.

### Setup (done 2026-11-30, [#442](https://github.com/vertical-cloud-lab/byu-vcl/issues/442))

- **Packages:** `chromium` (155, from the Raspberry Pi archive) and `xvfb` were already there.
  Added `xdotool imagemagick python3-websocket` with `--no-install-recommends` (18 packages,
  nothing upgraded or removed). The apt lists were six weeks old and the listed ImageMagick
  build had been replaced by a security update, so run `apt-get update` first. Both steps
  were rate-capped (`-o Acquire::http::Dl-Limit=1500`).
- **Scripts:** `~/higgsfield/` on the Pi, mode 700. They are copies of
  [`scripts/`](scripts/) here. Nothing on the Pi is version-controlled, so change both
  together and compare with `sha256sum`. Deploy with
  `scp .claude/skills/higgsfield/scripts/* "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME:higgsfield/"`.
- **Profile:** `~/.config/higgsfield-chromium` and only that one (about 140 MB after the
  first session). PID files and logs go in `~/higgsfield/run/`.

| Script | What it does |
| --- | --- |
| `hf.sh start [URL]` / `stop` / `status` / `shot OUT.png` | Preflight checks, then Xvfb `:90` and Chromium with DevTools on `127.0.0.1:9222`. `stop` uses CDP `Browser.close`, a clean shutdown that writes the cookie store (a SIGKILL can lose the session). `shot` is a raw screenshot, for your eyes only. |
| `cdp.py` | `url`, `nav URL`, `text`, `inputs`, `clickables [FILTER]`, `box`/`click SELECTOR [TEXT]`, `type-stdin SELECTOR`, `key`, `close`. Reads the page over CDP, clicks and types through xdotool. It prints e-mail addresses as `<email>`, and `type-stdin` prints only a length and whether the field now holds the right value. |
| `sign_in.py` | The sign-in below. `--code` types the e-mailed code. |
| `status.py [--wait N]` | Signed in or not, and the Clerk session's expiry, read from `window.Clerk`. If signed in, it also prints short page texts that mention credits (a heuristic until a signed-in run confirms where the balance is). |
| `shot.py OUT.png [--crop WxH+X+Y]` | Screenshot with e-mail addresses, filled-in fields and password fields blacked out. Use this for anything you post. |

**Driving it.**

```bash
ssh "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME" '~/higgsfield/hf.sh start https://higgsfield.ai/'
ssh "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME" 'python3 ~/higgsfield/status.py'
# ... work ...
ssh "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME" '~/higgsfield/hf.sh stop'
```

- Chromium runs with `--password-store=basic`. There is no keyring daemon on the Pi, and a
  fixed store keeps the cookies readable on the next launch. Don't launch the profile without
  it. `hf.sh` also sets `--autoplay-policy=user-gesture-required`, because the home page is
  wall-to-wall autoplaying video and the Pi has no H.264 decoder.
- Use real mouse and keyboard input with `xdotool` (`mousemove --sync X Y click 1`,
  `type --delay 90 --file -`). `cdp.py` turns DOM boxes into screen coordinates: no window
  manager runs on `:90`, so the window sits at 0,0 and the page starts 87 px down, below
  Chromium's tab strip and toolbar. `cdp.py` sends only `Runtime.evaluate`, `Page.navigate` and
  `Browser.close`, not `Runtime.enable`, which bot checks look for. Playwright attaches with
  `Runtime.enable`, so prefer `cdp.py` on pages behind Clerk or Cloudflare. A Playwright venv
  exists at `~/.venvs/pw`, but someone else set it up, so don't depend on it.
- Pace yourself like a person: wait for each page to settle, then run one generation at a time.
- `python3 ~/higgsfield/shot.py /tmp/hf.png` on the Pi, then `scp` it to the runner and look at
  it before you act on it or post it. To post one, add `--crop 1440x813+0+87`. This also drops
  the browser's own toolbar, which the DOM-based redaction can't see. Delete screenshots from
  the Pi's `/tmp` when you're done.

## Signing in

Higgsfield signs in through **Clerk** (clerk-js 6.46.3 on 2026-11-30), and in practice **every
fresh sign-in needs a 6-digit code from the account's inbox**, even with the right password:

1. **Check first:** `hf.sh start https://higgsfield.ai/`, then `status.py`. Sign in only if it
   says `"signed_in": false`.
2. **Sign in with e-mail and password, credentials over stdin only.** Never put them in a
   command line, remote env assignment or file: the Pi's process list and shell history would
   show them.

   ```bash
   printf '%s\n%s\n' "$HIGGSFIELD_EMAIL" "$HIGGSFIELD_PASSWORD" |
     ssh "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME" 'python3 ~/higgsfield/sign_in.py'
   ```

   Make one attempt. If it reports an error, stop and report it; don't retry, because repeated
   failures can lock the account. Don't use Google/Apple/ChatGPT/Microsoft/SSO: the account
   was made with e-mail.
3. **Exit 10 (`NEEDS_CODE`) is the normal result on a new device or after the session
   expires.** Clerk accepts the password, then returns `needs_second_factor`, and its only
   second factor is `email_code`. It e-mails a code (valid about 10 minutes) and the browser
   waits on the code screen. Keep Chromium running and get the code by **comment, from
   Sterling only** (his choice, 2026-11-30). A Clerk code completes only the sign-in already
   pending in this browser and expires in about 10 minutes. Anyone else who starts a sign-in
   gets a new code sent to an inbox they can't read, so a code in a public comment is low-risk.
   It is still never printed, logged or kept:

   1. Post a comment like: "At the code screen. Reply with **only the 6 digits** from the newest
      Higgsfield e-mail (sent HH:MM UTC), without `@claude`, within 10 minutes." Each sign-in
      sends two codes (see the flow below); the newest one is the one that works. Note the
      comment's `created_at` as `READY_AT`.
   2. Poll in the foreground (one Bash call, at most about 10 minutes). Accept only comments
      **by `sgbaird`** whose whole body is six digits. Pipe the code straight to the Pi so it
      never reaches the terminal or the Actions log, then delete the comment:

      ```bash
      C="repos/$GITHUB_REPOSITORY/issues"
      for i in $(seq 1 60); do
        ID=$(gh api "$C/<issue>/comments?since=$READY_AT" --jq '[.[] | select(.user.login=="sgbaird" and (.body|test("^\\s*[0-9]{6}\\s*$")))] | last | .id // empty')
        [ -n "$ID" ] && break; sleep 10
      done
      [ -n "$ID" ] && gh api "$C/comments/$ID" --jq '.body|gsub("\\s";"")' |
        ssh "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME" 'python3 ~/higgsfield/sign_in.py --code'
      [ -n "$ID" ] && gh api -X DELETE "$C/comments/$ID" >/dev/null && echo "code comment deleted"
      ```

   3. Confirm `"signed_in": true` with `status.py`. If no code arrived in time, or it was
      rejected, run `hf.sh stop` and say so. Don't restart the sign-in on your own, because
      each attempt e-mails two more codes.

   Without a run, Sterling can do it from a terminal on the lab tailnet: `hf.sh start`,
   `ssh -t … sign_in.py` (prompts for e-mail and password), `ssh -t … sign_in.py --code`
   (prompts, no echo), `hf.sh stop`.
4. **Persistence:** after signing in, run `hf.sh stop`, then `hf.sh start https://higgsfield.ai/`
   and `status.py`. It should still say signed in. Record `session_expires_at` here; it says
   how often a person will have to enter a code.

What the flow looks like (selectors confirmed 2026-11-30, up to the code step; `--code` hasn't
yet been run against a real code):

- **No "Sign in" link.** The header's **Get started** button opens the dialog. On a new
  profile a cookie banner comes first; `sign_in.py` clicks **Reject Advertising Cookies**,
  and the profile remembers that.
- **Dialog:** Google / Apple / ChatGPT / Microsoft / SSO buttons, then `input[name='email']`
  (`type=email`). Its submit button, **Continue with Email**, **e-mails a code at once**
  (first factor `email_code`). Higgsfield's UI always does this, so each sign-in sends two
  codes, and the first one goes unused.
- A Cloudflare Turnstile **"Verify you are human"** box (inside `#clerk-captcha`) appears
  while the button says "Sending code…". On 2026-11-30 it **passed by itself** within about a
  minute, with no click. `sign_in.py` waits up to 3 minutes, then stops (exit 12). Don't click
  it in a loop, and don't try to get around it.
- **Code screen:** "Enter the code", `input[name='code'][autocomplete='one-time-code']`
  (`maxlength=6`, opacity 0 with the boxes drawn over it), **Resend code**, an e-mail chip
  with **Edit**, and **Continue with a password**.
- **Password screen:** `input[name='email']`, `input[name='password']`
  (`autocomplete=current-password`), a **Show password** button (never click it), submit
  **Continue**, and **Continue with a one-time code**.
- Clerk's own settings, read from `window.Clerk` on the page: password is enabled, the
  account's `supportedFirstFactors` are `password`, `email_code` and
  `reset_password_email_code`, and no second factor is required in general. The
  `needs_second_factor` after the password is Clerk's new-device check.

**Screenshots and the account e-mail.** The code step shows the address split across two
spans (local part, then `@domain`), so a per-text-node redaction misses half of it. `shot.py`
handles that case. `hf.sh shot` doesn't redact anything, so never post its output. Never take
a screenshot while the form is filled in, even with `shot.py`. **This repo is public**: look
at every image before you commit it.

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
