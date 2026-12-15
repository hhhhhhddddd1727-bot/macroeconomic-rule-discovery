# International feasibility audit: ECB two-window timing

**Scope.** This is an external-validity and source-coverage audit for the US study, not an ECB effect estimate. We used dates, time zones, and numeric availability only. No covariances, signed changes, reversals, or new outcome measures were calculated. Numeric zero is observed; missing cells are not imputed. Neither availability nor agreement with a published sample size is replication of a finding.

## Primary data and reproduction

Source: European Central Bank, [Euro Area Monetary Policy Event-Study Database (EA-MPD), workbook and Notes](https://www.ecb.europa.eu/pub/pdf/annex/Dataset_EA-MPD.xlsx), constructed by [Altavilla, Brugnolini, Gürkaynak, Motto and Ragusa (2019)](https://doi.org/10.1016/j.jmoneco.2019.08.016). Inspected 2026-12-15; workbook vintage explicitly dated 2025-11-04, through 2025-10-30. This is not a real-time vintage panel. Notes document a stale-quote correction to the 2014-09-04 one-month OIS. Fingerprint: 377,116 bytes, SHA-256 `f417fb861a305e3cbb871a7571c4899ba6bca003d9e087024d2f3f0744426cef`.

From this directory, using Python 3.10+, openpyxl and IANA time zones (install tzdata if necessary):

```sh
python ea_window_inventory.py > /tmp/ea_recheck.json
diff -u ea_inventory.json /tmp/ea_recheck.json
```

If the rolling download changes, the script stops. A lawfully obtained matching workbook can be passed as its first argument. This is a reproducibility constraint, not a permanent archive. Under the [ECB site terms](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html), attribute source and identify transformations, mind conditions on sales and exceptions for authored works. No provider workbook, third-party ticks, or paper is redistributed or relicensed. The JSON contains our aggregate calculations.

## Are the two windows independent?

The [ECB timing notice](https://www.ecb.europa.eu/press/pr/date/2022/html/ecb.pr220627~73acedf868.en.html) moved the decision from 13:45 to 14:15 and conference from 14:30 to 14:45 beginning 21 July 2022. The workbook defines median-quote endpoint intervals in Frankfurt local time:

| Period | Release before | Release after | Conference before | Conference after |
|---|---|---|---|---|
| Through Jun 2022 | 13:25–13:35 | 14:00–14:10 | 14:15–14:25 | 15:40–15:50 |
| From Jul 2022 | 13:55–14:05 | 14:30–14:40 | 14:30–14:40 | 15:55–16:05 |

The [original online appendix](https://www.ecb.europa.eu/pub/pdf/annex/Appendix_Measuring_Euro_Area_Monetary_Policy.pdf), §§A–D, documents scheduling exceptions, Reuters Tick History, minute-level last-observation carry-forward and an earlier release-after interval ending at **14:15**, not 14:10. The table follows this exact workbook's Notes. Separate scheduled intervals need not mean independent quote errors, especially for stale quotes. Shared intervals do not by themselves establish tick-level implementation. Raw tick identifiers and timestamps are not included.

For a yield in basis points let the four endpoints be a,b,c,d. Release S=b−a; conference C=d−c; total T=d−a. Then T−S−C=c−b. Requiring equality to zero before July 2022 would discard a genuine gap. If b=c and the common endpoint has additive independent error e, its contribution to Cov(S,C) is −Var(e). That is a mechanism, not an estimate of its importance. Do not extend simple additive bookkeeping blindly to percentage returns.

## Counts of complete same-instrument observations in both windows

Each tab has the same 315 unique dates, beginning 1999-01-07; 43 conference rows have no finite observation in the selected columns. Dates are parsed as Excel dates or DD/MM/YYYY text before matching. Each group below also has the same number of complete triples when the total window is required.

| Selection | Through Jun 2022 | Of those, since Jan 2019 | From Jul 2022 |
|---|---:|---:|---:|
| All date rows | 288 | 28 | 27 |
| OIS 1M, 3M, 6M, 1Y jointly | 245 | 28 | 27 |
| German yields 2Y, 5Y, 10Y jointly | 245 | 28 | 27 |
| OIS 2Y alone | 236 | 28 | 27 |
| OIS 2Y, 5Y, 10Y jointly | 101 | 28 | 27 |
| Both 2Y/5Y/10Y curves and STOXX50 jointly | 101 | 28 | 27 |

The 2019 cutoff is a nearby calendar comparator, not a matched control or selected outcome sample. Yields are in basis points; STOXX50 is the workbook header for an equity-index percentage change. German sovereign yields and OIS are not interchangeable. A curve common to both countries need not have identical economic exposures.

**Why not a causal experiment?** The [first new-format decision](https://www.ecb.europa.eu/press/pr/date/2022/html/ecb.mp220721~53e5bdd317.en.html) combined a 50 bp hike with approval of the Transmission Protection Instrument. Timing, communication, inflation and policy regime vary together. All 27 shared-window meetings were Thursdays; 14:30 Frankfurt coincided with 08:30 New York on 25 (time-zone check, not verified surprise-release dates). This could move US news into the common endpoint rather than the conference alone. Appendix E, Table E.1 of Altavilla et al. studies US jobless claims in the old design; that does not settle contamination in the new one. Before interpreting any new ECB result, audit exceptional meetings and actual US releases by timestamp. Only 27 new-format meetings limit power. Contrasting nominally disjoint and shared windows can stress-test transportability, not identify the effect of shared quotes.

## Replication limits and close precedents

* [Tuteja (2023), §2, Table 1](https://anshumaan-tuteja.github.io/assets/Papers/EA%20financial%20markets.pdf) counts opposing ECB release/conference OIS moves and cases where the latter dominates. The 2002–19 coverage check reproduces **191** paired short-rate events, not the table's effect estimates. Its reported conflicting counts of 105 (5Y) and 96 (10Y) exceed the pinned workbook's **81 and 82** respective available pairs. Current raw columns alone cannot produce those figures. A different vintage, replacement series, or imputation could matter; the discrepancy remains unresolved.
* [Hubert and Portier (2025), WP 999, Table 7 and note 10](https://www.banque-france.fr/index.php/system/files/2025-07/WP999.pdf) distinguish opposing OIS signals over 1 bp apart. The Nov 2001–Jun 2023 audit finds **221** short-curve pairs, equal to their 158 + 63 events. We did not reconstruct the classification or regressions.
* [Herbert, Hubert and Lé, WP 1017, updated 2026](https://www.banque-france.fr/index.php/en/publications-and-statistics/publications/when-does-monetary-policy-matter-policy-stance-vs-term-premium-news) compare target versus path news *within* FOMC statements. That is not the same as comparing sequential intervals. Reversal counting itself is not new.

## Alternative international question screened, not tested

Does sticky dollar invoicing insulate export volumes from domestic tightening, or can flexible prices and high substitution transmit a change via supply? Compare [Gopinath et al. (2020)](https://doi.org/10.1257/aer.20171201) with [McLeay and Tenreyro, §V.B](https://doi.org/10.1093/qje/qjaf043) and [their replication deposit](https://doi.org/10.7910/DVN/SASVME). A dollar-value response is not a quantity response. A matched price/volume decomposition with and without conditioning on contemporaneous FX would avoid treating dollar values as volumes, but not identify a causal mediation channel. Comparable product quantities, prices, and the implications of conditioning on a post-policy variable need to be resolved before this becomes a credible discriminator. This was not the selected study; no estimate or replication is claimed.
