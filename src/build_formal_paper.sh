#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/formal
pandoc paper/manuscript/manuscript.md --from=markdown+tex_math_single_backslash \
  --to=latex --standalone --number-sections --top-level-division=section \
  --include-in-header=paper/manuscript/formal-header.tex \
  -V fontfamily=lmodern -V fontsize=11pt -V documentclass=article \
  -V 'geometry=letterpaper,margin=1.06in' -V colorlinks=true \
  -V linkcolor=MidnightBlue -V urlcolor=MidnightBlue \
  --output=paper/manuscript/main.tex
for pass in 1 2; do
  pdflatex -halt-on-error -interaction=nonstopmode -jobname=main \
    -output-directory=build/formal paper/manuscript/main.tex >build/formal/pdflatex.stdout
done
cp build/formal/main.pdf paper/research-paper.pdf
