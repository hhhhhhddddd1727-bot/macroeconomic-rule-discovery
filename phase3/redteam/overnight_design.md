# A3/A4 diagnostic extension

A3 and A4 were proposed after the first reviewer note. The NY Fed original
protocol and development raw response fragments were visible before this
addendum. I had not read any A3/A4 scores at this point. This is an internal
diagnostic lock, **not** an independent gate or public preregistration.

* Reconstruct the common effective dates, prediction targets, reference
  denominator and exposures from the pinned provider records. Verify every
  scored date using positional common-date lags (not merely weekdays), two
  dates ahead of the last effective date. The clock is after the usual
  publication and revision windows on the next common business date, not a
  first-print feed.
* Replace each fitted incremental contribution with the one two common
  observations earlier on common support. No newer data. Also separate
  active and inactive effects as in diagnostic_design.md.
* S and T both subtract EFFR. At each origin stratify by **current** change
  in EFFR versus prior common date. Report the share of active observations,
  gain within each stratum and total gain contribution. This is a coarse
  diagnostic, not identification; it leaves earlier common movements and
  their effects in the trailing reference medians.
* SOFR and BGCR volume are rounded separately. Check whether the sign of V
  minus its 20-observation trailing median could be indeterminate when each
  input lies within half a billion dollars of its reported value. Use
  conservative lower and upper ratios and separately recomputed medians
  for past bounds. Do not replace reported volumes in the forecast.
