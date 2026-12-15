#!/usr/bin/env bash
# Independent raw-to-fit R replay. No release analysis programs are invoked.
set -euo pipefail
if [[ $# -lt 3 || $# -gt 4 ]]; then
  echo 'Usage: bash run_r_replay.sh REPOSITORY INPUT_ROOT NEW_OUTPUT [OPTIONAL_COMPARATORS]' >&2
  exit 2
fi
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$1" && pwd)
inputs=$(cd "$2" && pwd)
rev=ba8fc4830d88b2b956edf9c77605ab93212e6db0
test "$(git -C "$repo" rev-parse "$rev^{commit}")" = "$rev"
test ! -e "$3"
mkdir -p "$3"
dest=$(cd "$3" && pwd)
if [[ $# -eq 4 ]]; then extra=$(cd "$4" && pwd); fi
export MR_INPUTS="$dest/_local/inputs" MR_RELEASE="$dest/_local/release"
mkdir -p "$MR_INPUTS"/{macroeconomic-rule-discovery/data,teams/{alt,data,validation},phase2,phase2-duration,phase2-flows,phase2-data} "$MR_RELEASE" "$dest/results"
ln -s "$inputs/us_raw" "$MR_INPUTS/macroeconomic-rule-discovery/data/raw"
ln -s "$inputs/wdi.csv" "$MR_INPUTS/teams/alt/wdi.csv"
ln -s "$inputs/imf_sources" "$MR_INPUTS/teams/data/imf_sources"
ln -s "$inputs/intl_sources" "$MR_INPUTS/teams/data/intl_sources"
ln -s "$inputs/payroll_periods" "$MR_INPUTS/teams/validation/data"
ln -s "$inputs/a_raw" "$MR_INPUTS/phase2/raw"
ln -s "$inputs/b_raw" "$MR_INPUTS/phase2-duration/raw"
ln -s "$inputs/c_inputs" "$MR_INPUTS/phase2-flows/inputs"
ln -s "$inputs/d_periods" "$MR_INPUTS/phase2-data/periods"
cp "$here"/*.R "$dest/"
cd "$dest"
(cd "$MR_INPUTS"; sha256sum -c "$here/inputs.sha256") > results/inputs.log
Rcmd=R; R_BIN=$(printenv R_BIN || true)
if [[ -n "$R_BIN" ]]; then Rcmd="$R_BIN"; fi
run() {
  local tag=$1
  "$Rcmd" --vanilla --slave -f "$tag.R" >"results/$tag.log" 2>&1 || {
     cat "results/$tag.log" >&2; exit 1;
  }
  printf '%s: R exit 0\n' "$tag"
}
run followup
run supplement
run international
run geography
# Load numerical comparison artifacts only after fitting.
git -C "$repo" archive --format=tar "$rev" results/metrics results/tables \
  followup/phase2/results followup/phase2-duration/results followup/phase2-flows/results \
  followup/phase2-vintage-d/{training_inference,results,release_calendar}.json | tar -x -C "$MR_RELEASE"
if [[ $# -eq 4 ]]; then
  (cd "$extra"; sha256sum -c "$here/optional_comparators.sha256") > results/comparators.log
  while read -r digest path; do
    mkdir -p "$MR_INPUTS/$(dirname "$path")"
    ln -s "$extra/$path" "$MR_INPUTS/$path"
  done < "$here/optional_comparators.sha256"
fi
run compare_followup
run compare_original
run verify
cat results/verify.log
