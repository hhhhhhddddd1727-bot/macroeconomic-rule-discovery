# Release paper sections 3-6, initial US protocols, payroll and diagnostic designs.
source("common.R")
cat(R.version.string,"; revised and ALFRED US screens\n")
series <- function(id) {
  z <- read.csv(rawfile("input",paste0(id,".csv")))
  stopifnot(!anyDuplicated(z[,1]))
  setNames(z[,2],z[,1])
}
# Rolling OLS uses the same direct horizon in every training row. All fits include
# an intercept. In ALFRED, archived evaluation rows enter only after their cutoff.
rollfit <- function(hist,target,forms,bridge=hist[0,]) {
  z <- rbind(hist,bridge,target)
  stopifnot(all(complete.cases(z)), all(hist$end<=target$origin[1]),all(target$end>target$origin))
  X <- lapply(forms,function(f) model.matrix(f,z))
  rows <- nrow(hist)+nrow(bridge)+seq_len(nrow(target))
  A <- as.data.frame(lapply(X,function(x) vapply(rows,function(i) {
    past <- z$end<=z$origin[i]
    b <- lm.fit(x[past,,drop=FALSE],z$y[past])$coefficients
    sum(x[i,]*b)
  },numeric(1))))
  data.frame(zero=0,A)
}
allmetrics <- list(); inference_results <- list(); matched <- list()
assess <- function(name,fit,test,forms,cand,rivals,periods,ks,seed=1352026,primary="expanding",bridge=fit[0,]) {
  fixed <- fitall(fit,forms)
  x <- list(fixed=forecast(fixed,test),expanding=rollfit(fit,test,forms,bridge))
  for(method in names(x)) {
    nm <- paste(name,method,sep="_")
    allmetrics[[nm]] <<- data.frame(study=name,method=method,by_period(test$y,x[[method]],periods))
  }
  yhat <- x[[primary]]
  matched[[name]] <<- do.call(rbind,lapply(ks,function(k)
    data.frame(study=name,method=primary,paired(test$y,yhat,cand,rivals,k=k,seed=seed))))
  L <- if(name=="housing") 4 else 12
  inference_results[[name]] <<- do.call(rbind,lapply(names(fixed),function(nm)
    data.frame(study=name,model=nm,inference(fixed[[nm]],L,TRUE))))
  save_table(data.frame(origin=test$origin,actual=test$y,yhat),paste0(name,"_rows"),FALSE)
  cat("\n",name,": train ",nrow(fit),", test ",nrow(test),", ",primary,"\n",sep="")
  print(summary_errors(test$y,yhat),row.names=FALSE,digits=7)
  list(fit=fixed,train=fit,test=test,yhat=yhat,fixed=x$fixed,expanding=x$expanding)
}
# Housing: use calendar quarters, prior four stock dates, current four
# completion dates. The exact secondary AR/starts design is not specified in
# the written protocol; report a one-lag change plus starts-gap comparator.
mo <- month_seq("1970-01","2025-12")
Q <- function(z) matrix(unname(z[paste0(mo,"-01")]),nrow=3)
C <- colSums(Q(series("COMPU1USA")))/12
S <- colSums(Q(series("HOUST1F")))/12
U <- Q(series("UNDCON1USA"))[3,]; M <- pmax(U-S,0)
quarter <- paste0(substr(mo[seq(1,length(mo),3)],1,4),"Q",1:4)
capacity <- function(B,i) {
  den <- sum(B[i-1:4])
  if(den>0) B[i]*sum(C[i-0:3])/den-C[i] else 0
}
homes <- do.call(rbind,lapply(which(quarter>="1975Q1" & quarter<="2025Q3"),function(i) {
  data.frame(origin=quarter[i],end=quarter[i+1],y=C[i+1]-C[i],starts=S[i]-C[i],
             mature=capacity(M,i),stock=capacity(U,i),lagC=C[i]-C[i-1],level=U[i])
}))
htrain <- subset(homes,origin<"2000Q1"); htest <- subset(homes,origin>="2000Q1")
housing <- assess("housing",htrain,htest,
  list(mature=y~mature+starts,stock=y~stock+starts,AR1_starts_proxy=y~lagC+starts,
       joint_proxy=y~level+stock+mature+starts),
  "mature",c("stock","zero","AR1_starts_proxy"),
  list(full=rep(TRUE,nrow(htest)),pre2020=htest$end<"2020Q1",from2022=htest$origin>="2022Q1"),c(4,8,12))
