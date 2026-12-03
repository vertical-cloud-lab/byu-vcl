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

## Changing something

1. Edit the YAML. Each file's header says what its fields mean.
2. Run `python3 docs/lab-page/render.py`. It rewrites the blocks between `<!-- BEGIN name -->` and
   `<!-- END name -->` in `index.html`. Don't edit those blocks by hand: the next run overwrites them.
3. Commit both. On a pull request, `pages.yml` checks that `index.html` matches the YAML
   (`render.py --check`) and that every local file the page uses exists. Merging to `main` deploys.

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
`main`'s `render.py`, and opens a pull request from a new `lab-page/refresh-*` branch, assigned to
Sterling. It never pushes to `main`.

- **Steering it:** reply on a refresh pull request ("don't list X", "that paper isn't mine"). The
  next run reads earlier refresh pull requests and their comments, and treats Sterling's replies as
  decisions. For lasting changes, edit `PROMPT.md` (an `@claude` run can do this in a PR).
- **Superseded runs:** a new refresh closes older refresh pull requests that nobody has commented
  on, reviewed or pushed to. Ones a person has touched stay open.
- **What it can't do:** the session gets the job's read-only `GITHUB_TOKEN` and one Claude seat
  token, nothing else: no tailnet, devices, MQTT or other secrets. It can't push, comment or open
  anything; only the second job writes, and only a new branch and a pull request.
- **One known gap:** GitHub doesn't start workflows from events made with `GITHUB_TOKEN`, so
  `pages.yml` doesn't run on refresh pull requests. The second job runs the same checks before
  opening one, and the deploy runs as usual when Sterling merges.
- **On demand:** Actions, then *Weekly lab page refresh*, then *Run workflow*. Untick *Open a pull
  request* for a dry run; the patch and summary are then only in the run's artifact and summary.

## Files

| File | What |
| --- | --- |
| `render.py` | Rewrites the generated blocks and enforces the rules above. `--check` for CI. Standard library only |
| `check_links.py` | Checks every external link (DOIs at doi.org, YouTube by oEmbed, GitHub through the API), that tags close, and that the visible text has no em or en dashes |
| `PROMPT.md` | The weekly session's instructions |
| `../static/make_media.py` | Rebuilds every image and clip from pinned sources |
| `../static/SOURCES.md` | Where each image and clip came from |
