#!/usr/bin/env bash
# Build manuscript/BO_Hackathon_Manuscript_Revised_LaTeX_source.zip and test it.
#
#   scripts/make_source_zip.sh <ac-bo checkout with patches/ applied> <output.zip>
#
# Lays out the source (make_source_tree.py), compiles it once with TeX Live 2023
# in Docker to produce main.bbl, zips main.tex, main.bbl, README.txt and latex/,
# then unzips the result into an empty folder and compiles it again there with
# plain pdflatex and bibtex (no shell-escape). Prints the page count and the
# number of unresolved references and citations of that clean build.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$(cd "$1" && pwd)"
OUT="$(realpath -m "$2")"
IMAGE="${TEXLIVE_IMAGE:-texlive/texlive:TL2023-historic}"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

latex_run() {  # <dir>: pdflatex, bibtex, pdflatex x2, no shell-escape
    docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$1":/work -w /work "$IMAGE" sh -c \
        'pdflatex -interaction=nonstopmode main >/dev/null; bibtex main >/dev/null; pdflatex -interaction=nonstopmode main >/dev/null; pdflatex -interaction=nonstopmode main >/dev/null; true'
}

python3 "$HERE/make_source_tree.py" "$SRC" "$WORK/tree"
cp "$HERE/source_zip_README.txt" "$WORK/tree/README.txt"
latex_run "$WORK/tree"
cp "$WORK/tree/main.bbl" "$WORK/main.bbl"
rm -rf "$WORK/tree"/main.{aux,bbl,blg,log,out,pdf} "$WORK/tree"/*Notes.bib
cp "$WORK/main.bbl" "$WORK/tree/main.bbl"
rm -f "$OUT"
( cd "$WORK/tree" && find README.txt latex main.bbl main.tex -type f | LC_ALL=C sort | zip -q -X -D "$OUT" -@ )
unzip -l "$OUT" | tail -n +4 | head -n -2 | awk '{print $4}'

mkdir "$WORK/test"
( cd "$WORK/test" && unzip -q "$OUT" )
latex_run "$WORK/test"
echo "clean build from the zip: $(pdfinfo "$WORK/test/main.pdf" | awk '/^Pages/ {print $2}') pages," \
     "$(grep -cE 'Citation .* undefined|Reference .* undefined' "$WORK/test/main.log" || true) unresolved," \
     "$(grep -c '^! ' "$WORK/test/main.log" || true) errors"
cp "$WORK/test/main.pdf" "${OUT%.zip}_test_build.pdf"
