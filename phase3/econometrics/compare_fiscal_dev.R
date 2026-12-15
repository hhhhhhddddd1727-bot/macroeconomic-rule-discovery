source('utilities.R')
x <- read.csv('scratch/fiscal_python_dev.csv')
q <- read.csv('scratch/fiscal_development_R_forecasts.csv')
compare('fiscal_development',x,q,c('unit','origin','target'),
        c('actual','naive','lag1','lag2','zero','unscaled','mean3','median3','candidate','ols','lad'))
