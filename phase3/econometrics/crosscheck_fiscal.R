# Secondary arithmetic comparisons on the two validation ledgers.
source('utilities.R')
s <- read.csv('validation/b3_scores.csv')
a <- read.csv('validation/b3_contrasts.csv')
g <- read.csv('validation/b3_decision.csv')
for(p in c("time","joint")) {
    input <- function(k) read.csv(paste0('results/fiscal_',p,'_',k,'.csv'))
    m <- input('metrics')
    m$mae <- m$MAE; m$rmse <- m$RMSE; m$mae_active <- m$active_MAE; m$mae_inactive <- m$inactive_MAE
    compare(paste0(p,'_scores'),s[s$panel==p,],m,'model',
            c('mae','rmse','bias','mae_active','mae_inactive'),1e-8)
    b <- input('block_gate')
    b$comparator <- b$control; b$years <- b$L
    compare(paste0(p,'_blocks'),a[a$panel==p,],b[b$control%in%c('zero','lad'),],
             c('comparator','years'),c('gain','lower','upper'),1e-8)
    u <- input('gates'); v <- g[g$panel==p,]
    stopifnot(u$pass==as.logical(v$candidate_gate),!u$pass,!u$overlay,
              u$n==v$n,u$countries==v$economies,u$active==v$m_nonzero,
              abs(u$absolute-v$min_advantage)<1e-8,abs(u$percent-v$min_percent)<1e-8)
}
