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
- Report the credit balance before and after in your comment. `status.py` prints it as
  `credits_left`, with the `plan`, read from the account menu on `https://higgsfield.ai/`. On
  2026-11-30 it was 1,210 credits on the **Plus Plan**.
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

**It also has a 1-minute hardware watchdog, so keep browser sessions short.** systemd pets the
Pi's watchdog (`RuntimeWatchdogUSec=1min`), and a Pi too starved to do that is reset. On
2026-12-01 (issue 444) the Pi restarted itself at 06:55 UTC, 75 minutes into a session with the
long Supercomputer chat open; Chromium's log shows the compositor starving two minutes before.
Nothing held the CubXL's serial ports or the potentiostat link at the time, `deckcam.service`
came back by itself, and the Higgsfield session survived. The journal is not kept across boots,
so memory pressure is the likely cause, not a proven one. Since then: open the browser, do one
thing, `hf.sh stop`. Don't leave a heavy page (a long chat, the home page's video wall) open
while you wait for something. After an unclean stop Chromium shows a "Restore pages?" bubble
at the top right. Never click **Restore**. The bubble covers the account menu, so `status.py`
reports `credits_left: null` until it is closed: click its X (`xdotool mousemove --sync 1405
111 click 1` on `:90`), then run `status.py` again.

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
  [`scripts/`](scripts/) here, except `code_from_comment.py`, which runs on the runner. Nothing on
  the Pi is version-controlled, so change both together and compare with `sha256sum`. Deploy with
  `cd .claude/skills/higgsfield/scripts && scp cdp.py hf.sh shot.py sign_in.py status.py "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME:higgsfield/"`.
- **Profile:** `~/.config/higgsfield-chromium` and only that one (about 140 MB after the
  first session). PID files and logs go in `~/higgsfield/run/`.

