# Sources, prior work and change record

Retrieved 2026-12-15 UTC. No provider archive is relicensed. Matching input file names and exact SHA-256 values are in [sources.sha256](sources.sha256) and [funding/sources.sha256](funding/sources.sha256). Raw files are excluded. A body hash verifies identity to the retrieved snapshot, not a historical date stamp or guarantee that a live endpoint will still serve identical bytes. Committed forecasts, errors and transformed rates are project calculations.

## Quarterly rent screen

One bounded FRED request per series, from 1975-01-01 to 2014-12-31, with no added seasonal adjustment or interpolation. All time periods are calendar quarters. The [protocol](protocol.md) gives frequency conversion, timing mask, transformation formulas and splits. The data and all growth rates are national, not metropolitan.

| Provider and FRED series | Units | Raw rows | Bounded source |
|---|---|---:|---|
| BLS [CUUR0000SEHA](https://fred.stlouisfed.org/series/CUUR0000SEHA) | CPI-U rent of primary residence, NSA, 1982–84=100, monthly | 480 | [CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=CUUR0000SEHA&cosd=1975-01-01&coed=2014-12-31) |
| BLS [CPIAUCNS](https://fred.stlouisfed.org/series/CPIAUCNS) | CPI-U all items, NSA, 1982–84=100, monthly | 480 | [CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS&cosd=1975-01-01&coed=2014-12-31) |
| FHFA [USSTHPI](https://fred.stlouisfed.org/series/USSTHPI) | All-transactions HPI, NSA, 1980Q1=100, quarterly | 160 | [CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=USSTHPI&cosd=1975-01-01&coed=2014-12-31) |
| Freddie Mac [MORTGAGE30US](https://fred.stlouisfed.org/series/MORTGAGE30US) | Primary Mortgage Market Survey, 30-year fixed rate, annual percent, weekly | 2,088 | [CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=MORTGAGE30US&cosd=1975-01-01&coed=2014-12-31) |

Federal Reserve Bank of St. Louis, FRED, is the distribution channel. Consult the [FRED terms](https://fred.stlouisfed.org/legal/) and series-specific notices. US government series retain source attribution; Freddie Mac's copyrighted survey is available from the linked provider and is not included as raw data. Its methodology changed in November 2022, outside this screen. The rent CPI is for primary-residence tenants, not asking rents or owners' equivalent rent.

**Existing evidence.** [Dias and Duarte, IFDP 1248 (2019)](https://doi.org/10.17016/IFDP.2019.1248) examine the tenure-choice mechanism and estimate an increase in rents after monetary contraction. [Lansing, Oliveira and Shapiro, FRBSF Letter 2022-03](https://www.frbsf.org/research-and-insights/publications/economic-letter/2022/02/will-rising-rents-push-up-future-inflation/) already use housing costs and asking rents to project future shelter inflation. [Liu and Pepper, FRBSF Letter 2023-04](https://www.frbsf.org/research-and-insights/publications/economic-letter/can-monetary-policy-tame-rent-inflation/) report slower rent inflation after monetary tightening at longer horizons. The target, horizon and identification strategies matter: these are not three studies of the same estimand. A1/A2 isolate particular incremental nonlinear restrictions. No priority for the economic channel or a proved novel relationship is asserted.

## Overnight funding screen

[New York Fed Markets](https://www.newyorkfed.org/markets/reference-rates) daily API, 2018-04-02 to 2023-12-31, indexed by effective date, not publication date. [Source and usage notice](funding/NOTICE.md). The historical files include published rates and not an archive of every publication-time message.

| Series and local basename | Used fields | Count | Bounded source |
|---|---|---:|---|
| SOFR, sofrall.json | rate, 25th/75th percentiles (percent), volume (billions USD) | 1,437 | [JSON](https://markets.newyorkfed.org/api/rates/secured/sofr/search.json?startDate=2018-04-02&endDate=2023-12-31) |
| BGCR, bgcrall.json | rate (percent), volume (billions USD) | 1,437 | [JSON](https://markets.newyorkfed.org/api/rates/secured/bgcr/search.json?startDate=2018-04-02&endDate=2023-12-31) |
| TGCR, tgcr.json | rate (percent) | 1,437 | [JSON](https://markets.newyorkfed.org/api/rates/secured/tgcr/search.json?startDate=2018-04-02&endDate=2023-12-31&type=rate) |
| EFFR, effr.json | rate (percent) | 1,445 | [JSON](https://markets.newyorkfed.org/api/rates/unsecured/effr/search.json?startDate=2018-04-02&endDate=2023-12-31&type=rate) |

Rates are volume-weighted medians; percent is converted to basis points, not annualized again. Eight EFFR dates lacked matching secured rates: 2018-12-05, 2019-04-19, 2020-04-10, 2020-07-03, 2021-04-02, 2021-12-24, 2022-04-15 and 2023-04-07. No forward fill. Of the 1,437 common dates, two had missing auxiliary quartiles. See [implementation note](funding/implementation.md). All four sources are public. Raw files are not mirrored in this repository.

**Existing evidence.** The [New York Fed methodology](https://www.newyorkfed.org/markets/reference-rates/additional-information-about-reference-rates) describes the nested repo markets, 08:00 ET secured and 09:00 ET unsecured publication conventions, and potential afternoon revisions. [David-Pur, Galil, Rosenboim and Shapir](https://www.bgu.ac.il/media/2dslzrld/2310.pdf) analyze SOFR−EFFR and month-end effects, motivating calendar controls rather than an originality claim. The [25 November 2024 methodology change](https://www.newyorkfed.org/markets/opolicy/operating_policy_241125) affects the processing of delivery-versus-payment transactions in SOFR. Neither A3's signed overlap nor A4's dependence on a rounded relative volume proxy has earned a validation claim. The new data span was not opened to look for an improved result.

## Local chronology (UTC, 2026-12-15)

- Prior work: reviewed the published eight-hypothesis register and v0.2.0 verification report, including the subsequent labor analysis. Design response: strong controls, earlier release clocks, explicit comparison against fixed-slope neutralization, and checksums.
- 07:33–07:34: collected the four bounded rent inputs; locked the rent protocol at 07:34:42 and sent its digest to the coordinator and independent estimator.
- 07:35–07:36: ran the rent development screen. Packet includes the unchanged pre-fit code digest. The all-origin truncated-data replay blanks the not-yet-eligible HPI and checks every common prediction. Both rejected. No post-2014 time series or holdout scoring.
- 07:37–07:38: after closing rent, retrieved the four bounded funding series; the first rate-only endpoint omitted volumes, so used volume-inclusive responses for SOFR and BGCR. Locked the second protocol at 07:38:25 and communicated its digest.
- 07:39–07:40: repaired pre-fit parser as logged. Ran the locked funding design, including shortened feature-history checks. Both rejected. No post-2023 rate series or holdout scoring.
- Independent estimator reproduced both development exercises in R from the source files. Internal adversarial review challenged cancellation, common-rate overlap and off-state refits. Neither activity was external human review.
- 07:43: requested each of the eight bounded input endpoints a second time; each response matched the stored bytes and SHA-256 digest. This within-session check does not guarantee future availability.
