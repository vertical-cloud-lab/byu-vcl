#!/usr/bin/env bash
# response/Response_to_Referees.md -> response/Response_to_Referees_v2.pdf
#
#   scripts/make_response_letter.sh <ac-bo checkout> [output.pdf]
#
# The same build as scripts/make_response_letter.sh in the AC-BO repository (pandoc
# with its HorizontalRule filter and latex/response_letter_style.tex, 1 in margins,
# 11 pt), except that pandoc runs here and pdflatex runs in the TeX Live 2023 image
# that builds the manuscript. Rebuilding the 29 December markdown this way gives a
# PDF with the same text, line for line, as the one uploaded then.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ACBO="$(cd "$1" && pwd)"
OUT="$(realpath -m "${2:-$HERE/../response/Response_to_Referees_v2.pdf}")"
IMAGE="${TEXLIVE_IMAGE:-texlive/texlive:TL2023-historic}"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
cp "$ACBO/latex/response_letter_style.tex" "$WORK/"
cat > "$WORK/filter.lua" <<'LUA'
-- Markdown '---' separators: full-width thin gray rule, as in a markdown preview
function HorizontalRule()
  return pandoc.RawBlock('latex',
    '\\par\\medskip\\noindent{\\color{bordergray}\\rule{\\linewidth}{1pt}}\\par\\medskip')
end
LUA
pandoc "$HERE/../response/Response_to_Referees.md" -s \
    --lua-filter "$WORK/filter.lua" -H "$WORK/response_letter_style.tex" \
    -V geometry:margin=1in -V fontsize=11pt -V colorlinks=true -o "$WORK/letter.tex"
docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$WORK":/work -w /work "$IMAGE" \
    sh -c 'for i in 1 2 3; do pdflatex -interaction=nonstopmode -halt-on-error letter.tex >/dev/null || exit 1; done'
cp "$WORK/letter.pdf" "$OUT"
pdfinfo "$OUT" | grep '^Pages'
