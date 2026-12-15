source('utilities.R')
q <- read.csv('scratch/structural_R_forecasts.csv')
x <- read.csv('../structural/results/development.csv')
compare('structural',x,q,c('unit','origin','target','variant'),
        c('actual','zero','naive','trend','mean','matched','quadratic','candidate','exposure','ablation'))
q <- read.csv('scratch/capital_R_forecasts.csv')
x <- read.csv('../coordinator/results/capital_development_forecasts.csv')
compare('capital',x,q,c('country','year'),c('y','recent_persistence',
        'long_persistence','fixed_mean','controls','matched_linear','candidate'))
