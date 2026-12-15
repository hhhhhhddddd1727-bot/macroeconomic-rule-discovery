source('utilities.R')
q <- read.csv('scratch/rent_R_forecasts.csv')
x <- read.csv('../monetary/results/development.csv')
q$n_fit <- q$t-11L; q$target_end <- paste0(q$year+1L,'Q',q$q)
for(m in c('A1','A2')) {
   q[[paste0(m,'_slope')]] <- q[[paste0('slope_',m)]]
   q[[paste0(m,'_neutral')]] <- q[[paste0('off_',m)]]
   q[[paste0(m,'_active')]] <- as.integer(abs(q[[paste0('z_',m)]])>1e-10)
}
compare('rent',x,q,c('origin','target_end'),c('actual','persistence','mean20','AR',
    'macro','linear','matched','A1','A2','A1_neutral','A2_neutral','A1_slope',
    'A2_slope','A1_active','A2_active','n_fit'))
