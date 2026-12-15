# Independent replication: all computations below use base/recommended R.
options(stringsAsFactors=FALSE, digits=15, warn=1)
RNGkind("Mersenne-Twister", "Inversion", "Rejection")
root <- Sys.getenv("MR_INPUTS", "../..")
datafile <- function(...) file.path(root, ...)
rawfile <- function(...) datafile("macroeconomic-rule-discovery","data","raw", ...)
invisible(lapply(c("results","_local"), function(d) dir.create(d, showWarnings=FALSE)))
save_table <- function(x, nm, publish=TRUE) {
  f <- file.path(if(publish) "results" else "_local", paste0(nm, ".csv"))
  write.csv(x, f, row.names=FALSE, na="")
}
month_seq <- function(a,b) format(seq(as.Date(paste0(a,"-01")),as.Date(paste0(b,"-01")),by="month"),"%Y-%m")
plus_month <- function(t,j) {
  z <- as.integer(substr(t,1,4))*12L + as.integer(substr(t,6,7)) - 1L + j
  sprintf("%04d-%02d", z%/%12L, z%%12L+1)
}
cutoff <- function(t) paste0(plus_month(t,1),"-15")
read_periods <- function(path) {
  name <- grep("csv$", unzip(path,list=TRUE)$Name, value=TRUE)
  stopifnot(length(name)==1L)
  f <- unz(path, name, open="r")
  on.exit(close(f))
  v <- read.csv(f, na.strings=c(".", ""), colClasses=c("character","numeric","character","character"))
  stopifnot(identical(names(v)[c(1,3,4)],c("period_start_date","realtime_start_date","realtime_end_date")))
  names(v) <- c("date","value","start","end")
  v$end[is.na(v$end)] <- "9999-12-31"
  v <- v[order(v$date,v$start),]
  stopifnot(!anyNA(v$date),!anyNA(v$start),all(v$start<=v$end),
            !any(v$date[-1]==v$date[-nrow(v)] & v$start[-1]<=v$end[-nrow(v)]))
  v
}
snapshot <- function(v,asof) {
  w <- v[v$start<=asof & v$end>=asof,]
  stopifnot(!anyDuplicated(w$date))
  setNames(w$value,w$date)
}
# Bartlett kernel sandwich; scores x_t * residual_t, no prewhitening.
nwvcov <- function(fit,L=6,adjust=FALSE) {
  X <- model.matrix(fit)
  n <- nrow(X)
  stopifnot(n>L, fit$rank==ncol(X))
  st <- X*residuals(fit)
  S <- crossprod(st)
  for (h in seq_len(L)) {
    C <- crossprod(st[-seq_len(h),,drop=FALSE],st[seq_len(n-h),,drop=FALSE])
    S <- S+(C+t(C))*(1-h/(L+1))
  }
  A <- solve(crossprod(X))
  (A %*% S %*% A)*if(adjust) n/(n-ncol(X)) else 1
}
inference <- function(fit,L=6,adjust=FALSE) {
  b <- coef(fit); se <- sqrt(diag(nwvcov(fit,L,adjust)))
  data.frame(n=nobs(fit),lags=L,df_corrected=adjust,term=names(b),estimate=b,se=se,
             low=b-qnorm(.975)*se,high=b+qnorm(.975)*se,p=2*pnorm(-abs(b/se)),row.names=NULL)
}
fitall <- function(d,forms) lapply(forms,function(f) lm(f,data=d,na.action=na.fail))
forecast <- function(fits,d) {
  yhat <- as.data.frame(lapply(fits,function(f) as.numeric(predict(f,d))))
  data.frame(zero=0, yhat)
}
# All rows in the same resample use common block starts across model contrasts.
blocks <- function(n,k=12,B=5000,seed=1352026) {
  set.seed(seed)
  starts <- matrix(sample.int(n,ceiling(n/k)*B,replace=TRUE)-1,nrow=ceiling(n/k))
  j <- seq_len(n)-1
  (starts[j%/%k+1,,drop=FALSE] + j%%k) %% n + 1L
}
summary_errors <- function(actual,pred) {
  E <- actual-as.matrix(pred)
  stopifnot(all(is.finite(E)))
  data.frame(model=names(pred),n=nrow(pred),MAE=colMeans(abs(E)),RMSE=sqrt(colMeans(E^2)),
             signed=colMeans(E),row.names=NULL)
}
by_period <- function(actual,pred,periods) do.call(rbind,lapply(names(periods),function(nm) {
  i <- periods[[nm]]
  data.frame(period=nm,summary_errors(actual[i],pred[i,,drop=FALSE]))
}))
paired <- function(actual,pred,candidate,controls=setdiff(names(pred),candidate),k=12,seed=1352026,B=5000,L=6) {
  # Consistent convention throughout this audit: candidate absolute loss MINUS comparator.
  n <- length(actual)
  I <- blocks(n,k,B,seed)
  do.call(rbind,lapply(controls,function(nm) {
    loss0 <- abs(pred[[nm]]-actual)
    d <- abs(pred[[candidate]]-actual)-loss0
    boot <- colMeans(matrix(d[I],n))
    q <- quantile(boot,c(.025,.975),names=FALSE)
    w <- inference(lm(d~1),L)
    data.frame(candidate=candidate,control=nm,n=n,block=k,draws=B,seed=seed,
               delta=mean(d),relative_gain=-mean(d)/mean(loss0),win=mean(d<0),
               boot_low=q[1],boot_high=q[2],HAC_SE=w$se,HAC_low=w$low,HAC_high=w$high,HAC_p=w$p)
  }))
}
ar6 <- as.formula(paste("y~",paste0("d",1:6,collapse="+")))
