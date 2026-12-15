#!/usr/bin/env bash
# Run AFTER generating the sibling input files and development ledgers.
# Rscript is default; an alternate executable accepting script and args
# may be supplied via RS. See README for prerequisites and path mapping.
set -euo pipefail
cd "$(dirname "$0")"
PYTHON=${PYTHON:-python3}
RS=${RS:-Rscript}
PWT=${PWT:-../data/private/raw/pwt110.xlsx}
mkdir -p scratch
for h in VALIDATION_LOCK exchange_code exchange_inputs productivity_code funding_code fuel_code; do
   sha256sum -c "$h.sha256"
done
"$RS" rent.R
"$RS" compare_rent.R
"$RS" exchange.R
"$RS" compare_exchange.R
"$PYTHON" pwt_input.py "$PWT"
"$RS" productivity.R
"$RS" compare_productivity.R
"$RS" trade.R
"$RS" compare_trade.R
"$PYTHON" fuel_input.py
"$RS" crude.R
"$RS" compare_crude.R
"$RS" funding.R
"$RS" funding_score.R
"$RS" compare_funding.R
