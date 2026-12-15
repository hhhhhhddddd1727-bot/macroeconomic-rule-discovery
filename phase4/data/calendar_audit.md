# Independent data audit: what do the two windows share?

**Scope.** This audit used file hashes, headers, event dates, times and flags. It did not estimate returns, check numeric closure, score the test or select observations on their outcomes. Counts below precede the common-data requirement in the [analysis lock](../LOCK.md).

## Release and permissions

On 15 December 2026 an independent download of the Federal Reserve Bank of San Francisco's [U.S. Monetary Policy Event-Study Database](https://www.frbsf.org/research-and-insights/data-and-indicators/us-monetary-policy-event-study-database/) ([workbook](https://www.frbsf.org/wp-content/uploads/USMPD.xlsx), not the policy-surprises ZIP) matched both the locked file and the Phase III inventory byte for byte. The README dates the update **10 December 2026**; the final meeting was December 9. The HTTP modification date, December 14, is not the economic release date. These historical observations are not a real-time vintage panel.

- Workbook: 200,339 bytes; local SHA-256 `5feac163a18b67d403b65007df31ee17d4e99c5d05d823f828908bb74b265bae`.
- Acosta, Ajello, Bauer, Loria and Miranda-Agrippino, [FRBSF WP 2025-30](https://doi.org/10.24148/wp2025-30), [August 2026 version](https://www.michaeldbauer.com/publication/fed-mps/). The [separate online appendix](https://www.michaeldbauer.com/files/fed-mps_online_appendix.pdf) has SHA-256 `9e8bc066e858a8d06057a086ac77bdef34f9e999ff7370ee3ec124b4dd67b71a`.
- [SF Fed site policy](https://www.frbsf.org/site-policies/), “Appropriate Use”: attribution and no distribution for private gain for the Bank's own material, subject to exceptions. Third-party rights remain separate. The workbook credits LSEG Tick History and the authors. Do not apply the repository software license to their data. Link to the provider instead of mirroring the workbook, tick data or a reconstructible panel.

## Calendar check

The 281 unique statement dates exactly match the monetary-event dates, timestamps, SEP and unscheduled flags. The 97 unique conference dates equal the monetary-event dates marked PC=1. All dates agree with the date component of their Eastern Time timestamps. Independently, the [Board calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) and [2011 archive](https://www.federalreserve.gov/monetarypolicy/fomchistorical2011.htm) supplied matching conference links for 94 and 3 dates, respectively. Both URL spellings matter: `fomcpress?conf(20[0-9]{6})` captures the [January 2026 exception](https://www.federalreserve.gov/monetarypolicy/fomcpressconf20260128.htm). Recheck calendar dates against the release under study; live pages roll forward. This verifies scheduled dates, not actual first words or intraday execution times.

| Period | Scheduled conferences | Exactly +30 minutes | With SEP among +30 |
|---|---:|---:|---:|
| 2011–18, outside locked panels | 32 | 24 | 24 |
| 2019–21, Eurodollar contrast | 23 | 23 | 11 |
| January 2022, SOFR before primary period | 1 | 1 | 0 |
| March 2022–December 2024 | 23 | 23 | 12 |
| 2025–December 2026 | 16 | 16 | 8 |

All 87 adjoining pairs have 14:00 and 14:30 timestamps. The eight earlier nonadjoining pairs in 2011–12 were 105 minutes apart. Two additional, unscheduled March 2020 conferences were 60 and 90 minutes after their releases. Do not silently combine different timings or treat the early SEP-only subset as comparable to later all-meeting coverage.

## Measurement

[Appendix A.3, Fig. A.1 and note 3](https://www.michaeldbauer.com/files/fed-mps_online_appendix.pdf#page=6) defines endpoint *medians*, not single prints. At the standard times, the three ten-minute price windows are 13:45–13:55, **14:15–14:25**, and 15:25–15:35 ET. Statement changes end at the middle median; conference changes start there. The combined event connects the outer medians. Sparse records can trigger wider searches for three distinct consecutive prices. No tick-level timing or expansion flags are in the workbook. Delayed statement processing can enter the conference window.

[Appendix A.4.3](https://www.michaeldbauer.com/files/fed-mps_online_appendix.pdf#page=9) aligns quarterly rate exposure, not ordinal expiration. The 2022 switch from Eurodollar to compounded SOFR keeps the ED labels: ED1 corresponds to the **second** active quarterly SOFR contract, so ED2/ED4 correspond to the third/fifth, not second/fourth. Use the published columns without shifting again. Quarterly positions roll; they are not fixed-horizon zero-coupon rates. Credit-risk exposure also changes. FF1–FF6 instead begin with the current calendar month. MP1/MP2 are constructed meeting-specific surprises. Neither is substituted here.

Multiply implied-rate changes by 100 to get basis points; do not reverse the sign again. The locked 0.02 bp closure tolerance is a **numerical** diagnostic, smaller than either outright [CME three-month SOFR price increment](https://www.cmegroup.com/markets/interest-rates/stirs/three-month-sofr/specs) (0.25 or 0.50 bp). Medians need not lie on that grid. Exact closure would not establish classical error, eliminate asynchronous pricing or identify a communication effect.

## Forward calendar

The [Board's revised tentative 2027 calendar](https://www.federalreserve.gov/newsevents/pressreleases/monetary20261112a.htm) lists seven potential policy days: January 27, March 17, April 28, June 9, July 28, September 15 and November 17. October 26–27 is for strategy, not a planned decision. Check actual communications, timing, contract definitions and complete records before declaring eligibility. Archive the first available vintage and its hash. Do not append future dates to rescue the historical test.
