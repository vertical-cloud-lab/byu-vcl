# The lab page

<https://vertical-cloud-lab.github.io/byu-vcl/> is one hand-written page, `docs/index.html`, plus its
images and clips in `docs/static/`. There's no build step, no CDN and no web fonts. Five sections of
the page are generated from the YAML files in this folder:

| Section | File | Who edits it |
| --- | --- | --- |
| People | [`members.yml`](members.yml) | Sterling. The weekly refresh may add draft entries (`listed: false`) |
| Projects | [`projects.yml`](projects.yml) | the weekly refresh, or anyone in a PR |
| Publications | [`publications.yml`](publications.yml) | the weekly refresh, or anyone in a PR |
| Talks and videos | [`talks.yml`](talks.yml) | the weekly refresh, or anyone in a PR |
| Recent | [`recent.yml`](recent.yml) | the weekly refresh, or anyone in a PR |

The rest of `index.html` (what the lab does, the research thrusts, the footer) is edited by hand.

The same site also serves the vertical lab and CB 154 project page (PR 501) from `docs/vertical-lab/`,
at <https://vertical-cloud-lab.github.io/byu-vcl/vertical-lab/>. It's a separate page: nothing in this
folder generates it, and the weekly refresh can't edit it. `pages.yml` publishes only the two pages and
their `static/images` and `static/videos`; the rest of `docs/` stays in the repo.

## Changing something

1. Edit the YAML. Each file's header says what its fields mean.
2. Run `python3 docs/lab-page/render.py`. It rewrites the blocks between `<!-- BEGIN name -->` and
   `<!-- END name -->` in `index.html`. Don't edit those blocks by hand: the next run overwrites them.
3. Commit both. On a pull request, `pages.yml` checks that `index.html` matches the YAML
   (`render.py --check`) and that every local file each page uses exists. Merging to `main` deploys.

If you edit `members.yml` in the GitHub web editor, the page won't change until `render.py` runs:
the next weekly refresh does that, or ask `@claude` to.

## Listing a student

Students are listed only once they've agreed. In `members.yml`, set both `listed: true` and
`agreed:` (the date they agreed). `render.py` refuses `listed: true` without `agreed:` for students,
postdocs and staff. Add a photo only with the person's OK: put it in `docs/static/images/people/`
and set `photo:` and `photo_ok: true`. No contact details: `render.py` rejects anything that looks
like an e-mail address.

## Public-only rules

The repo and the page are public, and the sessions that edit them can read much more than should
be published. So the page carries only:
- published papers and public preprints with registered DOIs (or an arXiv or similar URL), never
  drafts or manuscripts under review;
- public videos, never unlisted ones, with no thumbnails that show a student;
- people who have agreed to be listed, with no contact details;
- public repos and pages.

[`PROMPT.md`](PROMPT.md) spells this out for the weekly session, and `render.py` enforces what it can.

## The weekly refresh

`lab-page-refresh.yml` runs every Monday at 14:00 UTC (07:00 MST). A Claude session, on a seat from
the same pool as `claude.yml`, follows [`PROMPT.md`](PROMPT.md): it checks ORCID, Crossref and
arXiv for new papers, the org's repos and project pages, the lab's and Sterling's YouTube channels,
and members' public activity, then edits the YAML and runs `render.py`. A second job, on a fresh
runner without Claude, accepts the patch only if it touches the page's own files, re-checks it with
`main`'s `render.py`, and pushes it to a new `lab-page/refresh-<date>-r<run>` branch. It never pushes
to `main`.

The vertical-cloud-lab org doesn't let GitHub Actions open pull requests, so the second job hands the
branch over on a tracking issue instead: one open issue labelled `lab-page-refresh` and assigned to
Sterling, which a run creates when none is open. Each run adds a comment with its summary and a
one-click **Open the pull request** link (GitHub's `quick_pull` compare page, with the title and
description filled in). Sterling opens the pull request from that link, and merging it deploys the
page.

- **Steering it:** reply on the tracking issue or on a refresh pull request ("don't list X", "that
  paper isn't mine"). The next run reads the tracking issue's comments and the earlier refresh pull
  requests, and treats Sterling's replies in either place as decisions. For lasting changes, edit
  `PROMPT.md` (an `@claude` run can do this in a PR).
- **Superseded runs:** each run deletes older `lab-page/refresh-*` branches that have no pull request
  and only `github-actions[bot]` commits. The newer run starts again from the current `main`, so it
  proposes those changes again if they still hold. A branch with a pull request (open, closed or
  merged), or with a commit from a person, stays. The links in older comments on the tracking issue
  stop working once their branch is gone; use the newest one.
- **What it can't do:** the session gets the job's read-only `GITHUB_TOKEN` and one Claude seat
  token, nothing else: no tailnet, devices, MQTT or other secrets. It can't push, comment or open
  anything. Only the second job writes: a new branch, the `lab-page-refresh` label and tracking
  issue, and one comment per run.
- **Checks:** because Sterling opens each refresh pull request himself, `pages.yml` runs on it like
  on any other (`render.py --check` and the local link check). Pushes made with `GITHUB_TOKEN` start
  no workflows, so the branch alone triggers nothing; the second job runs the same checks before it
  pushes.
- **On demand:** Actions, then *Weekly lab page refresh*, then *Run workflow*. Untick *Push a branch
  and post it on the tracking issue* for a dry run; the patch and summary are then only in the run's
  artifact and summary.

## Files

| File | What |
| --- | --- |
| `render.py` | Rewrites the generated blocks and enforces the rules above. `--check` for CI. Standard library only |
| `check_links.py` | Checks every external link (DOIs at doi.org, YouTube by oEmbed, GitHub through the API), that tags close, and that the visible text has no em or en dashes |
| `PROMPT.md` | The weekly session's instructions |
| `../static/make_media.py` | Rebuilds every image and clip from pinned sources |
| `../static/SOURCES.md` | Where each image and clip came from |
