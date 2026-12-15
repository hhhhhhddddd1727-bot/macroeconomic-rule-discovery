# T2 | Regional gasoline-price diffusion

The strict gasoline-spot screen was **ineligible**. A diagnostic using crude costs was estimable but offered no evidence that the ordered regional statistic improved the best simpler forecast. Neither exercise entered a reserved-year test.

## Test and sources

If the five regional retail changes are ordered from smallest to largest, the smallest signed move shared by at least four regions is the median of zero, the second and fourth order statistics. Four rises admit the second-smallest rise; four falls admit the second-largest fall; otherwise the statistic is zero. If any four readings are within ε of a shared cost change, neither interior order statistic can be farther than ε from it. This observation says nothing by itself about *future* prices. The positive-slope hypothesis requires further delayed price adjustment. The operator is the same minmod function used in A3 and B3, applied to different inputs; this is not a new statistic.

[EIA survey methods](https://www.eia.gov/petroleum/gasdiesel/gas_proc-methods.php) describe a volume-weighted national price, not a simple regional average. Including all five regional changes and the national price allows unequal weights; it neither estimates actual EIA sampling weights nor creates six independent observations. [EIA's earlier regional study](https://www.eia.gov/petroleum/articles/passthroughindex.php) already analyzes spatial aggregation and short-run pass-through in these five districts. [Clements and Otero (2025), abstract](https://ideas.repec.org/a/eee/ecolet/v247y2025ics0165176524006128.html) compare spatial retail fuel forecasts at station level; they do not establish this specific ordered-statistic forecast.

The two original EIA archives were retrieved 2026-12-15 UTC. The first has [national and district retail gasoline prices](https://www.eia.gov/dnav/pet/xls/PET_PRI_GND_A_EPMR_PTE_DPGAL_W.xls), the second [daily spot prices](https://www.eia.gov/dnav/pet/xls/PET_PRI_SPT_S1_D.xls). The WTI sensitivity uses the second workbook's Data 1 Cushing RWTC series rather than its Data 2 conventional gasoline quotes. See [locked specifications](SCREEN.md), the [WTI amendment](WTI_SCREEN.md) and the per-workbook byte hashes in `raw.sha256`. The files are public downloads, not redistributed here; provider and underlying supplier rights are unaffected. Each national observation is Monday-dated, with a hypothetical Friday evening forecast for the next Monday change. Current release practices are not proof of the original publication times; the exercise is a historical replay, not an executable trading signal. 2018 is omitted because EIA documents a retail sample change in May. No 2019–25 prices entered the extract or score.

## Eligibility and execution record

1. Initial T2 estimation stopped with `Insufficient initial observations`. Requiring at least three daily gasoline quotes per venue and week, plus lags, left 207 training rows at the first intended origin, against 400 required. Of the 670 complete development origins only 477 met the training-size floor. These were not a contiguous weekly time series.
2. Before reviewing any price-forecast comparisons, the team logged [a descriptive diagnostic](DIAGNOSTIC_LOCK.md) restricted to these 477 dates. It stopped on `cost not full rank`. Both spot-minus-retail bases were always negative on complete rows, making each absolute basis exactly the negative of its signed counterpart. The cost design had rank 17 of 19; the full regional design rank 32 of 34. No fitted T2 comparison or block inference is claimed. A generalized inverse could give in-sample fitted values but would violate the prespecified rank condition.
3. The [separate sensitivity](WTI_SCREEN.md) was fixed before obtaining a comparative score. It uses WTI in cents per crude gallon as a broad input-cost proxy; it cannot substitute for local refining margins or gasoline prices. The basis enters linearly only. The 518-row initial fit expanded across **781 consecutive weekly origins**, January 6, 2003 through December 18, 2017. These were 781 successive weeks, not independent annual macroeconomic shocks. Four regions agreed in 622 weeks.

| Cost sensitivity only | MAE (¢/gal) | RMSE (¢/gal) |
|---|---:|---:|
| Zero change | 4.325 | 6.042 |
| Repeat last weekly change | 3.876 | 5.760 |
| National autoregression | 3.573 | 5.222 |
| Add WTI cost terms | 3.421 | 5.053 |
| Add unrestricted regional moves and hinges | **3.376** | **4.863** |
| Matched: also add regional median, direction and dispersion | 3.399 | 4.875 |
| T2W: add four-region floor | 3.405 | 4.886 |

The 52-week paired basic 95% block interval for T2W minus matched absolute loss was [−0.0018, +0.0129] ¢/gal, centered on neither a useful improvement nor a precise deterioration. The observed difference was +0.00591. The 13-week interval was [−0.0021, +0.0148]. The estimated slope was positive in 60.3% of fits, below the original two-thirds standard. The weakest controls are not the relevant test: regional changes already contained useful information, but the additional restriction did not beat matched or the simpler regional model. The maximum unscaled design condition number was about 1,081. Individual slope interpretations are particularly fragile given the close relationship between regional and national aggregates.

## Replication

From this directory with Python, NumPy, pandas and xlrd 2.0.1:

```sh
sha256sum -c screen.sha256 -c code.sha256 -c diagnostic.sha256 -c wti.sha256 -c wticode.sha256
OPENBLAS_NUM_THREADS=1 python wti.py --fetch
```

The single Python command rechecks both strict T2 rank and size diagnostics (`T2_preflight.json`) and the separate T2W comparison (`T2W_results.json`). In that latter file only, the internal T2 forecast key denotes *the regional statistic conditional on WTI*. The two earlier scripts `t2.py` and `diagnostic.py` are archived to retain the preflight stops: running them separately on the locked inputs should raise the two errors above. Do not use the initial-registration flags in replication. The WTI runner imports their shared original estimators, not the failed score.

After downloading, the scripts check the bounded numeric extracts, not only the mutable workbook containers. All integer extractions are in thousandths of a dollar; `extract.json` and `wti_extract.json` record their hashes. The program announces a container change but requires exact agreement on every bounded extract. If history was revised, stop; do not replace the locks. The archived objects do not guarantee future access to the same data. Generated extracts and individual forecasts remain in an ignored private directory. No economic holdout data need to be opened to reproduce these results.
