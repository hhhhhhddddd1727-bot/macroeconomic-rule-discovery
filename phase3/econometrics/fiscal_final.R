# For authorized validation only. Check the lock and source content digest.
source('fiscal.R')
arg <- commandArgs(trailingOnly=TRUE)
stopifnot(length(arg)==1L,grepl('^[a-f0-9]{64}$',arg[1]))
a <- read.csv('results/fiscal_development_agreement.csv')
g <- read.csv('results/fiscal_development_gates.csv')
stopifnot(all(a$beyond==0),g$advance,all(a$n==g$n))
# Fresh resampling from original single-row-per-economy-year residuals;
# NumPy determines raw starts only, independent R defines blocks and scores.
original_blocks <- function(f) {
    years <- 2014:2024
    counts <- tabulate(match(f$target,years),length(years))
    stopifnot(all(counts>0))
    do.call(rbind,lapply(c(2L,3L),function(L) {
       a <- as.matrix(read.csv(paste0("scratch/starts_",L,".csv"),header=FALSE))
       stopifnot(nrow(a)==9999,ncol(a)==ceiling(11/L),all(a>=0),all(a<11))
       y <- matrix(0,nrow(a),11L)
       for(j in 0:10) y[,j+1] <- 1+(a[,1+j%/%L]+j%%L)%%11
       denom <- rowSums(matrix(counts[y],nrow(a)))
       do.call(rbind,lapply(controls,function(k) {
            r <- abs(f[[k]]-f$actual)-abs(f$candidate-f$actual)
            sums <- tapply(r,f$target,sum)
            stopifnot(identical(as.numeric(names(sums)),as.numeric(years)))
            b <- rowSums(matrix(sums[y],nrow(a)))/denom
            data.frame(control=k,L=L,gain=mean(r),
                       lower=quantile(b,.05/3,type=7,names=FALSE),
                       upper=quantile(b,1-.05/3,type=7,names=FALSE))
       }))
    }))
}
# Freeze the fixed refit entirely on the existing development archive.
raw <- calendar('../data/private/weo_dev.csv',devhash)
fitset <- construct(raw)
fit <- estimate(fitset[fitset$target%in%1984:2012,])
fitout(fit,'fiscal_final')
print(fit$certificate,digits=9,row.names=FALSE)
full <- calendar('../data/private/weo_validation.csv',arg[1],TRUE)
z <- full[!full$reserved & full$year<=2012,]
stopifnot(identical(as.list(raw),as.list(z)))
rows <- construct(full)
f <- predictors(rows[rows$target%in%2014:2024,],fit)
f$panel <- ifelse(f$reserved,'joint','time')
own_score('fiscal_final',f)
for(label in c('time','joint')) {
  keep <- f[f$panel==label,]
  gate <- test(keep,fit,label,TRUE)
}
