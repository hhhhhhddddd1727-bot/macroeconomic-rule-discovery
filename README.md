# Simple Macroeconomic Forecasting Rules: A Benchmark Study

**Latest research release: v0.4.0. No result constitutes a new causal policy rule.**

[Phase IV: What does a Federal Reserve press conference reverse?](phase4/README.md) · [GitHub release](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/releases/tag/v0.4.0)

Phase IV replicates published FOMC statement and press-conference correlations before testing why reversals occur. A shared-endpoint-resistant cross-maturity contrast is inconclusive in both historical samples. The release includes a sharp error sensitivity, independent R verification, Lean algebra, and a design for gathering genuinely new evidence.

## Phase III (v0.3.0)

[Phase III paper and reproducibility package](phase3/README.md) · [GitHub release](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/releases/tag/v0.3.0)

Phase III tested separate mechanisms in monetary economics, growth, trade, fiscal accounting and energy prices. Only the fiscal stock-flow candidate advanced to final validation. Its error was 2.61% higher than robust autoregression on the time holdout and 3.80% higher on the joint geographic and time holdout. Independent R replication and scoped Lean verification are included. Alex Chen is the project creator and lead; AI assistance is disclosed.

## Original benchmark study (v0.2.0)

We test unemployment-insurance claims pressure, age-adjusted housing construction inventory, a reserve-cover squeeze, and private credit-service crowding against interpretable alternatives. See the [paper](paper/research-paper.pdf), [editable manuscript](paper/manuscript/manuscript.md), and [hypothesis registry](experiments/hypotheses.csv). The paper is typeset as a formal LaTeX article; its [editable LaTeX source](paper/manuscript/main.tex) is also available.

| Test | Main validation comparison | Decision |
| --- | --- | --- |
| National unemployment, ALFRED | 175 origins: 0.760 pp interaction vs 0.778 matched additive, 0.750 no change | No-change benchmark wins |
| State unemployment | 1,200 state-month holdouts: 1.022 pp vs 0.988 no change | Failed |
| Census division unemployment | 360 division-month holdouts: 1.049 pp vs 0.900 no change | Failed |
| Payroll outcome | 175 ALFRED origins: 1.198 log-points vs 0.846 historical mean/drift | Failed |
| Single-family completions | 103 quarters: 8.52k homes vs 8.39k matched total pipeline | Failed |
| Current-account adjustment | 3,100 forecasts, 172 economies: 0.204% gain vs matched additive | Under 1% gate; misses some held-out-country baselines |
| IMF/BIS real growth | 448 forecasts in 32 economies: 2.250 pp vs 2.152 additive and 2.004 median trend | Failed; interaction sign opposite to hypothesis |

The labor candidate forecasts the six-month change in unemployment as a constant plus recent unemployment momentum, intake growth, prior claims-load growth, and their interaction. The exact windows, equations, comparison models, estimates, and uncertainty are in the paper. Prior research already studies all four economic mechanisms. The contribution is benchmarking specific forecast forms, not proving priority or causation.

## Independent scientific verification

The [audit of release v0.2.0](verification/v0.2.0/README.md) includes an independently executed Lean proof suite, an R replication, release-date checks, statistical sensitivities, a prior-art search, and an adversarial claim review. The [audit report](verification/v0.2.0/audit.pdf) documents failures and portability defects alongside successful checks. The original paper and release tag are unchanged; no candidate is established as a validated new rule.

## New: unemployment duration and participation

The follow-up used official BLS labor-force and unemployment-duration data, with a separate historical evaluation using ALFRED release-date vintages. All errors below are mean absolute errors in percentage points.

| Follow-up test | Candidate | Comparator | Decision |
| --- | ---: | ---: | --- |
| A. Temporary-layoff composition, 114 development origins | 0.345 | 0.323, matched aggregate | Rejected; predicted sign failed |
| B. Duration carryover, 114 development origins | 0.284 | 0.285, excluding extra ratio | Rejected; 0.41% gain and wrong sign |
| C. Three-state labor-force flows, 114 development origins | 0.293 | 0.282, direct AR(6) | Improved on the restricted two-state forecast, not AR(6) |
| D. Current duration shares, 67 release-date origins | 1.203 | 0.981, no change | Failed the predeclared overall gate |

D beat three fitted controls by 10.6–14.1% on MAE. Its 2021-onward advantage against no change was concentrated in the 2021 rebound; no change beat D again over 2022–August 2025. The paired full-test interval against no change was −0.256 to +0.902 percentage points. No new rule qualified.

[Follow-up methods and reproduction](followup/README.md) · [Frozen vintage protocol](followup/phase2/D_VALIDATION_FROZEN.md) · [Full precision forecast statistics](followup/phase2-vintage-d/results.json) · [Coefficient estimates and HAC intervals](followup/phase2-vintage-d/training_inference.json)

## Reproduce the U.S. experiments

Requires Python 3.12. Rebuilding the formal PDF also requires Pandoc and a LaTeX distribution with Latin Modern. Retrieve official sources into the Git-ignored data/raw directory. Later downloads can differ from the dated snapshots; check data hashes and units before comparing results. No credentials or original downloads are tracked.

    python -m pip install -r requirements.txt
    python src/collect_data.py --scope all
    python src/run_experiments.py --scope all
    python peer_review/audit.py build/reproduction
    python src/make_figures.py --derived build/reproduction
    bash src/build_formal_paper.sh
    python -m unittest discover -s tests -v

On Windows, use a Bash environment for the paper build and put Pandoc and pdfLaTeX on PATH. The run script falls back to copying when directory symlinks are unavailable. Start with a fresh build folder if using different input snapshots.

## Extensions

- WDI reserves: work in src/extensions/alt; run python fetch.py, then python evaluate.py and python audit.py. The audit checks the archived snapshot, so updating provider data can legitimately change results.
- IMF/BIS growth: in src/extensions/data, run python build.py --fetch. From the repo root run python src/extensions/credit/evaluate.py --input src/extensions/data/annual.csv --output build/credit.
- Payroll ALFRED: from repo root run python src/extensions/validation/retrieve.py src/extensions/validation/data, then python src/extensions/validation/payroll_test.py src/extensions/validation/data build/payroll.
- Training-only diagnostics have separate instructions under src/extensions/math. Archived key results, the internal reviewer memo, and documented falsifications are linked below.

## Evidence and limitations

[Data registry](data/sources.csv) · [provider terms](data/README.md) · [literature search](paper/manuscript/search_log.md) · [independent AI review](peer_review/PEER_REVIEW.md) · [results](results/metrics/) · [CI workflow](.github/workflows/verify.yml)

ALFRED results account for observed data availability and can differ from revised-data comparisons. BLS state LAUS estimates use claims; divisions do not use claims directly, but geographic revisions share information and economic shocks. International historical series do not reconstruct first-release data. The number of observations is not the number of independent business cycles. No candidate met the acceptance conditions, and no main result was rewritten to fit a used holdout. **Project creator and lead: Alex Chen.** The paper is credited to the Macroeconomic Rule Discovery research project. The manuscript discloses the AI-assisted work; this study has not undergone human peer review. See [publication rights](paper/RIGHTS.md).
