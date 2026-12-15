#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p synthesis/build
pandoc synthesis/manuscript.md --from=markdown+tex_math_single_backslash \
  --to=latex --standalone --number-sections \
  -H synthesis/header.tex -V fontfamily=lmodern -V fontsize=11pt \
  -V documentclass=article -V 'geometry=letterpaper,margin=1in' \
  -o synthesis/main.tex
for pass in 1 2; do
  pdflatex -halt-on-error -interaction=nonstopmode -jobname=main \
    -output-directory=synthesis/build synthesis/main.tex >synthesis/build/pdflatex.stdout
done
cp synthesis/build/main.pdf synthesis/phase_iii_paper.pdf
