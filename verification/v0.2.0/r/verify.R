options(width=110)
cat(R.version.string,"; jsonlite",as.character(packageVersion("jsonlite")),"\n")
tab <- function(nm) read.csv(file.path("results",paste0(nm,".csv")))
first <- tab("original_discrepancies"); second <- tab("followup_discrepancies")
ci <- tab("bootstrap_differences"); gate <- tab("D_gates")
n <- sum(first$n)+sum(second$n)
f <- sum(first$n[grepl("forecasts",first$check)]) + sum(second$n[grepl("forecast series",second$check)])
cat("Comparison groups:",nrow(first)+nrow(second),"\n")
cat("Deterministic fields including any available private comparators:",n,"\n")
cat("Compared forecast cells (not distinct observations):",f,"\n")
cat("Discrepancies over numerical tolerances:",sum(first$failures)+sum(second$failures),"\n")
cat("A-D bootstrap pairs:",nrow(ci),"; largest absolute endpoint difference:",
    max(abs(c(ci$R_minus_released_low,ci$R_minus_released_high))),"\n")
cat("Endpoint sign changes:",sum(!ci$lower_sign_same)+sum(!ci$upper_sign_same),"\n")
cat("D passed",sum(gate$pass),"of",nrow(gate),"benchmark gates. Overall:",all(gate$pass),"\n")
stopifnot(nrow(first)>=36,nrow(second)>=61,nrow(ci)==20,
          sum(first$failures)==0,sum(second$failures)==0,
          nrow(gate)==4,!gate$pass[gate$control=="zero"],sum(gate$pass)==3)
