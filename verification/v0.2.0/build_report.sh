#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
pandoc AUDIT_REPORT.md --from=markdown+tex_math_single_backslash --to=latex --standalone \
  --number-sections -V fontfamily=lmodern -V documentclass=article \
  -V fontsize=11pt -V 'geometry=letterpaper,margin=0.98in' \
  -H audit-header.tex -o build/audit.tex
for pass in 1 2; do
  pdflatex -halt-on-error -interaction=nonstopmode -jobname=audit \
    -output-directory=build build/audit.tex >build/pdflatex.stdout
done
cp build/audit.pdf audit.pdf
