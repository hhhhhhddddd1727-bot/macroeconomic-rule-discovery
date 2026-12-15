# Reproduce Phase III

The phase-specific paper and frozen records accompany this directory. Use a disposable checkout or external workspace for source data. All file locks are local dated records, not an external preregistration. Diagnostics labeled post-hoc may not be used to revise a failed gate.

## Selected executable commands

- Capital dilution C01: `python coordinator/capital_screen.py /path/to/PWT110.xlsx`. PWT 11.0 workbook can be retrieved from [Dataverse file 554105](https://dataverse.nl/api/access/datafile/554105). Verify the complete transport SHA-256 against C01's results.
- Exchange wedge C02: create `coordinator/raw_fx/`, then `python coordinator/exchange_screen.py`. The script downloads the five WDI series as bounded analytical inputs, checks the planned vintage cutoff before any numeric use, and records both ZIP and decoded member hashes. The provider bulk download can contain later observations, which are not parsed into candidate rows.
- Monetary, structural, theory, data, and independent R commands are in their component READMEs. The held-out fiscal reproduction requires the final locked WEO export and must distinguish reserve countries, earlier training outcomes, and the two final panels. Never attempt an ungated test merely to regenerate a release.
- Lean: see `formal/README.md`. No original observations enter the proof checker. The ordinary workflow uses the pinned Lean/Mathlib versions; local compiler binaries and caches do not ship.
- Paper: from repository root run `bash phase3/synthesis/build_paper.sh` using Pandoc, pdfLaTeX and Latin Modern from a complete TeX distribution. The exact rendered PDF and generated LaTeX are also tracked.
- Figure: `python synthesis/make_figures.py` from the Phase III directory.

Core requirements: Python 3.12 and numpy, pandas, scipy, openpyxl, matplotlib. The independently run replication also requires R, and its documented tools to parse inputs. When provider versions change, keep old and new manifests distinct. A matching extracted table but repacked ZIP does not prove exact raw payload identity; both layers are checked separately where needed. In particular, a changed WEO release is a new data snapshot, not exact regeneration of this historical result.

For the offline checks run \`python phase3/econometrics/verify_release.py\` from the repository root. The reserve observation ledger and row-level development comparison files are intentionally not tracked: the replication scripts reconstruct them locally. Provider fetches may require access from an eligible network and exact historical snapshots may not remain publicly downloadable.
