# Legacy known-result pipeline check, NOT a Phase III candidate or retest.
# Run from the directory containing inference.R.
source("inference.R")
args <- commandArgs(trailingOnly=TRUE)
path <- if(length(args)) args[1] else "../../followup/phase2/results/vintage_d_forecasts.csv"
x <- read.csv(path)
t <- as.Date(x$origin); yr <- as.integer(format(t,'%Y'))
clock <- 12L*(yr-2020L) + as.integer(format(t,'%m'))
stopifnot(nrow(x)==67,length(unique(clock))==67,min(clock)==1,max(clock)==68)
chk <- function(x=x,unit,tt,yrs,B) paired(tt, unit, yrs, x$y, x$D,
                    x$no_change,6,1:68, B=B)
res <- chk(x,rep('US',67),clock,yr,49999L)
d <- abs(x$D-x$y) - abs(x$momentum-x$y)
H <- hac(replace(numeric(68),clock,d),as.numeric(1:68 %in% clock),6)
stopifnot(abs(res$candidate-1.2030401)<1e-6,abs(res$control-.981419)<1e-6,
          abs(2*pnorm(-abs(mean(d)/H['se']))-.0824)<.0001,
          res$check=='insufficient_support')
# A software metamorphic test only: duplicate the same vectors under mock
# keys. Synchronized clustering cannot generate fake precision by doing so.
p <- chk(rbind(x,x),rep(c('key1','key2'),each=67),rep(clock,2),rep(yr,2),49999L)
keep <- grep('^(hac|block|delta)',names(res),value=TRUE)
stopifnot(all.equal(p[keep],res[keep],tolerance=1e-11)==TRUE)
bad <- try(chk(rbind(x,x),rep('same',134),rep(clock,2),rep(yr,2),10L),silent=TRUE)
stopifnot(inherits(bad,"try-error"),complete_blocks(c(1,1,0,1,1,1),2)==2,
          all(is.na(cbb(1:2,rep(1,2),3))),is.na(cbb(1:4,1:4,2)['pct_upper']))
write.csv(res,'results/legacy_fixture.csv',row.names=FALSE)
cat('Legacy smoke test passed: 67 D rows, calendar HAC(6) momentum p(two-sided)=',
    2*pnorm(-abs(mean(d)/H['se'])),'. Mock-key duplication invariance and guard checks passed.\n')
