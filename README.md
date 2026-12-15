# A Benchmark Test of Four Simple Macroeconomic Forecasting Rules

**Research release v0.1.1. No result constitutes an established new rule or policy prescription.**

We test unemployment-insurance claims pressure, age-adjusted housing construction inventory, a reserve-cover squeeze, and private credit-service crowding against interpretable alternatives. See the [paper](paper/research-paper.pdf), [editable manuscript](paper/manuscript/manuscript.md), and [hypothesis registry](experiments/hypotheses.csv).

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

## Reproduce the U.S. experiments

Requires Python 3.12, Pandoc and DejaVu TrueType fonts. Retrieve official sources into the Git-ignored data/raw directory. Later downloads can differ from the dated snapshots; check data hashes and units before comparing results. No credentials or original downloads are tracked.

    python -m pip install -r requirements.txt
    python src/collect_data.py --scope all
    python src/run_experiments.py --scope all
    python peer_review/audit.py build/reproduction
    python src/make_figures.py --derived build/reproduction
    python src/build_paper.py --output build/reproduction-paper.pdf
    python -m unittest discover -s tests -v

On Windows, pass the local DejaVu font path via --fontdir and put Pandoc on PATH. The run script falls back to copying when directory symlinks are unavailable. Start with a fresh build folder if using different input snapshots.

## Extensions

- WDI reserves: work in src/extensions/alt; run python fetch.py, then python evaluate.py and python audit.py. The audit checks the archived snapshot, so updating provider data can legitimately change results.
- IMF/BIS growth: in src/extensions/data, run python build.py --fetch. From the repo root run python src/extensions/credit/evaluate.py --input src/extensions/data/annual.csv --output build/credit.
- Payroll ALFRED: from repo root run python src/extensions/validation/retrieve.py src/extensions/validation/data, then python src/extensions/validation/payroll_test.py src/extensions/validation/data build/payroll.
- Training-only diagnostics have separate instructions under src/extensions/math. Archived key results, the internal reviewer memo, and documented falsifications are linked below.

## Evidence and limitations

[Data registry](data/sources.csv) · [provider terms](data/README.md) · [literature search](paper/manuscript/search_log.md) · [independent AI review](peer_review/PEER_REVIEW.md) · [results](results/metrics/) · [CI workflow](.github/workflows/verify.yml)

ALFRED results account for observed data availability and can differ from revised-data comparisons. BLS state LAUS estimates use claims; divisions do not use claims directly, but geographic revisions share information and economic shocks. International historical series do not reconstruct first-release data. The number of observations is not the number of independent business cycles. No candidate met the acceptance conditions, and no main result was rewritten to fit a used holdout. **Project creator and lead: Alex Chen.** The paper is credited to the Macroeconomic Rule Discovery research project. The manuscript discloses the AI-assisted work; this study has not undergone human peer review. See [publication rights](paper/RIGHTS.md).
