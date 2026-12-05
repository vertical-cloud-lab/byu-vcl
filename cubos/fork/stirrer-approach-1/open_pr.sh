#!/usr/bin/env bash
# Rebuild vcl/stirrer-approach-1 from the patch series next to this script,
# check it against the tested tree, and push it to vertical-cloud-lab/CubOS.
# Then either print a link that opens the draft PR into the fork's main (deploy
# key runs) or open it / refresh its description with gh (your own login).
# See README.md in this directory.
#
#   bash cubos/fork/stirrer-approach-1/open_pr.sh --dry-run   # build and verify only
#   bash cubos/fork/stirrer-approach-1/open_pr.sh             # build, verify, push, then PR link or gh
#
# vertical-cloud-lab/CubOS#1 was opened from patches 0001-0002 (head 12ece77)
# on 2026-12-05. The later patches follow Alex's answers of 2026-12-01. The
# push is a fast-forward only: if the PR branch has commits this series
# doesn't, the script stops. Once the PR exists, its description is replaced
# with PR_BODY.md, keeping anything added below PR_BODY.md's last line (the
# "Generated with Claude Code" line). If that line is missing, the
# description is left alone.
#
# The series is built on upstream main 6e5cffe (2026-11-22). If the fork's
# main doesn't contain the base, the script fast-forwards it to upstream main
# first, with a plain push of upstream main (what GitHub's "Sync fork" button
# does; the fork's main also has a ruleset that refuses anything but a
# fast-forward). It stops instead if the fork's main has commits of its own.
# Pass --no-sync to stop rather than sync.
#
# Credentials:
# - In @claude runs, CUBOS_FORK_DEPLOY_KEY (an SSH deploy key with write access
#   to vertical-cloud-lab/CubOS only) is written to a 0600 file in the temp dir
#   and used for the pushes. It can't call the API, so the script doesn't open
#   or edit the PR: it prints a compare link a person clicks, and the PR opens
#   under their name. Never echo the key.
# - Without it, your own git credentials and gh login are used, and the script
#   opens the PR or refreshes its description itself.
set -euo pipefail

UPSTREAM=Ursa-Laboratories/CubOS
FORK=vertical-cloud-lab/CubOS
BRANCH=vcl/stirrer-approach-1
BASE_COMMIT=6e5cffe49e32639c3cb2b8c0499521d9fc3af2b6   # upstream main, 2026-11-22
EXPECTED_TREE=dd6279fa8ea50dfa93983fa8deb1c574d5dcd66e # the tree the tests ran on (2026-12-05)
TITLE="Deck-mounted stirrer instrument and stir command (approach 1, byu-vcl#133)"
BODY_MARKER='🤖 Generated with [Claude Code](https://claude.com/claude-code)'

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dry_run=0
sync=1
for arg in "$@"; do
  case "$arg" in
    --dry-run) dry_run=1 ;;
    --no-sync) sync=0 ;;
    *) echo "Unknown argument: $arg" >&2; exit 2 ;;
  esac
done

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
git clone -q --filter=blob:none --no-checkout "https://github.com/$UPSTREAM.git" "$work/CubOS"
cd "$work/CubOS"
git -c advice.detachedHead=false checkout -q "$BASE_COMMIT"
git switch -q -c "$BRANCH"

