# Data ledger | Phase III

**Retrieval: 15 December 2026 UTC.** These are independently retrieved public-source snapshots, not data from a live trading or policy exercise. Source terms apply separately from any software license. No raw providers’ files, country-level calendars or event observations are distributed here.

This directory supplies T1, the common retrieval and integrity checks for auxiliary international and monetary series, and a second download check for PWT 11.0. Other candidate directories have their own sourcing and freezes. An inventory entry is **not** a claim that an indicator entered a fitted model. Historical coverage does not establish release-time availability.

## Replicate

Run from this directory with Python 3.10+ and openpyxl 3.1.5 (needed for the ancillary workbook inventory). No API key is required. For just the trade-loss development calendar:

```sh
python fetch.py --fetch wdi_TT.PRI.MRCH.XD.WD.zip wdi_NE.GDI.FTOT.KD.ZG.zip wdi_NE.CON.PRVT.KD.ZG.zip wdi_NE.GDI.FTOT.ZS.zip wdi_NY.GDP.MKTP.KD.ZG.zip
python wdi.py
python test_data.py -v
```

For the broader source audit:

```sh
python fetch.py --fetch
python inventory.py
python test_data.py -v
```

The default extraction is development-only. No missing country-years are interpolated or dropped from the date grid. Rows with empty cells are not complete cases. Do not open reserve cells to rescue a rejected model. The optional `wdi.py --all` switch is for an authorized, separately locked validation only. `private/` and Python caches are ignored. No restricted inputs are required from a project member.

### Integrity contract

- `checksums.json` binds each URL to a local acquisition time, byte count, SHA-256, response content type and available HTTP Last-Modified header. For ZIP/XLSX it adds fingerprints of *each named, uncompressed member*. Containers may be regenerated; comparison allows identical named members with a changed outer hash and reports that distinction explicitly. Missing or altered payloads fail. For plain JSON the serialized bytes are checked directly. The Last-Modified header is not an economic release timestamp.
- Exact snapshots are run-dependent. A live provider update or changed member name can break exact reconstruction. Use a lawfully retained, matching payload in `private/raw/` (filenames in the manifest) and rerun the check **without** `--fetch`. Do not relabel an updated release as the original. A new vintage belongs to a different run with its own record; `--record` cannot overwrite the lock.
- `wdi_coverage.json` and `inventory.json` give counts, dates and local output hashes. `test_data.py` distinguishes repacking from substantive payload changes using small string fixtures, checks lock completeness and date bounds, and checks generated tables present locally. No artificial historical observations are used.
- The restrictions are implemented in code, not an external escrow. Full source files carry reserved rows. File downloads, integrity hashes, schema checks, date and missingness inventories are not fitting or scoring. This data task did not estimate holdout relationships.

## World Development Indicators | T1

