# From phase4/: Rscript --vanilla independent/replay.R
# Independent implementation of LOCK.md. No primary outputs are inputs.
source("independent/design.R")
block_interval <- function(x,L,B=19999L) {
  n <- nrow(x)
  set.seed(52000L+L)
  # Each column is one replicate; block starts are zero-based.
  starts <- matrix(sample.int(n,ceiling(n/L)*B,replace=TRUE)-1L,ncol=B)
  idx <- matrix((rep(starts,each=L)+(0:(L-1L)))%%n+1L,ncol=B)[1:n,]
  boot_cov <- function(a,b) {
    left <- matrix(x[idx,a],nrow=n)
    right <- matrix(x[idx,b],nrow=n)
    (colSums(left*right)-colSums(left)*colSums(right)/n)/(n-1)
  }
  v <- boot_cov(1,4)-boot_cov(2,3)
  checks <- c(1L,99L,B)
  stopifnot(max(abs(v[checks]-vapply(checks,function(i)
    asymmetry(x[idx[,i],]),numeric(1))))<1e-10)
  setNames(quantile(v,c(0.025,0.975),type=7,names=FALSE),paste0("b",L,c("_lo","_hi")))
}
closure <- function(gap,j) {
  v <- c(median=median(gap), median_abs=median(abs(gap)), max_abs=max(abs(gap)),
         n_exceed=sum(abs(gap)>.02), frac_exceed=mean(abs(gap)>.02))
  setNames(v,paste0("gap",j,"_",names(v)))
}
diagnostics <- function(panel, descriptives_only=FALSE) {
  x <- panel$X
  n <- nrow(x)
  k <- cov(x[,1:2],x[,3:4])
  a <- asymmetry(x)
  stopifnot(n>3L, abs(k[1,2]-k[2,1]-a)<1e-10)
  omit <- vapply(1:n, function(i) asymmetry(x[-i,]),numeric(1))
  years <- format(panel$date,"%Y")
  annual <- vapply(unique(years),function(y) asymmetry(x[years!=y,]),numeric(1))
  if (descriptives_only) {
    se <- p <- NA_real_
    ref <- c(t_lo=NA_real_,t_hi=NA_real_)
    b3 <- c(b3_lo=NA_real_,b3_hi=NA_real_)
    b5 <- c(b5_lo=NA_real_,b5_hi=NA_real_)
  } else {
    pseudo <- n*a-(n-1)*omit
    se <- sd(pseudo)/sqrt(n)
    stopifnot(abs(mean(pseudo)-a)<1e-10)
    ref <- setNames(a+c(-1,1)*qt(.975,n-1)*se,c("t_lo","t_hi"))
    p <- 2*pt(-abs(a/se),n-1)
    b3 <- block_interval(x,3L)
    b5 <- block_interval(x,5L)
  }
  gap <- x[,5:6]-x[,1:2]-x[,3:4]
  closed <- all(colMeans(abs(gap)>.02)<=.10)
  center <- scale(x,scale=FALSE)
  l <- center[,1]*center[,4]
  r <- center[,2]*center[,3]
  share <- function(v) max(abs(v))/sum(abs(v))
  stats <- c(panel$counts,n=n,setNames(colMeans(x[,1:4]),c("meanS2","meanS4","meanP2","meanP4")),K22=k[1,1],K24=k[1,2],K42=k[2,1],K44=k[2,2],
             r2=cor(x[,1],x[,3]),r4=cor(x[,2],x[,4]),
             setNames(apply(x[,1:4],2,sd),c("sdS2","sdS4","sdP2","sdP4")),
             sdS42=sd(x[,2]-x[,1]),sdP42=sd(x[,4]-x[,3]),
             A=a,A_rel=a/sqrt(sum(diag(var(x[,1:2])))*sum(diag(var(x[,3:4])))),
             se=se,ref,p=p,b3,b5,
             loo_min=min(omit),loo_max=max(omit),loy_min=min(annual),loy_max=max(annual),
             max_net_share=share(l-r),max_gross_share=share(abs(l)+abs(r)),
             max_24_share=share(l),max_42_share=share(r),
             closure(gap[,1],2),closure(gap[,2],4),closure_ok=as.numeric(closed),
             abs_error_to_zero=abs(a),opposed_entry_limit_to_zero=abs(a)/2,
             intervals_ok=if(descriptives_only) NA_real_ else as.numeric(all(c(ref,b3,b5)*sign(a)>0)),
             deletions_ok=as.numeric(all(c(omit,annual)*sign(a)>0)),
             all_signs=if(descriptives_only) NA_real_ else as.numeric(all(c(ref,b3,b5,omit,annual)*sign(a)>0)))
  list(stats=stats,year=annual,first=as.character(min(panel$date)),last=as.character(max(panel$date)))
}
replay <- setNames(lapply(names(windows),function(nm)
  diagnostics(select_rows(windows[[nm]]),nm=="contrast")),names(windows))
out <- do.call(rbind,lapply(names(windows),function(nm){
  row <- replay[[nm]]$stats
  data.frame(panel=nm,first=replay[[nm]]$first,last=replay[[nm]]$last,as.list(row),
             screen=if(nm=="contrast") "descriptive" else
               if(row["n"]>=20 && row["closure_ok"] && row["all_signs"]) "passes" else "fails")
}))
annual <- do.call(rbind,lapply(names(windows),function(nm){
  yz <- replay[[nm]]$year
  data.frame(panel=nm,omitted_year=names(yz),A=unname(yz))
}))
write.csv(out,"independent/replay.csv",row.names=FALSE)
write.csv(annual,"independent/leave_year.csv",row.names=FALSE)
print(out)
print(annual)
print(R.version.string)
