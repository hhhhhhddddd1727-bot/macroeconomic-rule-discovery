# Independent audit of release v0.2.0

- [Formal audit report (PDF)](audit.pdf) and [editable report](AUDIT_REPORT.md)
- [Lean proofs and compiler evidence](lean)
- [Independent R scripts, results, and discrepancies](r)
- [Authoritative data and release-timing audit](data)
- [Statistical methodology and sensitivity checks](statistics)
- [Academic originality review](originality/ORIGINALITY.md)
- [Adversarial claim ledger](adversarial)
- [Exact-release Python replay and reproducibility defects](coordinator)

The target is [commit ba8fc48](https://github.com/hhhhhhddddd1727-bot/macroeconomic-rule-discovery/commit/ba8fc4830d88b2b956edf9c77605ab93212e6db0). The original PDF, results and tags have been preserved. The audit uses independent AI workers and is not human peer review. The report states failures and distinguishes executable proofs and reproduced forecasts from statistical validity, predictive usefulness and originality. Third-party raw inputs and toolchain binaries are not redistributed.

To typeset the report, run the local build script with Pandoc and pdfLaTeX/Latin Modern installed. See each audit component for its inputs, commands, expected outputs and reproducibility limits. Tests using retained frozen data require those exact input versions, not simply refreshed data.
