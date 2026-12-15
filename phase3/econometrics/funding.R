# Independent A3/A4 replay from the four NY Fed development-only files.
# R + jsonlite required. See monetary/funding/protocol.md.
source('utilities.R')
root <- '../monetary/funding'
check(file.path(root,'protocol.md'),'803cd5a5e2f6619da3c76f1206c1b72c55f0127595e37c9477f14e3cd82bdf37')
hash <- read.table(file.path(root,'sources.sha256'),col.names=c("hash","file"))
read.feed <- function(k,rate) {
    name <- paste0("raw/",k,".json")
    filename <- file.path(root,name)
    check(filename,hash$hash[hash$file==name])
    z <- jsonlite::fromJSON(filename)$refRates
    day <- as.Date(z$effectiveDate)
    stopifnot(!anyDuplicated(day),min(day)>=as.Date('2018-04-02'),
              max(day)<=as.Date("2023-12-31"),all(z$type==rate))
    out <- data.frame(day=day)
    out[[rate]] <- round(100*z$percentRate)
    if(rate %in% c("SOFR","BGCR")) out[[paste0("vol",rate)]] <- z$volumeInBillions
    if(rate=="SOFR") out$J <- round(100*z$percentPercentile75)-round(100*z$percentPercentile25)
    out
}
s <- (Reduce(function(x,y) merge(x,y,by="day"),list(
    read.feed('sofrall','SOFR'),read.feed('bgcrall','BGCR'),
    read.feed('tgcr','TGCR'),read.feed('effr','EFFR'))))
# Preserve the common rate/volume calendar even when the auxiliary
# percentile pair is missing: omit the origin only, never its S as a lag.
s <- s[complete.cases(s[setdiff(names(s),"J")]),]
n <- nrow(s)
stopifnot(n==1437L,identical(as.character(s$day[is.na(s$J)]),c("2019-05-31","2021-08-05")))
stopifnot(all(s$volSOFR>0),!is.unsorted(s$day,strictly=TRUE))
S <- s$SOFR-s$EFFR
T <- s$TGCR-s$EFFR
W <- s$SOFR-s$BGCR
V <- 100*(1-s$volBGCR/s$volSOFR)
trail <- function(x) c(rep(NA,20),vapply(21:n,
                    function(i) median(x[(i-20):(i-1)]),numeric(1)))
lev <- trail(S); x <- S-lev
u <- T-trail(T); w <- W-trail(W); v <- V-trail(V)
med5 <- c(rep(NA,4),vapply(5:n,function(i) median(S[(i-4):i]),numeric(1)))
next.day <- function(d) d+ifelse(format(d,"%u")=="5",3L,1L)
end <- function(d) format(d,"%m")!=format(next.day(d),"%m")
quarter <- function(d) end(d)&as.integer(format(d,"%m"))%%3==0
d <- s$day; guess <- next.day(next.day(d))
stopifnot(all(as.integer(format(d,"%u"))<=5))
cal <- cbind(1*end(d),1*quarter(d),1*end(guess),1*quarter(guess),
             1*(as.integer(format(guess,"%d"))%in%14:16))
AR <- cbind(int=1,x,lag1=c(NA,head(S,-1))-lev,lag2=c(NA,NA,head(S,-2))-lev,
            m5=med5-lev,cal)
linear <- cbind(AR,u,w,v,s$J)
matched <- cbind(linear,abs(x),abs(u),abs(w),abs(v))
z3 <- x+u-pmin(x,u,0)-pmax(x,u,0); z4 <- w*v
A3 <- cbind(matched,z=z3); A4 <- cbind(matched,z=z4)
design <- list(AR=AR,linear=linear,matched=matched,A3=A3,A4=A4)
y <- c(tail(S,-2),NA,NA)-lev
recur <- function(X,y) {
    b <- .lm.fit(X,y)
    if(b$rank!=ncol(X)) stop("Initial fit singular")
    for(j in 1:20) {
        a <- 1/sqrt(pmax(abs(y-drop(X%*%b$coefficients)),1))
        b <- .lm.fit(X*a,y*a)
        if(b$rank!=ncol(X)) stop("Weighted fit singular")
    }
    b$coefficients
}
origin <- which(d>=as.Date("2020-01-01") & seq_along(d)<=n-2L & is.finite(s$J))
rows <- lapply(origin,function(t) {
    tr <- 21:(t-2L)
    tr <- tr[is.finite(s$J[tr])]
    stopifnot(length(tr)>=350L)
    est <- lapply(design,function(X) recur(X[tr,],y[tr]))
    f <- vapply(names(est),function(k) sum(est[[k]]*design[[k]][t,])+lev[t],numeric(1))
    b3 <- unname(tail(est$A3,1)); b4 <- unname(tail(est$A4,1))
    data.frame(origin=d[t],clock=d[t+1],target=d[t+2],n_fit=length(tr),t,
      actual=S[t+2],persistence=S[t],median5=med5[t],as.list(f),
      A3_slope=b3,A4_slope=b4,A3_neutral=unname(f["A3"])-z3[t]*b3,
      A4_neutral=unname(f["A4"])-z4[t]*b4,
      A3_active=as.integer(abs(z3[t])>1e-10),A4_active=as.integer(abs(z4[t])>1e-10))
})
a <- do.call(rbind,rows)
own_score("funding",a)
print(c(common=n,dev=nrow(a)))
