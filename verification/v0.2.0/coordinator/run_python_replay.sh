#!/usr/bin/env bash
# Replays the original Python code. This is not the independent R replication.
set -euo pipefail
support=$(cd "$(dirname "$0")" && pwd)
src=$(cd "$1" && pwd)
inputs=$(cd "$2" && pwd)
dest=$3
mkdir -p "$dest"
dest=$(cd "$dest" && pwd)
repo="$dest/pinned_v020"
rev=ba8fc4830d88b2b956edf9c77605ab93212e6db0
test ! -e "$repo"
git clone --no-local --quiet "$src" "$repo"
git -C "$repo" checkout --detach --quiet "$rev"
test "$(git -C "$repo" rev-parse HEAD)" = "$rev"
cd "$repo"
ln -s "$inputs/us_raw" data/raw
ln -s "$inputs/wdi.csv" src/extensions/alt/wdi.csv
ln -s "$inputs/imf_sources" src/extensions/data/imf_sources
ln -s "$inputs/intl_sources" src/extensions/data/intl_sources
mkdir -p build/audit
run(){
 local name="$1"; shift
 "$@" >"$dest/$name.log" 2>&1
 printf '%s OK\n' "$name"
}
run smoke python -m unittest discover -s tests -v
run us python src/run_experiments.py --scope all
run us_spot_audit python peer_review/audit.py build/reproduction
# Public WDI evaluator requires a sidecar omitted in the tag. Verify its absence and
# restore the auditor's copy of the original freeze records in this disposable clone.
test ! -e src/extensions/alt/protocol.sha256
test ! -e src/extensions/alt/implementation_fix.sha256
install -m 0644 "$support/support/wdi_protocol.sha256" src/extensions/alt/protocol.sha256
install -m 0644 "$support/support/wdi_implementation_fix.sha256" src/extensions/alt/implementation_fix.sha256
run wdi python src/extensions/alt/evaluate.py
run wdi_irls python src/extensions/alt/audit.py
run international_data python src/extensions/data/build.py
run imf_bis python src/extensions/credit/evaluate.py --input src/extensions/data/annual.csv --output build/audit/credit
run payroll python src/extensions/validation/payroll_test.py "$inputs/payroll_periods" build/audit/payroll
ln -s "$inputs/a_raw" followup/phase2/raw
ln -s "$inputs/b_raw" followup/phase2-duration/raw
ln -s "$inputs/c_inputs" followup/phase2-flows/inputs
ln -s "$inputs/d_periods" followup/phase2-data/periods
ln -s "$inputs/d_periods" followup/phase2-vintage-d/periods
run A python followup/phase2/discover.py
run B python followup/phase2-duration/duration.py
run C python followup/phase2-flows/evaluate.py
run D python followup/phase2/replay_d.py
run D_second python followup/phase2-vintage-d/score.py
run D_audit python followup/phase2-vintage-d/audit.py
python "$support/compare_replayed_metrics.py" "$repo" --output "$dest/python_replay_comparison.json"
