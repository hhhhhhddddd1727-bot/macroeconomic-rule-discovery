source('utilities.R')
x <- read.csv('scratch/fiscal_python_final.csv')
q <- read.csv('scratch/fiscal_final_R_forecasts.csv')
stopifnot(setequal(x$panel,c('joint','time')))
for(p in c('time','joint')) {
  compare(paste0('fiscal_',p),x[x$panel==p,],q[q$panel==p,],
          c('unit','origin','target'),c('actual','zero','naive','unscaled',
                     'mean3','median3','ols','lad','candidate'))
}
