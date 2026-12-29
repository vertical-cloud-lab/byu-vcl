#!/usr/bin/env bash
# cover-letter/cover-letter.md -> cover-letter.docx (pandoc) and cover-letter.pdf
# (pandoc to LaTeX, pdflatex in the TeX Live 2023 image). Run from anywhere.
set -euo pipefail
cd "$(dirname "$0")/../cover-letter"
IMAGE="${TEXLIVE_IMAGE:-texlive/texlive:TL2023-historic}"
pandoc cover-letter.md -o cover-letter.docx
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
pandoc cover-letter.md -s -o "$TMP/cover-letter.tex"
docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$TMP":/work -w /work "$IMAGE" \
    sh -c 'pdflatex -interaction=nonstopmode -halt-on-error cover-letter.tex >/dev/null && pdflatex -interaction=nonstopmode -halt-on-error cover-letter.tex >/dev/null'
cp "$TMP/cover-letter.pdf" cover-letter.pdf
pdfinfo cover-letter.pdf | grep '^Pages'
