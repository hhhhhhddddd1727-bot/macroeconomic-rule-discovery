# Additional checks AFTER initial fits/examination of published output labels.
# Source national.R first in this session. No published numbers used as inputs.
if(!exists("htrain")) source("national.R")
# AR/starts and joint cases are not fully defined by the prose. Coefficient
# labels in results/metrics/results.json identify d0, d1, start_gap, start1,
# start2, and stock. Retain initial proxy errors rather than overwrite them.
i <- match(homes$origin,quarter)
h <- transform(homes,lag2=C[i-1]-C[i-2],start1=S[i-1],start2=S[i-2])
hr <- subset(h,origin<"2000Q1")
ht <- subset(h,origin>="2000Q1")
hc <- assess("housing_supplement",hr,ht,list(AR_starts=y~lagC+lag2+starts+start1+start2,
           joint=y~mature+stock+starts+level+lagC+lag2,mature=y~mature+starts),
           "mature",c("AR_starts","joint"),list(full=rep(TRUE,nrow(ht))),c(4,8,12))
save_table(do.call(rbind,allmetrics[c("housing_supplement_expanding","housing_supplement_fixed")]),"housing_supplement_metrics")
save_table(inference_results$housing_supplement,"housing_supplement_coefficients")
save_table(matched$housing_supplement,"housing_supplement_paired")
# Rebuild ADF t with BIC selection on a common sample, refit using all
# available lags at chosen order. KPSS uses long-run variance of demeaned series.
unit_tests <- function(a,maxlag,L) {
  x <- diff(a)
  fit <- function(k,skip) {
    idx <- (skip+1):length(x)
    X <- matrix(a[idx],ncol=1)
    if(k>0) X <- cbind(X,matrix(x[outer(idx,seq_len(k),"-")],ncol=k))
    lm(x[idx]~X)
  }
  k <- which.min(sapply(0:maxlag,function(k) BIC(fit(k,maxlag))))-1
  z <- fit(k,k)
  u <- a-mean(a)
  lrv <- sum(u^2)+2*sum(sapply(1:L,function(i) (1-i/(L+1))*sum(u[-seq_len(i)]*u[seq_len(length(u)-i)])))
  data.frame(adf_stat=unname(coef(summary(z))[2,3]),adf_lags=k,adf_n=nobs(z),
             kpss_stat=sum(cumsum(u)^2)/(length(a)*lrv),kpss_lags=L)
}
diagnose <- function(d,series,sample) {
  if(sample=="strict") d <- head(d,-1)
  H <- series=="housing"; L <- if(H) 4 else 12
  forms <- if(H) list("Mature pipeline"=y~mature+starts,"Total pipeline"=y~stock+starts) else
                 list("Signed pressure interaction"=y~m+x+p+xp,"Additive distinct windows"=y~m+x+p)
  fits <- fitall(d,forms)
  z <- fits[[1]]
  X <- model.matrix(z)
  fn <- drop(scale(fitted(z)))
  shift <- as.integer(substr(d$origin,1,4)>="1984")
  C <- if(H) with(d,cbind(mature^2,starts^2,mature*starts)) else with(d,cbind(x^2,p^2))
  cols <- list(RESET=cbind(fn^2,fn^3),shift_1984=X*shift,curvature=C)
  est <- do.call(rbind,lapply(names(fits),function(k)
    do.call(rbind,lapply(c(L/2,L,L*2),function(lag)
      data.frame(model=k,inference(fits[[k]],lag,TRUE))))))
  vif <- do.call(rbind,lapply(names(fits),function(k) {
    xx <- model.matrix(fits[[k]])[,-1]
    data.frame(model=k,term=colnames(xx),VIF=diag(solve(cor(xx))),condition=kappa(scale(xx),exact=TRUE))
  }))
  reg <- unique(unlist(lapply(forms,all.vars)))
  station <- do.call(rbind,lapply(reg,function(nm) data.frame(term=nm,unit_tests(d[[nm]],if(H) 8 else 12,L))))
  wald <- do.call(rbind,lapply(names(cols),function(nm) {
    extra <- cols[[nm]]
    f <- lm(d$y~X+extra-1)
    j <- ncol(X)+seq_len(ncol(extra))
    b <- coef(f)[j]; V <- nwvcov(f,L,TRUE)[j,j]
    W <- sum(b*solve(V,b))
    data.frame(check=nm,chi_square=W,df=length(j),p=pchisq(W,length(j),lower.tail=FALSE))
  }))
  if(!H) {
    b <- residuals(lm(xp~m+x+p,d))
    cat("Labor",sample,": largest residualized product SS share",max(b^2)/sum(b^2),"at",d$origin[which.max(b^2)],"\n")
  }
  lapply(list(estimates=est,VIF=vif,stationarity=station,wald=wald),function(x) data.frame(series=series,sample=sample,x))
}
diag <- list()
for(s in c("housing","labor")) for(t in c("initial","strict"))
  diag[[paste(s,t)]] <- diagnose(if(s=="housing") htrain else revised$train,s,t)
for(v in names(diag[[1]])) {
  x <- do.call(rbind,lapply(diag,"[[",v))
  if(v=="wald") {
    x <- subset(x,sample=="initial")
    x$p_holm_six <- p.adjust(x$p,"holm")
    print(x,row.names=FALSE,digits=6)
  }
  save_table(x,paste0("diagnostic_",v))
}
