# Reconstructed from Sections 7.1-7.3 and the four written follow-up protocols.
source("common.R")
cat(R.version.string, "; follow-up A-D\n")
spec <- list(drift=y~1,momentum=y~m,gap=y~m+gap,AR6=ar6,D=y~m+S15+S27)
# Recent history in reverse chronological order; ratios are unrounded.
design <- function(rate,d15,l27,unemp) {
  stopifnot(length(rate)==36)
  data.frame(m=rate[1]-rate[4],gap=rate[1]-mean(rate),
             S15=d15/unemp,S27=l27/unemp,as.list(setNames(-diff(rate[1:7]),paste0("d",1:6))))
}
symbols <- c(U="UNEMPLOY",F="CLF16OV",D="UEMP15OV",L="UEMP27OV")
archives <- lapply(symbols,function(s) read_periods(datafile("phase2-data","periods",paste0(s,".zip"))))
snap <- function(asof) lapply(archives,snapshot,asof=asof)
# Search interval intersections, not just each series' first date; no backfilling.
endpoint <- function(t) {
  a <- paste0(plus_month(t,6),"-01")
  z <- lapply(archives[c("U","F")],function(v) v[v$date==a & is.finite(v$value),])
  g <- merge(z$U,z$F,by="date")
  lo <- pmax(g$start.x,g$start.y)
  hi <- pmin(g$end.x,g$end.y,"2026-12-15")
  j <- which(lo<=hi)
  if (!length(j)) return(list(date=NA_character_,rate=NA_real_))
  i <- j[order(lo[j])[1]]
  list(date=lo[i],rate=100*g$value.x[i]/g$value.y[i])
}
drow <- function(t,v,train=FALSE) {
  dates <- paste0(plus_month(t,0:-35),"-01")
  a <- dates[1]; end <- paste0(plus_month(t,6),"-01")
  rate <- unname(100*v$U[dates]/v$F[dates])
  x <- design(rate,unname(v$D[a]),unname(v$L[a]),unname(v$U[a]))
  ep <- if(train) list(date="2020-01-15",rate=unname(100*v$U[end]/v$F[end])) else endpoint(t)
  asof <- if(train) "2020-01-15" else cutoff(t)
  miss <- function(expr,msg) if(isTRUE(expr)) msg
  reason <- c(miss(!is.finite(rate[1]),"origin U or F absent"),
              miss(anyNA(x[c("S15","S27")]),"duration shares unavailable"),
              miss(anyNA(rate),paste("rate history missing",paste(substr(dates[is.na(rate)],1,7),collapse="/"))),
              miss(!is.finite(ep$rate),"unavailable endpoint"),
              miss(!train && !is.na(ep$date) && ep$date<=asof,"target known"))
  data.frame(origin=t,cutoff=asof,endpoint=plus_month(t,6),release=ep$date,
             reason=paste(reason,collapse="; "),y=ep$rate-rate[1],x)
}
v0 <- snap("2020-01-15")
fit_dates <- month_seq("1996-12","2019-06")
train <- do.call(rbind,lapply(fit_dates,drow,v=v0,train=TRUE))
stopifnot(all(complete.cases(train)),all(train$reason==""),all(train$endpoint<="2019-12"))
fits <- fitall(train,spec)
planned <- month_seq("2020-01","2026-05")
allD <- do.call(rbind,lapply(planned,function(t) drow(t,snap(cutoff(t)))))
test <- allD[allD$reason=="",]
stopifnot(nrow(test)>=55, all(complete.cases(test)), all(test$release>test$cutoff))
calendar <- allD[c("origin","cutoff","endpoint","release","reason")]
save_table(calendar,"D_calendar")
pred <- forecast(fits,test)
save_table(data.frame(test,pred),"D_rows",FALSE)
save_table(train,"D_training",FALSE)
dcoef <- do.call(rbind,lapply(names(fits),function(nm) data.frame(model=nm,inference(fits[[nm]]))))
save_table(dcoef,"D_coefficients")
t <- test$origin
periods <- list(full=rep(TRUE,length(t)),in2020=t<"2021",from2021=t>="2021",
                in2021=t>="2021" & t<"2022",from2022=t>="2022")
Dmetric <- by_period(test$y,pred,periods)
save_table(Dmetric,"D_metrics")
Dpairs <- do.call(rbind,lapply(c("full","from2021"),function(nm) {
  i <- periods[[nm]]
  data.frame(period=nm,paired(test$y[i],pred[i,],"D"))
}))
save_table(Dpairs,"D_paired")
gate <- subset(Dpairs,period=="full" & control!="drift",select=c(control,relative_gain,delta,boot_high))
getmetric <- function(p,m) with(subset(Dmetric,period==p),setNames(get(m),model))
rmse <- getmetric("full","RMSE"); post <- getmetric("from2021","MAE")
gate <- transform(gate,RMSE_delta=unname(rmse["D"]-rmse[control]),
                  from2021_delta=unname(post["D"]-post[control]))
