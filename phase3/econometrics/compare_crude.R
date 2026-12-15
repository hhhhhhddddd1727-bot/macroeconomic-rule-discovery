source('utilities.R')
x <- read.csv('../theory/gasoline/private/wti_diagnostic.csv')
q <- read.csv('scratch/crude_R_forecasts.csv')
compare('crude',x,q,'date',c('actual','zero','momentum','Z','AR','cost',
                     'regional','matched','T2','slope','neutral'))
