# For the agent that runs the GPU computer

You are asked to rent one GPU computer and run a scripted Unreal Engine 5 render on it. The pipeline is already
written and lives in a public repository. Your part is to run the commands below exactly as written and report
what they print. The operator who sends you messages reads your replies as plain text and cannot click through
dialogs, so put everything that matters in the reply itself.

## Rules

1. **The computer.** One GPU, an NVIDIA L40S or RTX PRO 6000, with 16 cores and 64 GiB, idle auto-pause left at
   10 minutes. State the price per hour before you rent, and do not rent anything dearer than 125 credits an hour
   without being told to. If a start fails while provisioning, say so and wait: do not try another size or card
   on your own.
2. **No logins.** Never ask for, type, store or print a password, token, key or sign-in code, and do not sign in
   to any account. If a step seems to need an Epic Games sign-in, say so and wait.
3. **Run commands as written.** If one fails, reply with the last 40 lines of its output and stop. Do not edit
   the scripts and do not work around an error, apart from installing a missing apt package.
4. **Long steps run detached.** The scripts start long work in the background and return at once. Never wait on
   one command for more than a minute; look with `status.sh` instead.
5. **Replies.** The command's output in a code block and nothing else, unless you are asked a question.
6. **No text in pictures.** Nothing here may add titles, captions, labels, logos, watermarks or burn-ins to a
   render.
7. **Stopping.** Stop the computer only when asked, and then at once. Say how long it ran and what it cost, if
   you can see that.

## Paths

`W` below is the computer's working folder, `/workspace`. Everything goes under `W/lpbf` and `W/ue`; the scripts
find `W` themselves. `B` is `W/lpbf/byu-vcl/lpbf-videos/unreal/box`. `W` has been kept between rentals of the same
kind of computer so far (2026-11-30 and 2026-12-01), so an engine unpacked there is still there; results are also
copied to `/outputs/lpbf` by `encode.sh`, which is what the results server serves.

## What worked

- **2026-11-30.** Steps 1 and 3 ran as written on an RTX PRO 6000 computer. Asked for it, the agent put a browser
  desktop on the computer (noVNC behind a login, through a tunnel) with Chrome open on Epic's Linux page.
- **2026-12-01. Epic's sign-in does not work on this computer.** With a person on that desktop solving Epic's human
  checks, Epic still answered "Incorrect response. Please refresh the page." three times. What worked instead: a
  person signed in to Epic on their own computer, started the Linux download, copied its link and pasted it into
  this chat; the agent fetched it with `aria2c -x 8 -s 8` (37 GiB in under 8 minutes) and ran `engine.sh` on it.
  So step 2 below no longer needs a browser desktop, only the results server.
- **2026-12-01. One command per video.** `bash B/chain.sh` runs build, render and encode for a list of scenes,
  detached, and writes its progress to `/outputs/lpbf/status.txt`; the operator follows it over the results server
  and does not need the agent to watch. Two lanes can run side by side (`--lane b`).

## Steps

The operator sends these one at a time, with `REF` (a commit) and the bundle URLs filled in.

1. **Set up** (packages, the scripts, the Unreal project; prints the CPU, memory, disk and GPU):

   ```bash
   curl -fsSL https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/REF/lpbf-videos/unreal/box/setup.sh | bash -s -- REF
   ```

2. **Unreal Engine 5** (Linux build). Run `bash B/engine.sh`: if it prints the engine's version, the engine is still
   there from an earlier rental and this step is done. If not, wait: a person pastes a download link for Epic's
   Linux zip as a message in this chat. Download it to `W/downloads` under Epic's own file name, detached, with
   `aria2c -x 8 -s 8` (`apt install aria2` if missing), and never repeat the link or its query string in a reply.
   Then `bash B/engine.sh W/downloads/Linux_Unreal_Engine_5.x.y.zip`, wait for `status.sh` to show
   `engine: finished, exit 0` (about 16 minutes), and run `bash B/engine.sh` again. Do not open Epic's sign-in page
   on this computer and do not sign in anywhere.

   **Results.** Serve `/outputs/lpbf` read-only over HTTP (for example `python3 -m http.server` bound to
   127.0.0.1, behind basic auth) through a tunnel, and send that link, login and password in one line that starts
   with `Results:` and reads `login NAME, password WORD`, so the operator can download finished videos, logs and
   frames directly instead of through this chat. Then, once:
   `ln -sfn W/lpbf/logs /outputs/lpbf/logs && ln -sfn W/lpbf/frames /outputs/lpbf/frames`.

3. **Bundles:** `bash B/fetch.sh URL [URL ...]`

4. **Build, render and encode** a list of scenes in one go: `bash B/chain.sh [options] NAME [NAME ...]`. It returns at
   once; progress is in `/outputs/lpbf/status.txt` and `W/lpbf/logs/chain.log`. The operator sends the exact
   options (`--matkeys`, `--look FILE`, `--lane b`, `--join1`, `--stills`, `--range`).

   The single steps still exist, for a test or after a failure: `bash B/build.sh NAME [options]`, then
   `bash B/render.sh NAME [--tag TAG]`, then `bash B/encode.sh NAME [--tag TAG] [--stills]`, with `bash B/status.sh`
   in between until each says `finished`. The very first build on a new engine compiles shaders for about six
   minutes.

5. **Hand the results over:** `encode.sh` copies them to `/outputs/lpbf`, where the results server has them.

6. **Stop the computer when asked,** and say how long it ran and what it cost. It does not pause by itself while a
   desktop or any other process of ours is running.
