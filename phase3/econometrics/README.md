# Independent econometric validation

**B3 passed development but lost to the two-lag LAD benchmark in both transfer tests.** Read the [validation report](VALIDATION_REPORT.md), [original fiscal lock](../structural/fiscal/PROTOCOL.md), [independent overlay](VALIDATION_LOCK.md) and [final implementation lock](B3_FINAL_LOCK.md). This is internal AI replication, not external peer review. Project creator and lead: Alex Chen.

## Reproduce

Run from this directory on Linux with GNU coreutils, Bash, R (tested 4.5.0; jsonlite 1.9.1 for the New York Fed feed), Python (tested 3.12.16), numpy, scipy, pandas, openpyxl, xlrd 2.0.1 and sibling collectors’ dependencies. Run in a disposable checkout. Keep raw files and observation ledgers local. Treat upstream hash changes as mismatched snapshots, not grounds to replace hashes silently. Repository paths are relative to this directory.

**Offline:** `python3 verify_release.py` checks locks, aggregate arithmetic and recorded comparisons. It does not refit any models. Optional pipeline test: `Rscript fixture.R ../../followup/phase2/results/vintage_d_forecasts.csv` on the archived D forecasts (adjust the input path if needed). This is an explicitly labeled old-study fixture. It reproduces calendar HAC(6) two-sided p = .08239436 against momentum, checks invariance when the same panel is duplicated under artificial keys, and rejects duplicate true keys. It is not evidence for a new rule.

**B3 fiscal replay:** From the same directory, after reading the [source and restrictions](../data/README.md):

```sh
(cd ../data && python3 fetch.py --fetch imf_countries.json && python3 weo.py --fetch && python3 metadata.py --fetch && python3 weo.py --validation)
bash run_fiscal.sh 33bb773be28fb28d7838ba61a904041c2bb34b3717982b9f50f52a517432bf12
```

The SHA-256 refers to the validated calendar, not a provider URL. This reproduces the **used** historical evaluation. The wrapper verifies 13 frozen code and protocol hashes plus all three input hashes, reruns development in Python and R, generates the exact calendar preflight patch, then scores the fixed R and Python refits. It checks keyed forecasts, scores and intervals and runs a post hoc metadata sensitivity. For the original gate only, the two implementations share the required NumPy random-start convention; R constructs all blocks and forecasts independently. The additional overlay uses R's own RNG. See [preflight diff](B3_PREFLIGHT.diff) for the documented empty-row reconciliation. The wrapper generates the hashed file `scratch/fiscal_checked.R`; do not run the untouched, intentionally failing `fiscal_final.R` alone.

**Secondary replays:** Generate the local development inputs and comparison ledgers first, using the sibling protocols. These commands describe the expected file layout:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
(cd ../data && python3 fetch.py --fetch pwt110.xlsx wdi_TT.PRI.MRCH.XD.WD.zip wdi_NE.GDI.FTOT.KD.ZG.zip wdi_NE.CON.PRVT.KD.ZG.zip wdi_NE.GDI.FTOT.ZS.zip wdi_NY.GDP.MKTP.KD.ZG.zip && python3 wdi.py)
(cd ../monetary && python3 screen.py --download && python3 funding/funding.py --download)
(cd ../structural && python3 screen.py --source ../data/private/raw/pwt110.xlsx)
(cd ../coordinator && mkdir -p raw_fx results && python3 capital_screen.py ../data/private/raw/pwt110.xlsx && python3 exchange_screen.py)
(cd ../theory && python3 ledger.py && python3 gasoline/wti.py --fetch)
bash run_secondary.sh
python3 verify_release.py
```

If local snapshots are already available, skip network collection as described in the sibling guides. Individual R scripts generate their own forecasts without reading the Python ledgers; `compare_*.R` then checks exact key sets and field differences. `pwt_input.py` and `fuel_input.py` parse workbook formats into date/region-restricted local tables; economic transformations are in R. T1 and B3 start from shared, hashed data-engineering calendars. Original raw provider histories may be available only from a matching archived retrieval. Generated files under `scratch/` are private and not part of the release. Only summaries enter `results/` (R) and `validation/` (B3 Python).

## Scope and numerical agreement

| Study | Keys × primary forecasts | Largest absolute difference, rounded up | Independent decision |
|:--|--:|--:|:--|
| [A1/A2](results/rent_agreement.csv) | 72 × 8 | 2.30e−13 | Neither beats macro |
| [A3/A4](results/funding_agreement.csv) | 996 × 7 | 4.87e−13 | Neither beats persistence |
| [B1/B2](results/structural_agreement.csv) | 1,121 × 8 | 2.01e−13 | Both wrong sign |
| [C01](results/capital_agreement.csv) | 789 × 6 | 1.25e−13 | Wrong sign |
| [C02](results/exchange_agreement.csv) | 1,374 × 7 | 6.61e−8 | Behind controls and zero |
| [T1](results/trade_agreement.csv) | 290 × 5 | 1.36e−8 | Behind fitted and simple controls |
| [B3 development](results/fiscal_development_agreement.csv) | 1,147 × 8 | 2.07e−13 | Advance |
| [B3 time](results/fiscal_time_agreement.csv) | 1,519 × 8 | 6.68e−13 | Reject |
| [B3 joint](results/fiscal_joint_agreement.csv) | 578 × 8 | 1.35e−13 | Reject |
| [T2W sensitivity only](results/crude_agreement.csv) | 781 × 7 | 7.85e−13 | Behind matched |

The primary count is 41,494 development and 16,776 validation forecast cells. It excludes actuals, coefficients, fixed-slope ablations and the extra 5,467 T2W sensitivity forecasts. The B1/B2 ledger repeats the six common controls under each variant; they are counted only once. These are not independent observations. Each difference is in its own target units. No agreement check is a real-time validation or proof of a stable mechanism.

**Execution notes.** The known D fixture was checked before any new scores. Development designs were reconstructed from written protocols, not copied from Python estimation code. This was a separate implementation, not a blinded competition. Some summary results were known by the time the R fits ran. Secondary dependence tables apply the independent stress method to development losses, not an alternative path to passing or a reproduction of every branch's bootstrap seed. The first PWT reader stopped on three empty formatting rows; it now skips only empty XML rows. An initial funding run dropped two NY Fed rows with missing auxiliary percentiles from the calendar and did not complete cleanly. The corrected run preserves the 1,437-date common calendar while excluding those two forecast origins only; 996 development keys agree. Both compressed and calendar-aware HAC(10) diagnostics are shown. T2 first stopped for too little history (207 vs 400), then failed full rank. On 877 complete rows both spot-minus-retail bases are strictly negative, so the two absolute bases are exact duplicates up to sign, yielding [rank 32/34](results/fuel_ranks.csv). The 477 candidate weeks also fail the 650 minimum. No T2 forecast was scored. T2W is a separate descriptive diagnostic.

**B1 identification check.** For productivity and employment growth p and e, write W=min(p⁺,(−e)⁺) and W′=min((−p)⁺,e⁺). Then W+W′=p⁺+e⁺−(p+e)⁺, already in the matched design. Replacing W with W′ must negate the channel coefficient without changing the fitted span. The [R refit](results/B1_reparameterization.csv) changed forecasts by at most 3.56e−14, with slopes +1.02877 and −1.02877. This weakens a unique channel interpretation. It cannot reverse the predeclared sign test.

The final fiscal and secondary wrappers were rerun on the retained inputs. All 65 aggregate CSV file digests (including the unchanged legacy fixture) matched the prior run. Independent checks on another machine may differ in floating-point last bits; keyed numerical agreement is the primary criterion.
