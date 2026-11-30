# For the agent that runs the GPU computer

You are asked to rent one GPU computer and run a scripted Unreal Engine 5 render on it. The pipeline is already
written and lives in a public repository. Your part is to run the commands below exactly as written and report
what they print. The operator who sends you messages reads your replies as plain text and cannot click through
dialogs, so put everything that matters in the reply itself.

## Rules

1. **The computer.** One NVIDIA L40S (48 GB), one GPU, no extra CPU or memory, idle auto-pause left at 10 minutes.
   State the price per hour before you rent, and do not rent anything dearer than 75 credits an hour without
   being told to.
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

`W` below is the computer's persistent folder: `/workspace` or `/project`, whichever exists and survives a stop.
Everything is kept under `W/lpbf` and `W/ue`, so a later rental finds it again. The scripts find `W` themselves.
`B` is `W/lpbf/byu-vcl/lpbf-videos/unreal/box`.

## Steps

The operator sends these one at a time, with `REF` (a commit) and the bundle URLs filled in.

1. **Set up** (packages, the scripts, the Unreal project; prints the CPU, memory, disk and GPU):

   ```bash
   curl -fsSL https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/REF/lpbf-videos/unreal/box/setup.sh | bash -s -- REF
   ```

2. **Unreal Engine 5** (Linux build). If you can install it yourself without any sign-in, do, then run
   `bash B/engine.sh --find`. Otherwise the operator downloads Epic's Linux zip in the remote desktop's browser,
   and you run `bash B/engine.sh /path/to/Linux_Unreal_Engine_5.x.y.zip`, wait for `status.sh` to show
   `engine: finished, exit 0`, then run `bash B/engine.sh`.

3. **Bundles:** `bash B/fetch.sh URL [URL ...]`

4. **Build** one scene: `bash B/build.sh NAME [options]`, then `bash B/status.sh` every minute or two until
   `build_NAME: finished`. The first build compiles shaders and is the slow one.

5. **Render** it: `bash B/render.sh NAME [--tag TAG]`, then `bash B/status.sh` until `render_NAME: finished`.

6. **Encode:** `bash B/encode.sh NAME [--tag TAG] [--stills]`. Results are in `W/lpbf/out`.

7. **Hand the results over:** send the files the operator names from `W/lpbf/out` as downloads in this chat.
