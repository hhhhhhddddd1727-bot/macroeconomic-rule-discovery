source('utilities.R')
q <- read.csv('scratch/exchange_R_forecasts.csv')
x <- read.csv('../coordinator/results/exchange_development_forecasts.csv')
compare('exchange',x,q,c('country','year'),c('target','no_wedge','persistence',
    'two_year_mean','controls','gross_import','unrestricted','net'))