| Script | What it does |
| --- | --- |
| `hf.sh start [URL]` / `stop` / `status` / `shot OUT.png` | Preflight checks, then Xvfb `:90` and Chromium with DevTools on `127.0.0.1:9222`. `stop` uses CDP `Browser.close`, a clean shutdown that writes the cookie store (a SIGKILL can lose the session). `shot` is a raw screenshot, for your eyes only. |
| `cdp.py` | `url`, `nav URL`, `text`, `inputs`, `clickables [FILTER]`, `box`/`click SELECTOR [TEXT]`, `type-stdin SELECTOR`, `key`, `close`. Reads the page over CDP, clicks and types through xdotool. It prints e-mail addresses as `<email>`, and `type-stdin` prints only a length and whether the field now holds the right value. |
| `sign_in.py` | The sign-in below. `--code` types the e-mailed code. |
| `status.py [--wait N] [--no-credits]` | Signed in or not, the Clerk session's expiry and, while a sign-in waits on the e-mailed code, `code_expires_at`, all read from `window.Clerk`. If signed in, it also prints `{"credits_left": …, "plan": …}` from the account menu (see [Signed in](#signed-in)). |
| `shot.py OUT.png [--crop WxH+X+Y]` | Screenshot with e-mail addresses, filled-in fields, password fields and the account's identity blacked out. It finds that identity on the page itself: Clerk's e-mail and Higgsfield's own username. Use this for anything you post. |
| `code_from_comment.py ISSUE --since T --until T` | **Runs on the runner.** Waits for Sterling's reply holding the code, pipes it to `sign_in.py --code` and deletes the reply (step 3 below). |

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
  the browser's own toolbar, which the DOM-based redaction can't see and which shows the
  username on the profile page. Delete screenshots from the Pi's `/tmp` when you're done.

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

   1. Run `status.py --no-credits`. Its `code_expires_at` is when the code stops working; the
      code was sent 10 minutes before. Have the comment and the poller (sub-steps 2 and 3)
      ready before you run `sign_in.py`, because the clock starts when it submits the password.
   2. Post a **new** comment, not an edit of the tracking comment, because only a new comment
      notifies Sterling. Something like: "@sgbaird At the code screen. Reply with **only the 6
      digits** from the **newest** Higgsfield e-mail, sent HH:MM:SS UTC, and leave out the
      `@claude` tag. It expires at HH:MM:SS UTC." Each sign-in sends two codes a few seconds
      apart (see the flow below), and only the newest works. Give its send time, and say that
      older e-mails won't work. (`claude.yml` ignores comments by bots, so the tag in your own
      comment starts nothing.)
   3. Wait in one foreground Bash call. Start `--since` at the code's send time, so a reply that
      beats your comment still counts, and set `--until` a few seconds before `code_expires_at`:

      ```bash
      python3 -u .claude/skills/higgsfield/scripts/code_from_comment.py <issue> \
        --since 2026-11-30T12:23:36Z --until 2026-11-30T12:33:30Z
      ```

      It accepts only replies **by `sgbaird`**, pipes the code straight to the Pi so it never
      reaches the terminal or the Actions log, and then deletes the reply. It masks every digit
      in `sign_in.py`'s output, because the code screen draws each digit in its own box and an
      error message read from the dialog could hold them. It's Python rather than a shell loop
      because the harness can block `sleep` in foreground Bash calls. Afterwards, edit your
      ready comment to say the code was used and the reply deleted.
   4. Confirm `"signed_in": true` with `status.py`. If no code arrived in time, run `hf.sh stop`
      and say so. If the code was rejected because it came from an older e-mail, you may ask
      once more for the newest one while it is still valid, since that sends no new e-mail.
      Otherwise don't restart the sign-in on your own, because each attempt e-mails two more
      codes.

   First used 2026-11-30 ([#442](https://github.com/vertical-cloud-lab/byu-vcl/issues/442)).
   The code was sent at 12:23:41 UTC and the ready comment went up at 12:23:53. Sterling replied
   at 12:24:10, and the profile was signed in by 12:24:19.

   Without a run, Sterling can do it from a terminal on the lab tailnet: `hf.sh start`,
   `ssh -t … sign_in.py` (prompts for e-mail and password), `ssh -t … sign_in.py --code`
   (prompts, no echo), `hf.sh stop`.
4. **Persistence:** after signing in, run `hf.sh stop`, then `hf.sh start https://higgsfield.ai/`
   and `status.py`. It should still say signed in. Record `session_expires_at` here; it says
   how often a person will have to enter a code.

**Current session: signed in 2026-11-30 12:24 UTC, `session_expires_at` 2026-12-30T12:24:15Z.**
It survived a clean `hf.sh stop` / `start` as the same session. Higgsfield gives Clerk sessions a
**30-day** lifetime, where Clerk's default is 7. Clerk's `abandonAt` is in 2094, so there is no
inactivity timeout, and the 30 days don't stretch with use. Plan on a person entering a code
about once a month. A run on or after 2026-12-30 12:24 UTC will find `"signed_in": false` and
has to go through steps 2–3. Sterling has to be able to reply within 10 minutes, so make sure
he is before starting a sign-in. Update this paragraph after each sign-in.

A sign-in that was left waiting stays on the Clerk client. A fresh launch then shows
`"sign_in_status": "needs_second_factor"` while `signed_in` is false, and once 10 minutes have
passed its code has expired. `sign_in.py` starts a new sign-in over it, which worked on
2026-11-30.

What the flow looks like (selectors confirmed 2026-11-30, including `--code` with a real code):

- **No "Sign in" link.** The header's **Get started** button opens the dialog. On a new
  profile a cookie banner comes first; `sign_in.py` clicks **Reject Advertising Cookies**,
  and the profile remembers that.
- **Dialog:** Google / Apple / ChatGPT / Microsoft / SSO buttons, then `input[name='email']`
  (`type=email`). Its submit button, **Continue with Email**, **e-mails a code at once**
  (first factor `email_code`). Higgsfield's UI always does this, so each sign-in sends two
  codes, and the first one goes unused.
- A Cloudflare Turnstile **"Verify you are human"** box (inside `#clerk-captcha`) appears
  while the button says "Sending code…". On 2026-11-30 it **passed by itself**, with no click:
  in about a minute the first time and in about 16 s the second. `sign_in.py` waits up to 3
  minutes, then stops (exit 12). Don't click it in a loop, and don't try to get around it.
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

### Signed in

Confirmed on 2026-11-30:

- The header's avatar is `button[aria-label="Account menu"]`. **Hovering** over it opens the
  account menu, a `[role=dialog]` holding the username, the plan (**Plus Plan**),
  **Credits: "1,210 left"**, Top-up credits, View profile, Manage Account, …, **Sign Out**. The
  menu closes again after about 2 s, even with the pointer still on the avatar. `status.py`
  reads the balance and the plan from it and prints nothing else. It works on the home page.
  On `/asset/all` the hover didn't open the menu.
- **Don't click the avatar.** That opens the account's profile page, `/@<username>`, and the
  username then shows in the URL and the tab title.
- **Never click Sign Out.** It ends the 30-day session, and the next sign-in needs a code from
  Sterling.
- The username is Higgsfield's own handle. It isn't derived from the e-mail, and Clerk's user
  record has no username or name. Treat it like the e-mail and don't post it.
- A promo on the home page said the account had been granted 60 free Seedance 2.5 seconds and
  10 free credits, expiring 7 days later.

**Screenshots and the account's identity.** The code step shows the e-mail address split
across two spans (local part, then `@domain`), so a per-text-node redaction misses half of it.
`shot.py` handles that case. It also blacks out the username, which it finds on the page in
`/@<username>` links (the account menu's View profile is one) and in the profile page's path.
Here is the account menu as `shot.py` saw it, cropped:
[`img/2026-11-30-account-menu.png`](img/2026-11-30-account-menu.png). `hf.sh shot` doesn't
redact anything, so never post its output. Never take a screenshot while the form is filled
in, even with `shot.py`. **This repo is public**: look at every image before you commit it.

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

## Unreal Engine on the GPU Harness

Higgsfield's **GPU Harness** (launched around 2026-11-13) rents a cloud GPU desktop through
`/gpu` in **Supercomputer** (`higgsfield.ai/supercomputer`, in the signed-in browser on the Pi).
Its agent can install Unreal Engine 5, Blender, Houdini, Nuke or DaVinci Resolve on it.

- **Billing** is per second from plan credits: about 71 credits/hour on an L40S up to about
  197 on a B300 (vendor figures, 2026-11). The machine shuts itself down after 10 minutes
  idle. The L40S and RTX PRO 6000 are the ones meant for rendering. Post an estimate under
  the credit rules above, and shut the machine down as soon as a render finishes. Unlimited
  and free-generation pools don't apply to Supercomputer.
- **Blender needs no account.** Use it unless Unreal clearly adds something.
- **Unreal needs an Epic Games account.** Use the lab's dedicated one (`EPIC_EMAIL`,
  `EPIC_PASSWORD`, `EPIC_TOTP_SEED`, made 2026-11-30 for this alone). Its 2FA is an
  authenticator app, so generate the 6-digit code yourself instead of asking anyone.
- **Credentials:** type them into the Epic sign-in form **on the remote desktop**, through
  the streamed desktop view with `xdotool type --file -` fed over ssh stdin, the same way
  `sign_in.py` does. **Never paste them into the Supercomputer chat**, where they would
  sit in Higgsfield's chat history. If the chat is the only route, stop and ask Sterling.
- **Epic's sign-in does not work on the rented computer or on the Pi. Don't start it.** Epic
  shows a human check on every route (Cloudflare's "Verify you are human", then an hCaptcha
  picture puzzle once the e-mail is in), and only a person may solve those: never click or work
  around one. On 2026-12-01 (issue 444) Sterling solved them himself on the rented computer's
  desktop, three times, and Epic answered "Incorrect response. Please refresh the page." each
  time: it judges the browser's datacenter address, not the answers. A puzzle also closes by
  itself after about 2 minutes. No password or code has ever been typed on a rented computer.
- **How the engine gets there instead: a download link from a person's own browser.** Ask
  Sterling, in a **new** comment so he is notified, to sign in at
  `https://www.unrealengine.com/en-US/linux` on his own computer with the lab's Epic account,
  start the newest Linux download, copy its link from the browser's download list, cancel the
  download, and paste the link into the Supercomputer chat (not into a public thread). The
  link is pre-signed, needs no account and lasts under an hour. The `/gpu` agent fetches it with
  `aria2c -x 8 -s 8` (37 GiB in under 8 minutes on 2026-12-01) and unpacks it (16 minutes,
  72 GB). An engine unpacked into `/workspace` has been there again on the next rental, so
  check for it before asking anyone for a link. Only `/workspace` is kept: the `ue4` user's
  home folder, where the editor put its shader cache, was gone on the next rental, which cost
  6 minutes of compiling again.
- **Driving the rented computer.** The `/gpu` agent rents it after a click on **Run** in its
  *Approve GPU launch* card (an RTX PRO 6000 with 16 vCPU and 64 GiB: 112.32 credits an hour
  on 2026-11-30 and 2026-12-01; find the button by the text `/min`, because its label has a
  line break in it; **read the card before clicking**: on 2026-12-01 a second rental's card
  came up with an L40S selected, at 1.183 a minute, where the RTX PRO 6000 had been asked
  for, and the card's **Next GPU** button had to be clicked until the name and the 1.633 a
  minute were right), runs commands you send in the chat, and, asked for it, puts a read-only
  file server for `/outputs` (and a noVNC desktop) behind basic auth on `trycloudflare.com`
  tunnels, with the links and logins in the chat. byu-vcl's `lpbf-videos/unreal/runner/` has
  what worked: `send.sh` (one message and its reply, the Pi's browser open only for that),
  `chat_creds.py` (the links and logins into private files, never the terminal), `results.sh`
  and `follow.py` (read results, logs and frames over HTTP, so a long render needs neither the
  agent nor the Pi), and `desktop.py` for the noVNC desktop (its VNC server took two viewers
  at once, so a person and the run can both be on it). The repo's scripts reach the computer
  as `curl …/<full commit hash>/…`: GitHub will not serve an abbreviated hash to a `git fetch`.
- **Before typing into the chat, check that the page is the chat.** On start-up a promotion
  covers Supercomputer and swallows clicks: press Escape, click the chat's name in the side
  bar, and check that the address is `/supercomputer/<id>` before typing. Typed into the home
  page's box, a message starts a **new** chat with a new agent, which may rent another computer.
- **It does not pause by itself while anything of yours runs.** By the agent's account the
  10-minute auto-pause looks for a free GPU and nothing but system processes, twice in a row;
  a desktop's browser counts as a process. Ask the agent to stop the computer, and check the
  GPU history afterwards.
- **`/workspace` is kept between rentals** of the same kind of computer, contrary to what
  the agent first said: on 2026-11-30 the second rental found the first one's files there,
  owned by the first one's user. So an engine unpacked into `/workspace` should survive a
  stop; the browser profile and the desktop do not.
- **The code:** pipe it the same way, without printing it:

  ```bash
  python3 - <<'PY' | ssh "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME" 'xdotool type --delay 120 --file -'
  import base64, hmac, hashlib, os, struct, time
  k = base64.b32decode(os.environ["EPIC_TOTP_SEED"] + "=" * (-len(os.environ["EPIC_TOTP_SEED"]) % 8))
  h = hmac.new(k, struct.pack(">Q", int(time.time()) // 30), hashlib.sha1).digest()
  o = h[-1] & 15
  print(f"{(struct.unpack('>I', h[o:o + 4])[0] & 0x7fffffff) % 1000000:06d}", end="")
  PY
  ```

  Generate it right before typing; a code lasts 30 seconds. Set `DISPLAY=:90` on the Pi
  side if your shell doesn't have it.
- **Nothing signs in to Epic on the rented computer** (see above), so there is no login to carry
  over. The person who fetches the link accepts the Unreal Engine EULA on Epic's site.
  Educational use is free.
- **Transfers:** move scenes in and renders out the way the harness documents, and record
  the route that works here. Don't upload anything from this repo's private sources.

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
