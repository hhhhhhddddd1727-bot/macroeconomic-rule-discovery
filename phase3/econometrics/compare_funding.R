source('utilities.R')
q <- read.csv('scratch/funding_R_forecasts.csv')
x <- read.csv('../monetary/funding/results/development.csv')
q$target_end <- q$target; q$clock_proxy <- q$clock
compare('funding',x,q,c('origin','clock_proxy','target_end'),c('actual','persistence',
    'median5','AR','linear','matched','A3','A4','A3_neutral','A4_neutral','A3_slope',
    'A4_slope','A3_active','A4_active','n_fit'))
