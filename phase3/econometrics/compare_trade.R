source('utilities.R')
q <- read.csv('scratch/trade_R_forecasts.csv')
x <- read.csv('../theory/private/t1_ledger.csv')
compare('trade',x,q,c('iso3','target'),
        c('actual','candidate','matched','zero','persist','train_median'))
