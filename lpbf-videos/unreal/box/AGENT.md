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
   to any account. If a step needs an Epic Games sign-in, say so and wait: the operator types it into the remote
   desktop, never into this chat.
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
find `W` themselves. `B` is `W/lpbf/byu-vcl/lpbf-videos/unreal/box`. Nothing under `W` survives a stop, so results
are also copied to `/outputs/lpbf` by `encode.sh`.

## What worked on 2026-11-30

Steps 1 and 3 ran as written on an RTX PRO 6000 computer. For step 2 the agent, asked for it, put a browser
desktop on the computer (noVNC behind a login, through a tunnel) with Chrome open on Epic's Linux page, and sent
the link, login and password in the chat. Epic then showed that computer a human check, so step 2 stopped there.
The same afternoon Epic showed the lab's own browser (a residential BYU address) an hCaptcha challenge once the
e-mail was entered, so a person clicks the check on this computer's desktop.

## Steps

The operator sends these one at a time, with `REF` (a commit) and the bundle URLs filled in.

1. **Set up** (packages, the scripts, the Unreal project; prints the CPU, memory, disk and GPU):

   ```bash
   curl -fsSL https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/REF/lpbf-videos/unreal/box/setup.sh | bash -s -- REF
   ```

2. **Unreal Engine 5** (Linux build). Bring up a browser desktop on the computer (noVNC behind a login, through a
   tunnel) with Chrome open on https://www.unrealengine.com/en-US/linux, and send its link, login and password.
   Before starting Chrome, make the desktop user's `~/Downloads` a symlink to `W/downloads`, so the engine's zip
   (about 30 GB) lands on the big disk. Do not click anything on that desktop, do not download or install the
   engine yourself, and do not start an editor or Pixel Streaming. A person clicks Epic's human check there and the
   operator signs in and downloads Epic's Linux zip. Then run `bash B/engine.sh W/downloads/Linux_Unreal_Engine_5.x.y.zip`,
   wait for `status.sh` to show `engine: finished, exit 0`, and run `bash B/engine.sh`.

   **Results.** Also serve `/outputs/lpbf` read-only over HTTP (for example `python3 -m http.server` bound to
   127.0.0.1, behind basic auth) through the same kind of tunnel, and send that link, login and password too, so
   the operator can download finished videos directly instead of through this chat.

3. **Bundles:** `bash B/fetch.sh URL [URL ...]`

4. **Build** one scene: `bash B/build.sh NAME [options]`, then `bash B/status.sh` every minute or two until
   `build_NAME: finished`. The first build compiles shaders and is the slow one.

5. **Render** it: `bash B/render.sh NAME [--tag TAG]`, then `bash B/status.sh` until `render_NAME: finished`.

6. **Encode:** `bash B/encode.sh NAME [--tag TAG] [--stills]`. Results are in `W/lpbf/out`.

7. **Hand the results over:** `encode.sh` copies them to `/outputs/lpbf`. Send the files the operator names from
   there as downloads in this chat.
