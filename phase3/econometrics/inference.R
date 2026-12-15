# Paired forecast-loss inference. Base R only. Requires VALIDATION_LOCK.md.
# Calendar is an integer index with one tick per sampling unit.
# All loss differences are candidate minus benchmark. Use exact common keys.
alpha8 <- 0.05/8
hac <- function(D,W,lag) {
    T <- length(D); d <- sum(D) / sum(W); z <- D - d * W
    v <- sum(z*z)
    if(lag>0) for(k in seq_len(min(lag,T-1L))) {
        v <- v + 2*(1-k/(lag+1))*sum(z[(k+1):T]*z[seq_len(T-k)])
    }
    s <- sqrt(max(0,v))/sum(W)
    if(!is.finite(s) || s==0) return(c(se=NA,p=NA,u=NA,l95=NA,u95=NA))
    c(se=s, p=pnorm(d/s), u=d+qnorm(1-alpha8)*s,
      l95=d+qnorm(.025)*s, u95=d+qnorm(.975)*s)
}

# Sample full time slices (D and W), not individual cells. Empty years
# preserve distance. Do not re-estimate within a bootstrap draw.
cbb <- function(D,W,L,B=49999L) {
    T <- length(W); d <- sum(D)/sum(W)
    ans <- c(pct_l95=NA,pct_u95=NA,basic_l95=NA,basic_u95=NA,
             pct_upper=NA,basic_upper=NA,invalid=NA)
    if(T < L) return(ans)
    set.seed(301203+L,kind="Mersenne-Twister",sample.kind="Rejection")
    # Calculate block sums by differencing circular cumulative values.
    cumD <- c(0,cumsum(c(D,D))); cumW <- c(0,cumsum(c(W,W)))
    sums <- weights <- numeric(B)
    for(k in seq.int(1L,T,L)) {
        len <- min(L,T-k+1L); s <- sample.int(T,B,replace=TRUE)
        sums <- sums + (cumD[s+len]-cumD[s])
        weights <- weights + (cumW[s+len]-cumW[s])
    }
    ans['invalid'] <- sum(weights<=0)
    if(ans['invalid']>0) return(ans)
    b <- sums/weights
    if(diff(range(b))<=100*.Machine$double.eps*max(1,abs(d))) return(ans)
    q <- quantile(b,c(.025,.975,alpha8,1-alpha8),names=FALSE,type=7)
    ans[1:6] <- c(q[1:2],2*d-q[2:1],q[4],2*d-q[3]); ans
}

# Greedy maximum count of disjoint, completely populated calendar blocks.
complete_blocks <- function(W,L) sum(with(rle(W>0),lengths[values] %/% L))

# This function computes necessary numerical screens; a pass CANNOT by
# itself certify release availability, originality or the substantive claim.
paired <- function(when, unit, year, y, model, base, horizon, span,
                   weight=rep(1,length(y)), squared=FALSE,
                   panel=length(unique(unit))>1, B=49999L) {
    n <- length(y)
    stopifnot(n>0, all(lengths(list(when,unit,year,model,base,weight))==n),
              is.numeric(when),all(when==as.integer(when)),
              isTRUE(all(diff(span)==1)),all(when%in%span),
              length(horizon)==1,horizon>=1,horizon==as.integer(horizon),
              !anyNA(unit),all(is.finite(c(year,y,model,base,weight))),
              all(weight>0), !anyDuplicated(data.frame(when,unit)),
              !anyDuplicated(unique(data.frame(when,year))$when),
              panel||length(unique(unit))==1)
    power <- if(squared) 2 else 1
    m <- abs(y-model)^power; a <- abs(y-base)^power
    row <- weight*(m-a)
    idx <- match(when,span)
    total <- function(x) {
        out <- numeric(length(span)); tmp <- rowsum(x,idx,reorder=FALSE)
        out[as.integer(rownames(tmp))] <- tmp[,1]; out
    }
    D <- total(row); W <- total(weight); d <- sum(D)/sum(W)
    mc <- weighted.mean(m,weight); bc <- weighted.mean(a,weight)
    deletions <- function(k) {
        by <- rowsum(cbind(row,weight),k)
        dif <- (sum(D)-by[,1])/(sum(W)-by[,2])
        dif[by[,2] >= sum(W)-1e-12] <- NA
        dif
    }
    dy <- deletions(year); du <- if(panel) deletions(unit) else NA
    byunit <- tapply(m-a,unit,mean)
    h <- horizon
    bart <- hac(D,W,2*h)
    b2 <- cbb(D,W,2*h,B); b3 <- cbb(D,W,3*h,B)
    blocks <- complete_blocks(W,3*h)
    bounds <- c(bart['u'],b2[c('pct_upper','basic_upper')],
                           b3[c('pct_upper','basic_upper')])
    shortage <- blocks<6 || anyNA(c(bounds,dy)) || (panel && anyNA(du))
    passing <- !shortage && d<0 && all(bounds<0) && all(dy<0) &&
               (!panel||all(du<0)) && B==49999L
    verdict <- if(shortage) "insufficient_support" else
               if(passing) "numerical_conditions_only" else "not_cleared"
    prefix <- function(x,s) setNames(x,paste0(s,names(x)))
    ans <- c(rows=n,units=length(byunit),T=length(span),
             occupied=sum(W>0),h=h,full_blocks_3h=blocks,
             candidate=mc,control=bc,delta=d,
             gain_pct=if(bc>0) 100*(1-mc/bc) else NA,
             unit_equal_delta=mean(byunit),share_units_better=mean(byunit<0),
             max_delete_year=max(dy),max_delete_unit=max(du),
             prefix(bart,'hac_'),prefix(b2,'block2h_'),prefix(b3,'block3h_'))
    data.frame(as.list(ans), loss=if(squared)"MSE" else "MAE",check=verdict)
}