gate <- transform(gate,pass=relative_gain>=0.05 & delta<=-0.02 & boot_high<0 & RMSE_delta<=0 & from2021_delta<=0)
save_table(gate,"D_gates")
cat("D: training", nrow(train),"; planned",nrow(allD),"; scored",nrow(test),"; overall pass:",all(gate$pass),"\n")
print(subset(dcoef,model=="D"),digits=7,row.names=FALSE)
print(subset(Dmetric,period=="full"),digits=7,row.names=FALSE)
print(gate,row.names=FALSE,digits=6)
# A and B: read each univariate vintage-revised series separately. C: use the
# two archived source tables, confirm the stocks coincide across all panels.
dates <- month_seq("1994-01","2019-12")
source_vec <- function(folder,symbol) {
  x <- read.csv(datafile(folder,"raw",paste0(symbol,".csv")))
  stopifnot(identical(x[,1],paste0(dates,"-01")),all(x[,2]>0))
  x[,2]
}
U <- source_vec("phase2","UNEMPLOY"); F <- source_vec("phase2","CLF16OV")
temp <- source_vec("phase2","LNS13023653")
D <- source_vec("phase2-duration","UEMP15OV"); L <- source_vec("phase2-duration","UEMP27OV")
stocks <- read.csv(datafile("phase2-flows","inputs","stocks.csv"))
flows <- read.csv(datafile("phase2-flows","inputs","flows.csv"))
stopifnot(all(U==source_vec("phase2-duration","UNEMPLOY")), all(F==source_vec("phase2-duration","CLF16OV")),
          all(U<=F & D<=U & L<=D),all(stocks$UNEMPLOY==U),all(stocks$CLF16OV==F),
          all(stocks$LNS15000000>0),all(flows[,-1]>=0),
          identical(stocks[,1],paste0(dates,"-01")),
          identical(flows[,1],paste0(month_seq("2007-01","2019-06"),"-01")))
r <- 100*U/F; v <- 100*temp/F
abcrow <- function(t) {
  i <- match(t,dates)
  a <- log(D[i]/U[i-3])
  data.frame(origin=t,y=r[i+6]-r[i],dv=v[i]-v[i-3],Alog=a,G=log(L[i]/D[i-3])-a,
             design(r[i-0:35],D[i],L[i],U[i]))
}
training <- do.call(rbind,lapply(month_seq("1996-12","2009-06"),abcrow))
testabc <- do.call(rbind,lapply(month_seq("2010-01","2019-06"),abcrow))
fitabc <- fitall(training,c(spec,list(A=y~m+gap+dv,B0=y~m+Alog,B=y~m+Alog+G)))
Cf <- function(t) {
  i <- match(t,dates); j <- match(paste0(t,"-01"),flows[,1])
  z <- c(F[i]-U[i],U[i],stocks$LNS15000000[i])
  ids <- c(170:172,174:176,178:180)
  counts <- matrix(as.numeric(flows[j,paste0("LNS",ids,"00000")]),3,3)
  step6 <- function(P) {
    stopifnot(all(is.finite(P)),all(P>=0),max(abs(rowSums(P)-1))<1e-12)
    mass <- z[seq_len(nrow(P))]; mass <- mass/sum(mass)
    for(h in 1:6) mass <- mass %*% P
    100*mass[2]/sum(mass[1:2])-r[i]
  }
  eu <- counts[1:2,1:2]
  eun <- counts/rowSums(counts)
  mix <- eun
  trailing <- colSums(flows[j-1:36,c("LNS17200000","LNS17600000")])
  mix[3,1:2] <- sum(eun[3,1:2])*trailing/sum(trailing)
  data.frame(EU=step6(eu/rowSums(eu)),C=step6(eun),mix36=step6(mix))
}
predabc <- cbind(forecast(fitabc,testabc),do.call(rbind,lapply(testabc$origin,Cf)))
save_table(data.frame(testabc,predabc),"ABC_rows",FALSE)
coefs <- do.call(rbind,lapply(names(fitabc),function(nm) data.frame(model=nm,inference(fitabc[[nm]]))))
save_table(coefs,"ABC_coefficients")
m <- by_period(testabc$y,predabc,list(full=rep(TRUE,nrow(testabc)),early=testabc$origin<"2015",late=testabc$origin>="2015"))
save_table(m,"ABC_metrics")
rivals <- list(A=c("gap","zero","drift"),B=c("B0","zero","drift","D","AR6","gap"),C=c("EU","mix36","zero","drift","gap","AR6"))
p <- do.call(rbind,lapply(names(rivals),function(k) paired(testabc$y,predabc,k,rivals[[k]])))
save_table(p,"ABC_paired")
cat("A/B/C: training",nrow(training),"; scored",nrow(testabc),"\n")
print(subset(m,period=="full"),digits=7,row.names=FALSE)
print(subset(p,control=="EU"|control=="B0"|(candidate=="A"&control=="gap")),digits=6,row.names=FALSE)
