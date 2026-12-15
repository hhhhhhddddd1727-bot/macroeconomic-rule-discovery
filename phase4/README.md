# Phase IV — What does a Federal Reserve press conference reverse?

[Paper (PDF)](manuscript/phase_iv_paper.pdf) · [Editable LaTeX](manuscript/main.tex) · [Locked protocol](LOCK.md) · [Full precision results](results/usmpd_mechanisms.json) · [Independent R replay](independent/README.md) · [Lean scope and compiler](formal/README.md)

**Finding:** The same-maturity reversals published for 2022–24 replicate. The cross-maturity statistic designed to remove a specific shared-price artifact does not separate the competing economic mechanisms in these samples. It is positive but noisy, not the negative sign predicted by a particular more back-loaded reversal model. The later sample is both inconclusive and small. Nothing here proves that press conferences always reverse the first signal or that quote noise caused the observed reversals.

Alex Chen is project creator and lead. Six GPT-6.3 Astra Max agents worked independently, with integration by the AI coordinator. Internal AI review is not external human peer review. Preserved project code is MIT licensed; the original manuscript and figures may be reused under CC BY 4.0 with project attribution. Third-party files are not relicensed or redistributed; see data documentation.

## Reproduce

From the repository root, enter `phase4/`. Python requires 3.12, NumPy, SciPy, pandas, openpyxl and Matplotlib. Install `python -m pip install -r requirements.txt` in an isolated environment.

1. Run `python data/download.py` or place exact authorized snapshots in the ignored `data/private` directory. Living provider URLs change; byte mismatch is an explicit failure, not permission to treat a new sample as the original one.
2. Run `python replicate_published/table1.py --help` for the Acosta Table 1 reconstruction options; see its README for the separate calendar conventions. The Byun comparison uses public SF Fed prices as an analog, not the authors' commercial source.
3. Run `sha256sum -c LOCK.sha256`, `python analysis/reversal.py` and `python analysis/sensitivity.py`. USMPD computations use identical matched dates and common windows where required.
4. See `independent/README.md` for R and `formal/README.md` for Lean.
5. Run `python manuscript/figures.py` and `bash manuscript/build.sh` with Pandoc and a complete pdfLaTeX distribution with Latin Modern to rebuild the editable LaTeX and paper.

Output CSV and JSON files are derived aggregates, not user data or a redistributed historical event panel. The paper preserves the limits of the secondary window comparison and does not claim a new empirical law.
