# Claude Duet vs. Claude Code on GitHub Actions

Research for [issue 561](https://github.com/vertical-cloud-lab/byu-vcl/issues/561), 2026-12-11. Sources are
Anthropic's own pages, three YouTube videos (transcripts read with headed Chromium on the CubXL Pi), Reddit
(r/ClaudeDuet, r/ClaudeAI, r/ClaudeCode), the Hacker News launch thread, and reviews. No one in the lab has used
Duet, so everything about it here is secondhand.

## What Duet is

- **A separate app** (iOS, Android, macOS, and the web at `claude.ai/duet`), not a mode of the Claude app.
  It was announced 2026-10-21 as a US waitlist research preview and
  [left preview on 2026-12-10](https://claude.com/resources/articles/claude-duet-waitlist-lifted): it is now
  included in Pro, Max, Ultra and Team plans in 153 countries (not the EEA, UK or Switzerland), with an
  Enterprise private beta.
- **It messages you first.** A morning brief, then check-ins on your connected apps "every few hours", and a
  message only when something needs you. Per the [help center](https://support.claude.com/en/articles/17631495-get-started-with-claude-duet),
  you can also ask it for reminders and routines ("a weekly commitments list").
- **It runs on its own cloud computer** with its own browser, so your phone and laptop can be off. You can watch
  the browser, take it over and hand it back. The Mac app adds computer use on your own machine.
- **It uses your Claude account**: memory, skills, plugins and connectors carry over (the product page says
  15,000+ connectors and plugins). It can start Claude Code sessions and projects and message them "without a
  permission card each time". Auto mode reviews each of those messages.
- **It asks before it acts**: approval cards with a recommendation for sending, paying, signing or deleting.
  Standing "Rules" can let it skip the card for some steps, such as posting in a given Slack channel. Some
  actions are never allowed, such as trading securities or moving money between accounts. Scheduled routines
  "won't always ask first".
- **Opus 5.5 by default.** Max, Ultra and most Team Premium seats can switch to Fable 5.2 or set the effort.
- **It draws on your plan's limits.** The brief and check-ins count against the weekly limit only, and they
  pause when you hit it.

## What's special about it, and what isn't

Underneath, Duet is an agent on a cloud VM with a scheduler, a memory store, connectors and a browser. That is
roughly what this repo already runs on GitHub Actions. The HN launch thread
([item 50186037](https://news.ycombinator.com/item?id=50186037), 568 points, 539 comments) argued about exactly
this. One side: "But this can all be done using routines, built into Claude Code." The other: "the UX of
interacting with that as a personal assistant is obviously terrible." One commenter said they'd been "running
most likely a proto version of this using Claude code and cron jobs". Another wrote: "just tell them to maintain
a markdown file with state and check stuff in the background and react to it. How do you think these PAs are
implemented internally? Pretty much like that."

What Anthropic adds on top of an agent plus cron:

1. **Push, triage and a phone.** The product is deciding *what can wait*. The official video credits Opus 5.5
   with "the discernment and judgment around when to be proactive". Anthropic and reviewers both say it
   sometimes misjudges urgency. The notification settings are on/off switches for the brief and for check-ins, plus
   quiet hours, and the brief arrives when quiet hours end.
2. **One thread, channels, Tasks and Make.** The main thread orchestrates. A channel is a named topic with its
   own chat, tasks and notes, and all channels share one memory. Tasks is a to-do list you can steer step by
   step. Make holds deliverables such as decks, dashboards and models.
3. **Credential isolation that GitHub Actions doesn't have.** Per the
   [safety page](https://claude.com/resources/articles/claude-duet-safety-privacy-and-security), credentials
   "never enter the machine where the agent works". A proxy outside the VM swaps in the real value as each
   request goes out. Passwords typed into the app are encrypted with a single-use key. Purchases go through a
   one-time card from a wallet such as Link, locked to one merchant and amount. By contrast, in our `claude.yml` every secret
   is in the Claude step's environment, and only CLAUDE.md rules keep it from being printed.
4. **Classifiers around the actions.** The Claude Code auto-mode classifier, extended for Duet, checks each
   important action. A separate classifier blocks "never share" data such as card numbers and government IDs
   from outgoing messages.
5. **Partner integrations:** Link, Shop Pay and 1Password. **The connectors themselves are not special.** They
   are the same claude.ai connectors and plugins any Claude surface uses, and switching one off in Duet switches
   it off in Claude too. Duet has no GitHub-specific integration; the announcement never mentions GitHub.

## Custom instructions?

There is no system prompt you can edit. Anthropic ships its own, which the announcement calls a "safety system
prompt". You shape Duet in these ways:

- **Memory.** Reviewers recommend opening with an interview: "interview me until you understand everything going
  on, my goals, my priorities", including where each kind of information lives. Feedback is remembered
  "the way you would to a colleague".
- **Settings › Rules and instructions**: standing rules for what it may do without asking.
- **Channel purpose**: each channel gets a name and a purpose. (An r/ClaudeDuet thread asks how to give each
  channel its own goal, so this is still rough.)
- **Skills**, but only ones saved to your claude.ai account. "The skill settings in your Claude Code folders on
  your computer don't come over automatically" (Nate Herk's 23-minute walkthrough, 2026-12-10).
- **Notification settings** and "writing in your style".

The same walkthrough warns that with rules like "never buy anything" or "keep every order under $X", "you are
still kind of making the permission layer be a prompt". The hard limit is the one-time card, a tool-level
control. That is the same distinction CLAUDE.md draws between written rules and environment approvals.

## What users report

- **Usage is the top complaint.** "Yesterday I made 3 dashboards with Duet and it spent over 70% of my Pro
  account usage" ([r/ClaudeDuet](https://www.reddit.com/r/ClaudeDuet/comments/1xw087g/duet_vs_muse/)). There is
  also "Claude Duet takes 35% of my weekly pro plan while doing nothing" (r/ClaudeAI), and the Zapier reviewer
  used up their session limits in the first couple of days. Anthropic is giving early US users $500 of Duet
  credit a week until the end of the year. The 23-minute walkthrough spent a little over $50 of it on what the video shows.
- **It's a coordinator, not the builder.** Power users pair it with Claude Code. One
  [r/ClaudeDuet design](https://www.reddit.com/r/ClaudeDuet/comments/1ybvyq6/claude_20_usage_projects_duet_obsidian/)
  settled on: "Builder and operator stay separate. Claude Code is the only thing that writes the vault. Duet
  goes through a front door and writes to the inbox only." Also "Alert on silence, not just failure", and "Read-only
  first, git snapshots as the undo button, rules kept in the vault." The same post notes that Duet can't see
  local files or most projects, and that everything shares one plan limit.
- **Others want reach it lacks**, such as phone calls through an ElevenLabs and Twilio connector, or iMessage
  through a custom connector. One HN commenter: "too many websites block it".
- An r/ClaudeDuet post titled *Anthropic employee explaining Claude Duet value proposition (Proactivity)*
  answers "Why not just use Claude Code?" with a video clip. I didn't transcribe it, but the post title sums it
  up: proactivity.

## Side by side

| | Claude Duet | Claude Code cloud scheduled tasks ("routines") | Our `claude.yml` on GitHub Actions |
| --- | --- | --- | --- |
| Starts on | Its own clock (brief, check-ins every few hours), routines you describe, your messages | Cron (hourly at most), HTTP POST to the task's endpoint, GitHub PR/issue/release events | `@claude` comments, issues opened or assigned, PR reviews. No `schedule:` yet, though `airgradient-archive.yml` and `mongodb-backup.yml` show cron works here |
| Runs on | Anthropic's cloud VM, kept between tasks | Anthropic's cloud, a fresh session per run | A fresh GitHub runner per run, up to 6 h. Our GitHub token dies at minute 60 unless re-minted |
| Talks to you through | One thread plus channels, push notifications, voice | Session transcript on claude.ai, plus whatever the prompt posts (Slack, a PR) | A single comment per run, with GitHub notifications on `@mention` |
| Memory | Account memory, one shared brain across channels | The repo plus connectors; no memory between runs unless the prompt writes some | CLAUDE.md and the repo; nothing persists unless committed |
| Instructions | Rules, memory, channel purpose, claude.ai skills | Prompt, repo CLAUDE.md, `.claude/` skills, connectors | CLAUDE.md, `.claude/skills/`, the trigger comment |
| Integrations | claude.ai connectors and plugins, Link, Shop Pay, 1Password, its own browser | claude.ai connectors, repo `.mcp.json`, network allowlist | Anything we can script: `gh`, MongoDB, MQTT, Zenodo, Onshape, HF, and the **tailnet Pis** |
| Credentials | Outside the VM, injected by a proxy | Environment variables; GitHub through Anthropic's proxy | All in the Claude step's env, kept safe only by CLAUDE.md rules |
| Approvals | Approval cards, Rules, auto-mode classifier | Auto mode; a blocked action waits for someone to answer | Environment approvals (`claude-super` dispatch, `@claude-print`, the ORC job, the Onshape admin account) |
| Cost | Plan limits; background counts toward the weekly limit | Plan limits plus per-hour run caps | Subscription seat pool (`CLAUDE_TOKEN_<seat>`) plus Actions minutes |

## Can we recreate it with GitHub Actions?

Mostly, yes, and for lab work it would reach further than Duet, because it can get to the tailnet, the Pis,
MongoDB, MQTT and the printers, none of which Duet can touch. What GitHub Actions can't give us is the phone UX
and Duet's credential proxy. A design:

1. **Cadence.** Add a scheduled workflow, for example `37 14 * * 1-5` for a 07:37 MST morning brief and
   `7 17,20,23 * * 1-5` for check-ins. Avoid `:00`, which GitHub delays the most. Scheduled workflows run from
   `main` only, and on a public repo GitHub turns them off after 60 days without activity.
2. **A free gate before any model call.** This addresses Duet's biggest complaint. A plain Python step collects
   what changed since the last check: new issues and comments across `vertical-cloud-lab` repos, failed runs,
   Pi reachability, how fresh the MongoDB sensor data is, and upcoming expiries such as Higgsfield's session
   on 2026-12-30. If nothing changed, the job ends without starting Claude, which costs no tokens.
3. **The thread.** Use a pinned issue per person. The brief is a comment that `@mentions` them, so GitHub Mobile
   sends a push notification. Separate issues act as channels. Replying with `@claude` already reaches
   `claude.yml` with full context, so the conversation half exists today.
4. **Memory.** Keep a committed `state/` (last-check time, open loops, what was already surfaced) on its own
   branch, so every change is a reviewable, revertable git commit: "git snapshots as the undo button". Standing
   rules go in CLAUDE.md, which is our "Rules and instructions".
5. **Triage prompt.** Tell it to message only when at least one item needs a decision or is overdue, and
   otherwise update the pinned issue body quietly. Also "alert on silence": flag any job or device that should
   have reported and didn't.
6. **Approvals.** Reuse the `claude-super` pattern: the scheduled run proposes, and anything outward-facing
   (posting on someone else's thread, printing, spending Higgsfield credits) waits for an environment approval.
   Running `claude-super` from a schedule would make this "propose in the brief, approve from your phone".
7. **Credentials.** This is the gap to close first. Give the scheduled job only read-only tokens (the backup's
   read-only Mongo URIs, a read-only GitHub token), and keep write secrets in a separate, approval-gated job.
   That is the closest we can get to Duet's "credentials never enter the machine".
8. **Browser.** Use Xvfb plus Chromium on the runner, and route through a Pi when a site blocks datacenter IPs.
   This issue's research was done that way.

Sketch only. It is not in `.github/workflows/`, because the Claude GitHub App can't write there, so a person
would have to add it:

```yaml
on:
  schedule:
    - cron: "37 14 * * 1-5"       # morning brief, 07:37 MST
    - cron: "7 17,20,23 * * 1-5"  # check-ins
  workflow_dispatch:
jobs:
  gate:          # no model: python delta.py > delta.json; outputs.changed
  duet:
    needs: gate
    if: needs.gate.outputs.changed == 'true' || github.event.schedule == '37 14 * * 1-5'
    steps:
      - uses: anthropics/claude-code-action@v1
        with:
          claude_code_oauth_token: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}
          prompt: |
            Read delta.json, state/, and CLAUDE.md's rules. Decide what needs Sterling today and what can wait.
            Comment on the pinned brief issue and @mention him only if something needs a decision;
            otherwise just update the issue body. Propose, don't do, anything outward-facing.
          claude_args: --model opus --max-turns 40
```

**Caveats.**

- **This repo and its logs are public.** A brief that touches e-mail, Slack, calendars or anything private
  must live in a private repo. Lab-only content (issues, CI, device health without hostnames) is fine here.
- **Gmail, Calendar and Slack need OAuth MCP servers and stored refresh tokens.** Duet does this in one tap,
  and on our side it would be one more set of secrets to guard.
- **Cost.** With the gate in place, a brief plus a few real check-ins a day should cost far less than Duet's
  always-on checking. That's an estimate to verify after a week, not a measurement.

**Two cheaper options:**

- **Claude Code cloud scheduled tasks** (`/schedule`, claude.ai/code/routines) cover the repo-only part
  (schedule plus GitHub triggers, on the plan's limits, no Actions minutes), but don't reach our secrets or
  tailnet.
- **Use Duet itself as the front desk** and have it hand lab work to `@claude`. It can already message Claude
  Code sessions. If a GitHub connector posting as Sterling could comment `@claude`, that comment would pass
  `claude.yml`'s write-permission check as him. That's convenient, but it means whatever steers Duet, such as an
  e-mail with injected text, could start a run with the lab's secrets. If we try it, keep the approval-gated
  workflows behind their environments.

## How the research was done (and what blocked it)

[`pi-browser/`](pi-browser/) has the two scripts used: a throwaway headed Chromium on the CubXL Pi, on display
`:91`, DevTools port 9223, with a profile that is deleted on stop. It is kept apart from the Higgsfield browser
(`:90`/9222) and from EZware (`:99`). Clicks, scrolling and the YouTube "Show transcript" button were real X
input through `xdotool`.

![YouTube transcript panel opened by xdotool on the Pi](img/2026-12-11-youtube-transcript-via-pi.png)

- **Memory.** The Pi had 439 MiB free before Chromium started, because a livestream `ffmpeg` now runs there
  (`device.service`), on top of `deckcam`. New-style Reddit with a long scroll pushed free memory to 141 MiB,
  and the watchdog in `pibrowse.sh` killed only the research browser. After that, each page got its own browser
  session. `device.service`, `deckcam` and `ffmpeg` were all still running at the end.
- **Reddit.** old.reddit now requires an account. The `.json` endpoints answer "blocked by network security".
  After a run of those `.json` requests, www.reddit.com started showing a "Prove your humanity"
  challenge, and I stopped there rather than try to get past it. Search-engine previews (DuckDuckGo
  `site:reddit.com`) still listed threads such as *Anyone using Claude Duet and Claude Code together?*
  (r/ClaudeCode).
- **YouTube** worked without signing in. A watch page with images off used about 220 to 290 MiB.

### Sources

- Anthropic: [announcement](https://claude.com/blog/claude-duet), [product page](https://claude.com/product/claude-duet),
  [out of preview, 2026-12-10](https://claude.com/resources/articles/claude-duet-waitlist-lifted),
  [safety, privacy and security](https://claude.com/resources/articles/claude-duet-safety-privacy-and-security),
  [help center: get started](https://support.claude.com/en/articles/17631495-get-started-with-claude-duet),
  [Claude Code scheduled tasks](https://code.claude.com/docs/en/routines.md)
- Video: [Introducing Claude Duet](https://www.youtube.com/watch?v=Fb-68zqcSVs) (Claude),
  [Claude Duet Explained in 5 Minutes](https://www.youtube.com/watch?v=gDAhmQAHjL4) (Tool Finder),
  [Master 97% of Claude Duet in Under 23 Minutes](https://www.youtube.com/watch?v=tDE2FVehUw4) (Nate Herk, 2026-12-10)
- Discussion: [Hacker News](https://news.ycombinator.com/item?id=50186037), [r/ClaudeDuet](https://www.reddit.com/r/ClaudeDuet/top/?t=all),
  [Zapier review](https://zapier.com/blog/claude-duet/), [Every's vibe check](https://every.to/vibe-check/vibe-check-duet-anthropic-s-always-on-agent),
  [developersdigest: Duet vs. routines](https://www.developersdigest.tech/blog/claude-duet-proactive-agent-what-it-is-vs-claude-code-routines-2026)
