# Diagnostic only: last-actual SDMX metadata do not reconstruct releases.
source('utilities.R')
f <- read.csv("scratch/fiscal_final_R_forecasts.csv")
path <- '../data/private/weo_last_actual.csv'
check(path,'58a294ba42a94b64772f9cc99ae21972f1c7fb099495fcc96a3dfe6c3b621c58')
v <- read.csv(path)
stopifnot(!anyDuplicated(v$iso3))
available <- v$all_last[match(f$unit,v$iso3)]
complete <- !is.na(available)&available>=f$target
names <- c('candidate','zero','naive','unscaled','mean3','median3','ols','lad')
results <- do.call(rbind,lapply(c('time','joint'),function(label) {
   sel <- f$panel==label
   a <- f[sel&complete,]
   table <- t(vapply(a[names],function(u)scores(a$actual,u),numeric(3)))
   data.frame(panel=label,n_original=sum(sel),n_excluded=sum(sel&!complete),
              missing_label=sum(sel&is.na(available)),n_keep=nrow(a),units=length(unique(a$unit)),
              model=rownames(table),table)
}))
save_table(results,'fiscal_metadata_sensitivity')
print(results,digits=7,row.names=FALSE)
