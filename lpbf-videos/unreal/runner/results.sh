#!/usr/bin/env bash
# Fetches a file or a folder listing from the rented computer's read-only results server (box/AGENT.md step 2).
#
#   results.sh PATH OUTFILE     download PATH to OUTFILE; prints the HTTP status and size
#   results.sh PATH             print PATH (a folder listing or a small text file) with its HTML tags removed
#
# The server's address, login name and password are read from results_url, results_user and results_pass (mode
# 600) beside the working copy of this script, which lives outside the repository (chat_creds.py writes them).
# Nothing secret is printed, and the login goes to curl in a temporary config file, never on a command line.
# With `ln -sfn /workspace/lpbf/logs /outputs/lpbf/logs` (and the same for frames) made once on the computer, every
# log and every rendered frame can be read this way without asking Higgsfield's agent.
H="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
U="$(<"$H/results_url")"; U="${U%/}"
CFG="$(mktemp)"; chmod 600 "$CFG"
printf 'user = "%s:%s"\n' "$(<"$H/results_user")" "$(<"$H/results_pass")" >"$CFG"
if [[ -n "${2:-}" ]]; then
  curl -fsS -K "$CFG" --retry 3 --retry-delay 3 -o "$2" -w '%{http_code} %{size_download} bytes\n' "$U/$1"
else
  curl -fsS -K "$CFG" --retry 2 "$U/$1" | sed -E 's/<[^>]+>/ /g' | grep -v '^\s*$' | head -"${LINES_MAX:-80}"
fi
rc=$?; rm -f "$CFG"; exit $rc