# Labor: enforce exact terminal Saturday and non-overlapping within-ratio
# comparisons. No interpolation or use of the previous week when a value is absent.
saturday <- function(t) {
  d <- as.Date(paste0(plus_month(t,1),"-01"))-1L
  d-(as.POSIXlt(d)$wday+1L)%%7L
}
clip <- function(z) pmax(-log(2),pmin(log(2),z))
labor_features <- function(t,v,after,pay=FALSE) {
  z <- if(pay) "PAYEMS" else "UNRATE"
  r <- unname(v[[z]][paste0(plus_month(t,0:-6),"-01")])
  end <- plus_month(t,6)
  target <- unname(after[[z]][paste0(end,"-01")])
  weeks <- as.character(saturday(t)-7*(0:20))
  i <- v$ICSA[weeks]; c <- v$CCSA[weeks]
  if(anyNA(c(r,target,i,c))) return(NULL)
  stopifnot(all(c(r,target,i,c)>0))
  odds <- function(w) sum(c[w])/sum(i[w])
  x <- clip(log(mean(i[1:4])/mean(i[5:17])))
  p <- clip(log(odds(5:8)/odds(9:21)))
  cc <- clip(log(mean(c[1:4])/mean(c[5:17])))
  change <- function(now,prior) if(pay) 100*log(prior/now) else now-prior
  data.frame(origin=t,end=end,y=change(target,r[1]),m=change(r[1],r[4]),x=x,p=p,xp=x*p,cc=cc,
             as.list(setNames(change(r[1:6],r[2:7]),paste0("d",1:6))))
}
claims <- read.csv(rawfile("input","claims.csv"))
stopifnot(!anyDuplicated(claims[,1]))
full <- list(UNRATE=series("UNRATE"),ICSA=setNames(claims$ICSA,claims[,1]),CCSA=setNames(claims$CCSA,claims[,1]))
labor <- do.call(rbind,lapply(month_seq("1968-01","2024-12"),labor_features,v=full,after=full))
variants <- list(interaction=y~m+x+p+xp,additive=y~m+x+p,initial=y~m+x,concurrent=y~m+x+cc,
                 AR6=ar6,momentum=y~m,drift=y~1)
split <- function(d) list(full=rep(TRUE,nrow(d)),pre2020=d$end<"2020-01",
                          spanning=d$end>="2020-01"&d$origin<"2022-01",from2022=d$origin>="2022-01")
f <- subset(labor,end<="2000-01"); test <- subset(labor,origin>="2000-01")
# Revised expanding histories must include Aug-Dec 1999 origins as their
# endpoints mature. These rows are unavailable at the first fit, not forever.
revised <- assess("revised",f,test,variants,"interaction",c("additive","zero","AR6","concurrent"),
                  split(test),c(6,12,24),bridge=subset(labor,origin<"2000-01" & end>"2000-01"))
zs <- c("UNRATE","ICSA","CCSA","PAYEMS")
V <- lapply(setNames(zs,zs),function(id) read_periods(if(id=="PAYEMS")
  datafile("teams","validation","data","PAYEMS_periods.zip") else rawfile("vintage_input",paste0(id,"_periods.zip"))))
init <- lapply(V,snapshot,asof="2010-04-15")
origins <- month_seq("2010-03","2024-12")
snapshots <- lapply(origins,function(t) lapply(V,snapshot,asof=cutoff(t)))
targets <- lapply(origins,function(t) lapply(V[c("UNRATE","PAYEMS")],snapshot,asof=cutoff(plus_month(t,6))))
vintage <- function(pay) {
  f <- do.call(rbind,lapply(month_seq("1968-01","2009-09"),labor_features,v=init,after=init,pay=pay))
  test <- do.call(rbind,lapply(seq_along(origins),function(j)
    labor_features(origins[j],snapshots[[j]],targets[[j]],pay)))
  cat("Omitted origins:",paste(setdiff(origins,test$origin),collapse=", "),"\n")
  assess(if(pay) "payroll" else "vintage",f,test,variants,"interaction",
         c("additive","zero","drift","AR6","concurrent"),split(test),c(6,12,24),
         if(pay) 302641 else 1352026, if(pay) "fixed" else "expanding")
}
vr <- vintage(FALSE); pay <- vintage(TRUE)
stopifnot(identical(vr$test$origin,pay$test$origin))
sel <- match(vr$test$origin,revised$test$origin)
allmetrics$matched <- data.frame(study="revised",method="expanding",period="same_as_vintage",
                                 summary_errors(revised$test$y[sel],revised$yhat[sel,]))
transfer <- sapply(vr$fixed,function(x) if(sd(x)>1e-12) cor(x,pay$test$y,method="spearman") else NA_real_)
save_table(data.frame(model=names(transfer),rho=as.numeric(transfer)),"payroll_transfer")
paycheck <- vapply(match(pay$test$origin,origins),function(j) {
  z <- targets[[j]]$PAYEMS
  unname(100*log(z[paste0(origins[j],"-01")]/z[paste0(plus_month(origins[j],6),"-01")]))
},numeric(1))
allmetrics$paycheck <- data.frame(study="payroll",method="fixed",period="endpoint_vintage_both_levels",
                                 summary_errors(paycheck,pay$yhat))
offsets <- function(obj) {
  q <- obj$test$origin
  id <- (as.integer(substr(q,6,7))-1)%%6+1
  loss <- abs(obj$test$y-obj$yhat$interaction)-abs(obj$test$y-obj$yhat$additive)
  data.frame(offset=1:6,n=as.vector(table(id)),candidate_minus_additive=as.vector(tapply(loss,id,mean)))
}
save_table(rbind(data.frame(study="vintage",offsets(vr)),data.frame(study="payroll",offsets(pay))),"semiannual")
save_table(do.call(rbind,allmetrics),"national_metrics")
save_table(do.call(rbind,inference_results),"national_coefficients")
save_table(do.call(rbind,matched),"national_paired")
saveRDS(list(housing=htrain,labor=f),"_local/diagnostic_data.rds")
