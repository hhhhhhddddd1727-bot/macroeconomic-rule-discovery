# Macroeconomic Forecasting Follow-up | December 15, 2026

Start with the [formal manuscript and tables](../paper/research-paper.pdf). The first results are preserved under the earlier tags. This directory records the published follow-up screen and validation. Alex Chen is project creator and lead; computational, literature and review work was AI-assisted.

**Result:** Candidate A (temporary layoffs) and candidate B (duration carryover gap) failed their internal development rules. C (transitions with nonparticipation) beat a restricted two-state model but lost to a fitted aggregate AR(6). D (the current-duration-share comparator from B, explicitly selected on old data) beat the three fitted controls in additional real-time history but failed its frozen gate versus no change. Its apparent post-2020 edge versus no change was concentrated in 2021. This is neither a new validated rule nor causal evidence.

## Replay

Install Python with NumPy, Pandas and SciPy (starting versions as tested: NumPy 2.3.5, Pandas 2 or 3, SciPy 1.17.0). The formal LaTeX paper uses Pandoc and pdfLaTeX. Change directory to the extracted root. Commands below do not require an API key:
- A: `python phase2/collect_us.py`, `python phase2/discover.py`, `python phase2/diagnose_a.py`.
- B: `python phase2-duration/collect.py`, `python phase2-duration/duration.py`, `python phase2-duration/audit.py`, then `python phase2-duration/secondary.py`.
- C: `python phase2-flows/collect.py`, `python phase2-flows/evaluate.py`, then `python phase2-flows/audit.py` (run with this directory as the working directory if needed).
- D: `python phase2-data/retrieve.py UEMP15OV UEMP27OV UNEMPLOY CLF16OV`, then `python phase2/replay_d.py`, `python phase2/split_d.py`. For an independent replay, place the identical ZIPs in `phase2-vintage-d/periods`, run `python phase2-vintage-d/score.py` then `python phase2-vintage-d/audit.py`. Re-run the training coefficient diagnostic with `python phase2-vintage-d/training_inference.py`. Unit tests: `cd phase2; python -m unittest -v test_vintages`.
- Formal PDF: from repository root run `bash src/build_formal_paper.sh`.

No raw downloads are included; data-source records, retrieval scripts, archived transformations and results accompany the code. Current provider snapshots can differ from the ones captured for this research. D requires the exact archived file fingerprints by design, and refuses to proceed if they differ. If ZIP-container bytes differ on re-download, compare the member CSV hash with the source manifest; only use a matching member for an explicitly documented replay. A changed CSV is a new snapshot, not exact reproduction. Preliminary protocols were frozen locally, not externally preregistered.

C must not be presented as testing the original Barnichon–Nekarda model; the naive fixed EU comparator excludes participation flows differently. D's results from 2020–2025 are additional historical evaluation, not prospective forecasting performance. Overlapping six-month targets reduce effective independent information. Keeping a common, full 36-month information set removed multiple later forecast origins. No Canadian outcome data were scored.