Source: World Bank, [World Development Indicators](https://databank.worldbank.org/source/world-development-indicators), release header 2026-11-11. The five metadata pages specify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source data remain the providers’ work. The calendar restriction and harmonization are project transformations, not an endorsement. Use the indicator links for detailed definitions and attributions.

| Field | Series and units |
|---|---|
| tot | [TT.PRI.MRCH.XD.WD](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/TT.PRI.MRCH.XD.WD), UNCTAD net barter terms of trade, merchandise export/import unit-value ratio, 2015 = 100 |
| inv | [NE.GDI.FTOT.KD.ZG](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/NE.GDI.FTOT.KD.ZG), real gross fixed capital formation, annual % growth |
| cons | [NE.CON.PRVT.KD.ZG](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/NE.CON.PRVT.KD.ZG), real household and nonprofit institutions serving households consumption, annual % growth |
| inv_share | [NE.GDI.FTOT.ZS](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/NE.GDI.FTOT.ZS), gross fixed capital formation, % of GDP |
| gdp | [NY.GDP.MKTP.KD.ZG](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/NY.GDP.MKTP.KD.ZG), real GDP, annual % growth |

National accounts sources include national statistical offices, central banks, OECD files where applicable, and World Bank estimates. Inputs are revised national accounts and trade histories. Comparability is limited by differing industry mixes, fiscal calendars, benchmark revisions and changes in export/import unit values due to composition. Neither source dates nor reserve rows imply information as of each forecast origin.

`wdi.py` verifies indicator IDs, calendar headers, common update date and consistent nonaggregate codes with a populated region. It excludes country codes whose first SHA-256 byte of the ASCII string `phase3:` followed by the provider code is below 64. The public implementation does not list the reserved codes. Years 1980–2012 inclusive give a complete calendar for 156 economies (5,148 keys). All five variables are populated on 794 keys; lags and leads reduce the T1 model sample further. The 2015 base year normalizes index levels, not the observation date. T1 uses log changes rather than post-base-year levels. This is not a real-time vintage.

## Independent PWT retrieval

Penn World Table 11.0 from [Groningen GGDC](https://www.rug.nl/ggdc/productivity/pwt/?lang=en), [Dataverse file 554105](https://dataverse.nl/api/access/datafile/554105). The independently fetched 5,839,841-byte file had SHA-256 `7b337e94f39dfe304bc459e433f8ce0624496c812707ae0c924888f5142b3ab3`, matching the retained workbook. The PWT analyses specify their own cutoffs and transforms. PWT is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); cite Feenstra, R. C., R. Inklaar and M. P. Timmer (2015), “[The Next Generation of the Penn World Table](https://doi.org/10.1257/aer.20130954)”, *American Economic Review*, 105(10), 3150–3182.

## Ancillary international panel

Source: International Monetary Fund, [World Economic Outlook, October 2026](https://data.imf.org/Datasets/WEO), national codes and series through the [DataMapper API](https://www.imf.org/external/datamapper/api/). Government net lending/borrowing (GGXCNL_NGDP) is positive for a surplus and gross debt (GGXWDG_NGDP) is a stock ratio, both % GDP. Real GDP growth (NGDP_RPCH) and period-average CPI inflation (PCPIPCH) are annual percentage changes. Metadata mark 2026 as projection year, not a guarantee that every earlier series is a national final release. Government perimeter, currency breaks, fiscal vs calendar years and revisions matter. The [IMF data terms](https://www.imf.org/en/About/copyright-and-terms) require source attribution, disclosure of material transformations and preservation of data integrity and applicable downstream terms; data are available free from the IMF without warranty. Commercial uses require separate attention to permission.

Source: Bank for International Settlements, [central bank policy rates](https://data.bis.org/topics/CBPOL), WS_CBPOL 1.0, [bulk download](https://data.bis.org/bulkdownload). Original national authorities are identified in the source. The first available monthly key in the bulk file is 1945-01 and the last is 2026-11. We retain annualized percent rates at end of December, not annual averages, using the monthly, public, normal-status subseries. Exclude the euro area aggregate and do not backfill it into countries missing a domestic series. Regime transitions, operating targets and especially currency-union membership can alter interpretation. Under the [BIS data terms](https://data.bis.org/help/legal), cite the BIS, distinguish unofficial translations and transformations, do not imply endorsement or charge extra for BIS statistics. No guarantee or investment advice.

`inventory.py` constructs the auxiliary fiscal calendar only for unreserved economies that have some WEO data in 1980–2012. The code aligns IMF names to WDI codes where necessary before applying the same geographic hash. There are 2,329 complete four-series IMF keys, 486 with a December policy rate as well. These are coverage counts, not observations establishing a causal relationship. Earlier project releases already analyzed other indicators from WEO and BIS; source overlap is not independent validation.

## B3 | fiscal reconciliation model

Use the dedicated IMF SDMX response, **not** the rounded DataMapper calendar. First build the development panel. Run validation only after the immutable design and independent replication steps in the adjoining validation directory. These commands enable retrospective replication of the now-locked analysis:

```sh
python fetch.py --fetch imf_countries.json
python weo.py --fetch
python metadata.py --fetch
python weo.py --validation
python test_data.py -v
```

Optional second check: after building the ancillary panel and B3 development panel, run `python compare_inputs.py --fetch`. This re-downloads the individual indicators as separate requests and checks the development slice, never substituting another source.

**Definition and vintage.** International Monetary Fund, [World Economic Outlook, October 2026](https://data.imf.org/Datasets/WEO), [SDMX 3.0 data service](https://data.imf.org/en/Resource-Pages/IMF-API), flow IMF.RES:WEO(9.0.0), annual frequency and `Accept: text/csv`. The flow version identifies a data structure, not a guarantee that an upstream response will remain immutable. `weo_checksums.json`, `weo_individual_checksums.json` and `weo_metadata_checksums.json` pin the actual response bytes, acquisition instants and URLs. `weo_coverage.json`, `weo_validation_coverage.json` and `metadata_coverage.json` pin reconstructed files. A changed source requires explicit review. Government and fiscal denominators have no US-dollar conversion; levels are not comparable across countries.

| Column | IMF series | Role |
|---|---|---|
| debt | GGXWDG_NGDP | Gross general government debt, % GDP |
| balance | GGXCNL_NGDP | General government net lending/borrowing, % GDP, surplus positive |
| ngdp_fy | NGDP_FY | Nominal GDP **corresponding to fiscal year**, domestic currency units, matches fiscal ratio denominator |
| ngdp | NGDP | Nominal GDP, domestic currency units, not substituted for NGDP_FY |
| primary | GGXONLB_NGDP | General government primary net lending/borrowing, % GDP |
| gdp | NGDP_RPCH | Annual real GDP growth, % |
| cpi | PCPIPCH | Growth in average consumer prices, annual % |

Only the first three series define the B3 adjustment. The [WEO FAQ](https://data.imf.org/en/Datasets/WEO/Frequently-Asked-Questions) explains the fiscal denominator, country conventions, revisions and forecast limitations. Filtering happens **before numerical extraction** at the row level: only populated years, listed economies, permitted date bounds and the required geographic split. The initial acquisition was a full SDMX download. Some query variants tested during feasibility checks returned years beyond requested bounds or no observations; no server filter was relied upon. Regional aggregates, forecasts after 2024 and nonmatching units cannot silently enter. The panel uses IMF country codes, harmonized to WDI aliases (Kosovo KOS/UVK → XKX, West Bank and Gaza WBG → PSE, Isle of Man IMY → IMN, Saint Martin MFX → MAF when present). The auxiliary `imf_code` retains the native key. The fiscal ratio inputs are used as supplied, with no imputation, exchange adjustment, inflation proxy or outlier repair.

**Independent input checks.** The 141-economy 1980–2012 development grid contains 4,653 keys. At a single date, 2,367 keys have the three required fiscal fields; complete consecutive lags and forecast targets further restrict model eligibility. All 32,571 development indicator cells including blanks matched separate, single-indicator SDMX responses. In the comparison of four series to DataMapper, the 13,153 shared numerical entries matched within 0.05 percentage point, consistent with one-decimal display. The sources disagree on missingness in 21 cells. `weo_comparison.json` gives indicator-level results. This is a consistency check of different endpoints of one provider, not independent source evidence.

**Separation.** The WDI geographic hash rule applies to B3. Only after development replication and verification of all entries of the local final-lock manifest was the 1980–2024 panel extracted. The panel is needed to construct calendar lags in reserved economies as well. The validator runs a separate 2014–2024 test in nonreserved economies and a joint geography/time test in reserved ones. This does not prove a true real-time signal, and common macroeconomic shocks mean that the two tests cannot be pooled as independent years. See [data log](LOG.md).

**Estimates versus actuals.** `metadata.py` independently downloads only the per-country, per-indicator `LATEST_ACTUAL_ANNUAL_DATA` labels with `measures=none`; it rejects any returned observation value. Plain years are retained. For a label such as FY2024/25, the earlier year 2024 gives a conservative cutoff. The supplementary check uses the minimum of all three latest-actual years, left blank if any is unavailable. Among 197 economies with metadata records, 173 meet the 2024 cutoff, 20 have earlier minimum years, and 4 have at least one unavailable cutoff. These are **not scored counts**. Calendar cutoffs alone cannot identify every historical estimate, splice or revision. The original eligibility and economic thresholds do not change. See [IMF FAQ on estimates](https://data.imf.org/en/Datasets/WEO/Frequently-Asked-Questions) and the [WEO transition guide](https://data.imf.org/-/media/iData/External-Storage/Documents/2C2B2F3E671A4B11ABE756E2441FD6F0/en/WEO-Database-Transition-Guide.pdf).

## Monetary event-study backups

These are feasibility checks, not policy-shock estimates. The event dates were checked for order and unique keys; only through-2012 values enter the private exploratory extracts. No response regressions are attached to these files. Interest-rate surprises are asset-price changes measured over announcement windows, and need not isolate an exogenous policy action. The full-sample principal-component and residual transformations supplied by others should **not** be treated as real-time predictors in a historical exercise.

* Federal Reserve Bank of San Francisco, [U.S. Monetary Policy Event-Study Database](https://www.frbsf.org/research-and-insights/data-and-indicators/us-monetary-policy-event-study-database/), workbook updated 10 December 2026. Acosta, Ajello, Bauer, Loria and Miranda-Agrippino, [FRBSF WP 2025-30](https://www.frbsf.org/wp-content/uploads/wp2025-30.pdf). The Statements sheet has 281 distinct days from 1994-02-04 to 2026-12-09. A 30-minute window starts 10 minutes before the statement. MP1 and MP2 concern current and next meeting targets, ED4 the fourth quarterly rate futures contract (Eurodollar, SOFR from 2022), UST2Y and UST10Y Treasury yields. Multiply percentage points by 100 for bp. The source uses LSEG Tick History.
* ECB-hosted [Euro Area Monetary Policy Event-Study Database](https://www.ecb.europa.eu/pub/pdf/annex/Dataset_EA-MPD.xlsx), Altavilla, Brugnolini, Gürkaynak, Motto and Ragusa (2019), *Measuring Euro Area Monetary Policy*, *Journal of Monetary Economics*. This download identifies itself as updated **4 November 2025**, irrespective of retrieval time. Press Release Window: 315 dates from 1999-01-07 to 2025-10-30. One-month, one-year and two-year OIS changes are already in bp. Announcement windows change in July 2022. Dates include both spreadsheet dates and day/month/year text. The meeting calendar and time windows differ from USMPD.
* Federal Reserve Bank of San Francisco, [Monetary Policy Surprises](https://www.frbsf.org/research-and-insights/data-and-indicators/monetary-policy-surprises/); Bauer and Swanson (2023), [A Reassessment of Monetary Policy Surprises and High-Frequency Identification](https://doi.org/10.1086/723574). FOMC (update 2023) has 361 announcements over 354 days during 1988-02-04 to 2023-12-13. Key on **date and time**. MPS is a normalized futures factor; MPS_ORTH is its conditional residual. Both remain on provider scale. Literal NA and blanks stay missing. The provider flags a contaminated observation in September 2001 and an orthogonalization gap during 2020. The source uses third-party Tickdata prices.

No permissive redistribution is inferred for market-derived workbooks. The [San Francisco Fed site policy](https://www.frbsf.org/site-policies/), [ECB notice](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html) and [ESCB statistics reuse policy](https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html) do not provide blanket permission for third-party content. Files remain with providers; obtain any required third-party rights independently.

## V1 | historical input revision sensitivity

Protocol and scope: [VINTAGE_SCOPE.md](VINTAGE_SCOPE.md). This is a post-verdict measurement audit; it does not change B3 or rehabilitate its forecast. The explicitly archived [IMF WEO dataflows](https://data.imf.org/en/Datasets/WEO/Dataset-Vintages) WEO_2025_OCT_VINTAGE and WEO_2026_APR_VINTAGE, each version 1.0.0, were compared separately with the main database on its original development calendar. To reproduce, first generate `private/weo_dev.csv`, then run `python vintages.py --fetch`. See `vintage_checksums.json`, `vintage_scope.sha256` and `revisions.json`.

Let S be the stock-flow reconciliation gap from B3, in percent of GDP. One-year calculations only, without the fitting or lag-history requirements of the forecast evaluation:

| Earlier release vs Oct 2026 | Common S | Median absolute revision (pp) | 95th percentile (pp) | Absolute revision >0.02 pp |
|---|---:|---:|---:|---:|
| October 2025 | 2,214 | 0.000752 | 0.74451 | 444 (20.1%) |
| April 2026 | 2,214 | 0 | 0.02595 | 118 (5.3%) |

The 95th percentile uses linear interpolation at fraction 0.95 of the sorted sample span. A change above 1e-10 counts as numerically different. The October 2025 fiscal ratios often display fewer decimal places than those of the subsequent releases; tiny differences do not necessarily describe new economic information. Neither vintage was available in the 1980–2012 development years themselves. The 0.02 pp reference compares **input revision size**, not differences in model accuracy. This does not imply that any forecast changed by the same amount or that revisions explain the model's result.
