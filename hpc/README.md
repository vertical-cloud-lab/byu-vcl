# BYU supercomputer (ORC) from this repo

A gated Claude job with an open SSH connection to BYU's Office of Research Computing, ported from
[`sparks-baird/matsci-opt-benchmarks`](https://github.com/sparks-baird/matsci-opt-benchmarks), where the same job runs
(issue [#519](https://github.com/vertical-cloud-lab/byu-vcl/issues/519)). It gives this repo ORC's GPUs and CPU
nodes for the smoke test, the twin's round 6 plans and (a draft) PR 488's Unreal renders. Only Sterling can start
it, and it waits for his approval. The session gets an open connection and never the password.

The handle is `claude-orc` after the at-sign, in place of the plain one. This repo names it in words only: the
job's own `contains()` checks in the workflow are the one place it is written out.

## How a session goes

1. Sterling comments with the ORC handle (it takes `+<model>` and `:<effort>` like the plain one) on an issue or
   PR. The plain job's `if:` skips any text containing it, and the `claude-orc` job runs only when the sender is
   `sgbaird`.
2. The run waits in the `byu-rc` environment until he approves it (the run's page → **Review deployments**, or
   GitHub Mobile). One ORC session runs at a time; a second ping waits for the first to end.
3. **Connect to ORC** ([`.github/scripts/orc_connect.py`](../.github/scripts/orc_connect.py)) posts a comment
   asking him for the current 6-digit code from his ORC authenticator app. Then it checks the thread every
   2 seconds for a comment from him, new or edited, holding just the code. It logs in with that code and the
   environment's password (`ssh -fN -o ControlMaster=yes orc`, answered by
   [`orc_askpass.sh`](../.github/scripts/orc_askpass.sh), with `NumberOfPasswordPrompts 1`). If ORC refuses the
   code, the comment says so and he edits his with a fresh one. Each code is tried once. With no accepted code in
   15 minutes the job fails, and nothing retries it. Reply in the conversation, not as a review comment, and
   leave the handles out of the reply.
4. **Drop root access**: ptrace limited to root, Docker stopped, sudo removed. The runner process still holds the
   job's secrets in memory, and nothing in the session can read it.
5. **Run Claude Code**, with the task from the triggering comment and a prompt saying the connection is open. It
   runs `ssh orc 'bash -lc "..."'`, mostly `bash ~/byu-vcl/hpc/byu_rc/orc.sh ...` ([`byu_rc/README.md`](byu_rc/README.md)),
   and follows "BYU supercomputer (ORC)" in [`CLAUDE.md`](../CLAUDE.md#byu-supercomputer-orc). `show_full_output`
   and `display_report` stay off, because the log is public and the session's output has ORC paths and job ids.
6. **Close the ORC connection** (`ssh -O exit orc`), always.

## Files

| Path | What |
|---|---|
| [`ci/claude.yml`](ci/claude.yml) | **This repo's whole `.github/workflows/claude.yml`** with the job added, for a person to move into place (the Claude app can't write `.github/workflows/`). The diff against the live file is one comment line and one `if:` line in the plain job, and the `claude-orc` job at the end |
| [`../.github/scripts/orc_connect.py`](../.github/scripts/orc_connect.py) | The connect step: asks for the code, logs in, leaves the master connection (`Host orc` in `~/.ssh/config`) |
| [`../.github/scripts/orc_askpass.sh`](../.github/scripts/orc_askpass.sh) | `SSH_ASKPASS` helper: the code for the verification prompt, the password for the password prompt, nothing else |
| [`../.github/scripts/orc_known_hosts`](../.github/scripts/orc_known_hosts) | `ssh.rc.byu.edu`'s host keys (`StrictHostKeyChecking yes`) |
| [`../.github/scripts/claude_tag.sh`](../.github/scripts/claude_tag.sh) | The model selector, as a script that reads the ORC handle as well as the plain one |
| [`byu_rc/`](byu_rc/README.md) | `orc.sh {setup\|smoke\|submit\|status\|fetch}` and the Slurm jobs: the smoke test, the twin's plans, the LPBF render |

## What changed from matsci-opt-benchmarks

The upstream files are its `main`'s `.github/workflows/claude.yml` (job `claude-orc`) and `.github/scripts/`, its
`CLAUDE.md` section "BYU supercomputer (ORC)", and `scripts/crabnet_hyperparameter/byu_rc/`, which is on its
`claude/byu-rc-rerun` branch, not on `main`.

- **The workflow** keeps this repo's version whole: the seat pool, the model selector, the Fable and allowance
  retry, the vcl-bot rules and the other gated handles' exclusions. Added: the ORC handle in the plain job's
  exclusions, and the `claude-orc` job with upstream's gates unchanged (only `sgbaird`, the `byu-rc` environment,
  `concurrency: claude-orc`, no retry, the connection always closed). Differences in the job:
  - Its checkout is **the default branch, whatever the event**. Upstream checks out the event's ref, which for a
    review comment is the PR's merge commit, so a PR could change `orc_connect.py` and run it with the password.
    The action still checks out the thread's branch for the session.
  - `--thinking-display summarized`, as this repo's plain job has.
  - One token (`CLAUDE_CODE_OAUTH_TOKEN`), as in this repo's other gated workflows, not the seat pool.
- **`orc_connect.py`** copies the known hosts to `~/.ssh/orc_known_hosts` (the session's branch checkout could
  replace the repo's copy). The comment it posts when no code is accepted now says "Start a new ORC session"
  instead of naming the handle.
- **`claude_tag.sh`** comments name the handle in words. Only the new job uses it: the plain job keeps its inline
  parser, so its diff stays small.
- **`orc_askpass.sh`, `orc_known_hosts`**: unchanged. The host keys were not checked against ORC from here (no
  contact). If ORC changes them, the connect step fails on host key verification, and the file needs the new keys.
- **`CLAUDE.md`**: the section, rewritten for this repo, plus the two secrets in the inventory.
- **`byu_rc/`**: upstream's shape (`orc.sh` with settings from the environment, `submit` that resubmits what isn't
  queued, the A100 `EXCLUDE`, the queue and array limits) for this repo's workloads, plus a runner-side `fetch` and
  a `pack` that scrubs home paths and the username.

## What Sterling does, in order

1. **Create the environment.** Settings → Environments → New environment `byu-rc`:
   - *Required reviewers*: you, alone. Leave *Prevent self-review* off, since you approve your own runs.
   - *Allow administrators to bypass configured protection rules*: off.
   - *Deployment branches and tags*: *Selected branches and tags* → `main`, as for this repo's other environments.
     A workflow pushed on another branch then can't read the secrets. Reviews and review comments run on
     `refs/pull/<n>/merge` and are refused under that rule, so start sessions from issue or PR conversation comments.
2. **Add its two secrets** (environment secrets of `byu-rc`, not repo secrets, so the plain job can't read them),
   the same names as in matsci-opt-benchmarks: `BYU_HPC_USERNAME` (your ORC username) and `BYU_HPC_PASSWORD` (your
   ORC password). The verification code is never stored: you post it each time.
3. **Merge this PR, then move the workflow into place** in a commit of your own on `main`:
   `cp hpc/ci/claude.yml .github/workflows/claude.yml && git rm hpc/ci/claude.yml`. Diff it first:
   `git diff --no-index .github/workflows/claude.yml hpc/ci/claude.yml`. If `claude.yml` has changed on `main`
   since this PR, port the three changes onto it instead. The job's connect step runs `.github/scripts/` from
   `main`, so merge before the first session.
4. **Ping** the ORC handle with "run the smoke test" on any issue (this one will do), approve the run, and reply
   with the code when it asks. The first session clones this repo on ORC and runs `orc.sh setup smoke` (PyTorch
   and Blender downloads, minutes), then `orc.sh smoke`, waits for both halves (test QOS), fetches the results into
   `hpc/byu_rc/results/smoke/` and commits them. The Vulkan line of that result decides whether the Unreal render
   (section 3 of `byu_rc/README.md`) is worth setting up.

Nothing is needed in the tailnet policy: the job doesn't join the tailnet.

## For digital-alloy-lab

The same port works there. Change the clone URL in `orc.sh` (`ensure_repo`, and the README's clone line) and
`ORC_REPO_PATH` if the clone lives elsewhere. Rewrite the CLAUDE.md section for that repo's workloads. Create its
own `byu-rc` environment and secrets, and add the handle to the exclusions in that repo's `claude.yml`.
`orc_connect.py`, `orc_askpass.sh`, `orc_known_hosts` and `claude_tag.sh` carry over as they are.

## Not covered

- **Running it.** Nothing here has touched ORC: no account, secret or environment was created, and the jobs,
  `orc.sh` and the connect step have not run there. The parts testable on a runner were tested: the tag parser on
  the ORC handle, the helper on tier 1b's plan and on tier 1's real GP check records, scrubbing, the hours
  arithmetic, and Blender 5.2.5's headless script.
- **ORC's rules** were not looked up again (as asked). The limits and policies quoted come from matsci-opt-benchmarks'
  README, which cites ORC's documentation.
- `.github/scripts/dispatch_claude.py`'s `BLOCKED_TAGS` doesn't list the ORC handle (that would write it out once
  more). A child ping holding it starts nothing either way: the gated job needs sgbaird as the sender, and the plain
  job skips it.