# The series' own author lines are kept; the committer and dates are fixed so
# the commit hashes come out the same wherever this runs.
GIT_COMMITTER_NAME="claude[bot]" GIT_COMMITTER_EMAIL="41898282+claude[bot]@users.noreply.github.com" \
  git am -q --keep-cr --committer-date-is-author-date "$here"/patches/*.patch

tree="$(git rev-parse 'HEAD^{tree}')"
if [[ "$tree" != "$EXPECTED_TREE" ]]; then
  echo "Tree mismatch: built $tree, expected $EXPECTED_TREE. Not pushing." >&2
  exit 1
fi
head="$(git rev-parse HEAD)"
echo "Built $BRANCH at ${head:0:7} (tree ${tree:0:7}, the tested tree)."
git log --oneline "$BASE_COMMIT..HEAD"

if (( dry_run )); then
  echo "Dry run: not pushing."
  exit 0
fi

fork_push="https://github.com/$FORK.git"
use_gh=1
if [[ -n "${CUBOS_FORK_DEPLOY_KEY:-}" ]]; then
  (umask 077 && printf '%s\n' "$CUBOS_FORK_DEPLOY_KEY" > "$work/deploy_key")
  export GIT_SSH_COMMAND="ssh -i $work/deploy_key -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=$work/known_hosts"
  fork_push="git@github.com:$FORK.git"
  use_gh=0
fi

# Does the fork's main already contain the base? If it is merely behind
# upstream, fast-forward it; if it has diverged, stop and let a person look.
git fetch -q "https://github.com/$FORK.git" main:refs/remotes/fork/main
if ! git merge-base --is-ancestor "$BASE_COMMIT" fork/main; then
  git fetch -q origin main:refs/remotes/upstream/main
  if ! git merge-base --is-ancestor fork/main upstream/main; then
    echo "The fork's main ($(git rev-parse --short fork/main)) has commits upstream doesn't. Not syncing; rebase or retarget by hand." >&2
    exit 1
  fi
  if (( ! sync )); then
    echo "The fork's main ($(git rev-parse --short fork/main)) lacks $BASE_COMMIT. Sync the fork (fast-forward) and rerun, or drop --no-sync." >&2
    exit 1
  fi
  echo "Fast-forwarding $FORK main $(git rev-parse --short fork/main) -> upstream main $(git rev-parse --short upstream/main)."
  git push "$fork_push" "refs/remotes/upstream/main:refs/heads/main"
fi

# The PR branch only ever moves forward: no force, and stop if it has commits
# of its own (someone pushed to it, or a review fixup), so a person can look.
remote_head="$(git ls-remote "https://github.com/$FORK.git" "refs/heads/$BRANCH" | cut -f1)"
if [[ "$remote_head" == "$head" ]]; then
  echo "$FORK $BRANCH is already at ${head:0:7}."
else
  if [[ -n "$remote_head" ]]; then
    git fetch -q "https://github.com/$FORK.git" "refs/heads/$BRANCH:refs/remotes/fork/$BRANCH"
    if ! git merge-base --is-ancestor "$remote_head" HEAD; then
      echo "$FORK $BRANCH (${remote_head:0:7}) has commits this series doesn't. Not pushing; look at it first." >&2
      exit 1
    fi
    echo "Fast-forwarding $FORK $BRANCH ${remote_head:0:7} -> ${head:0:7}."
  fi
  git push "$fork_push" "HEAD:refs/heads/$BRANCH"
fi

# The fork is public, so finding the PR needs no credentials.
existing="$(curl -fsS -H 'Accept: application/vnd.github+json' \
  "https://api.github.com/repos/$FORK/pulls?head=${FORK%%/*}:$BRANCH&state=all" |
  python3 -c 'import json,sys; p=json.load(sys.stdin); print(p[0]["html_url"] + " " + p[0]["state"].upper() if p else "")')"

if (( ! use_gh )); then
  if [[ -n "$existing" ]]; then
    echo "PR: ${existing% *} (${existing##* }). The branch is pushed; a deploy key can't edit the description, so paste PR_BODY.md by hand if it changed."
  else
    link="$(python3 - "$FORK" "$BRANCH" "$TITLE" "$here/PR_BODY.md" <<'PY'
import sys
from urllib.parse import quote
fork, branch, title, body_path = sys.argv[1:]
base = f"https://github.com/{fork}/compare/main...{quote(branch, safe='/')}?expand=1&title={quote(title)}"
body = open(body_path, encoding="utf-8").read()
with_body = f"{base}&body={quote(body)}"
print(with_body if len(with_body) <= 7000 else base)
PY
)"
    echo "Open the draft PR (title prefilled; if the body is empty, paste PR_BODY.md and choose \"Create draft pull request\"):"
    echo "$link"
  fi
  exit 0
fi

if [[ -z "$existing" ]]; then
  gh pr create --repo "$FORK" --base main --head "$BRANCH" --draft \
    --title "$TITLE" --body-file "$here/PR_BODY.md"
  exit 0
fi

url="${existing% *}"
state="${existing##* }"
if [[ "$state" != "OPEN" ]]; then
  echo "$url is $state. Not editing its description."
  exit 0
fi
current="$(gh pr view "$url" --json body --jq .body)"
if [[ "$current" != *"$BODY_MARKER"* ]]; then
  echo "$url: its description has no \"$BODY_MARKER\" line, so it was left alone. Update it from PR_BODY.md by hand." >&2
  exit 0
fi
{ cat "$here/PR_BODY.md"; printf '%s\n' "${current#*"$BODY_MARKER"}"; } > "$work/body.md"
gh pr edit "$url" --body-file "$work/body.md"
echo "Updated the description of $url (anything below its last line kept)."
