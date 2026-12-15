#!/usr/bin/env bash
# Reproduce the already-used test. Do not interpret as new validation.
set -euo pipefail
cd "$(dirname "$0")"
PYTHON=${PYTHON:-python3}
RS=${RS:-Rscript}
D=${1:?supply the recorded SHA256 of weo_validation.csv}
[[ "$D" =~ ^[0-9a-f]{64}$ ]]
sha256sum -c B3_FINAL_LOCK.sha256
sha256sum -c fiscal_inputs.sha256
mkdir -p scratch
"$PYTHON" fiscal_draws.py
"$PYTHON" ../structural/fiscal/screen.py --source ../data/private/weo_dev.csv --out scratch/fiscal_python_dev --ledger scratch/fiscal_python_dev.csv
"$RS" fiscal_dev.R
"$RS" compare_fiscal_dev.R
"$PYTHON" fiscal_preflight.py
sha256sum -c B3_PREFLIGHT.sha256
"$RS" scratch/fiscal_checked.R "$D"
"$PYTHON" ../structural/fiscal/validate.py --source ../data/private/weo_validation.csv --sha256 "$D" --out validation --ledger scratch/fiscal_python_final.csv
"$RS" compare_fiscal_final.R

"$RS" crosscheck_fiscal.R
"$RS" fiscal_sensitivity.R
