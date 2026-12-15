#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p manuscript/build
pandoc manuscript/paper.md --from=markdown+tex_math_single_backslash --to=latex --standalone \
  --number-sections -H manuscript/header.tex -V fontsize=11pt -V fontfamily=lmodern \
  -V 'geometry=letterpaper,margin=1in' -o manuscript/main.tex
for n in 1 2; do
  pdflatex -halt-on-error -interaction=nonstopmode -jobname=main -output-directory=manuscript/build \
    manuscript/main.tex > manuscript/build/pdflatex.stdout
done
cp manuscript/build/main.pdf manuscript/phase_iv_paper.pdf
