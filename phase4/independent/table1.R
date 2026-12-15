# From phase4/: Rscript --vanilla independent/table1.R
# Reconstruct Acosta et al. (FRBSF WP 2025-30, rev. August 2026), Table 1.
# This uses the archive's raw yield series, not its outcome columns, for scale.
source("independent/read_workbook.R")
book <- read_usmpd()
z <- "data/private/monetary-policy-surprises.zip"
require_sha(z,"0380660997fc82ac090cf7d694fc9613237ffef5f9156a5155c72330d492489e")
read_member <- function(name) {
  df <- read.csv(unz(z,name))
  df$Date <- as.Date(df$Date)
  stopifnot(!anyNA(df$Date),!anyDuplicated(df$Date),all(diff(df$Date)>0))
  df
}
yield <- read_member("y1.csv")
daily <- c(NA_real_,diff(yield$SVENY01))
calc <- function(kind,last_date) {
  vars <- c("MP1","MP2","ED2","ED3","ED4")
  x <- book[[kind]]
  if(kind=="MIN"){
    vars <- vars[-1]
    x <- x[x$Date>=as.Date("2005-01-01"),]
  }
  x <- x[x$Date<=as.Date(last_date) & complete.cases(x[,vars]),]
  # Unit-eigenvector score of standardized variables; sign cancels in scaling.
  Q <- scale(as.matrix(x[,vars]))
  score <- drop(Q %*% eigen(crossprod(Q),symmetric=TRUE)$vectors[,1])
  dy <- daily[match(x$Date,yield$Date)]
  obs <- !is.na(dy)
  slope <- cov(score[obs],dy[obs])/var(score[obs])
  data.frame(Date=x$Date,pp=score*slope,yield_available=obs)
}
estimate <- function(end) setNames(lapply(names(book),calc,last_date=end),names(book))
paper <- estimate("2024-12-31")
archive <- estimate(max(book$ME$Date,book$MIN$Date))
check <- function(k) {
  ref <- read_member(if(k=="MIN") "mps_minutes.csv" else "mps.csv")
  ref <- ref[!is.na(ref[[k]]),]
  stopifnot(identical(ref$Date,archive[[k]]$Date))
  data.frame(series=k,paper_obs=nrow(paper[[k]]),paper_scale_obs=sum(paper[[k]]$yield_available),
             archive_obs=nrow(ref),archive_scale_obs=sum(archive[[k]]$yield_available),
             max_absolute_error_pp=max(abs(ref[[k]]-archive[[k]]$pp)))
}
checks <- do.call(rbind,lapply(names(book),check))
stopifnot(sum(checks$archive_obs)==835L, max(checks$max_absolute_error_pp)<1e-12)
write.csv(checks,"independent/archive_check.csv",row.names=FALSE)

# Printed nonblank cells only; the two dashes in each of rows 1 and 5 are not zeros.
printed <- rbind(
  full         =c(3.73,  NA,4.09,1.43,   NA),
  since_pc     =c(2.41,2.73,3.05,1.10,-0.14),
  pre_liftoff  =c(2.02,1.60,2.50,0.92, 0.23),
  post_liftoff =c(3.52,4.07,4.67,1.62,-0.27),
  pre_zlb      =c(4.76,  NA,5.03,2.35,   NA),
  between_zlb  =c(1.88,1.77,2.72,1.12, 0.44))
colnames(printed) <- c(names(book),"corr")
lo <- as.Date(c("1994-01-01","2011-04-01","2011-04-01","2022-03-01","1994-01-01","2015-01-01"))
hi <- as.Date(c("2024-12-31","2024-12-31","2022-01-31","2024-12-31","2008-12-31","2019-12-31"))
# Day-level event boundary is a sensitivity, not a claim about unpublished code.
lo_event <- lo
lo_event[2:3] <- min(paper$PC$Date)
panel <- function(start,end) {
  d <- lapply(paper,function(df) df[df$Date>=start & df$Date<=end,])
  same <- merge(d$STMT,d$PC,by="Date")
  r <- if(nrow(same)>1) cor(same$pp.x,same$pp.y) else NA_real_
  list(n=c(vapply(d,nrow,integer(1)),corr=nrow(same)),
       value=c(vapply(d,function(df) sd(df$pp)*100,numeric(1)),corr=r))
}
test <- do.call(rbind,lapply(1:nrow(printed),function(i) {
  m <- panel(lo[i],hi[i])
  e <- panel(lo_event[i],hi[i])
  k <- names(which(!is.na(printed[i,])))
  data.frame(sample=rownames(printed)[i],measure=k,printed=unname(printed[i,k]),
             month_start=lo[i],month_n=unname(m$n[k]),month_value=unname(m$value[k]),
             month_match=round(unname(m$value[k]),2)==unname(printed[i,k]),
             event_start=lo_event[i],event_n=unname(e$n[k]),event_value=unname(e$value[k]),
             event_match=round(unname(e$value[k]),2)==unname(printed[i,k]),end=hi[i])
}))
write.csv(test,"independent/table1.csv",row.names=FALSE)
print(checks); print(test)
stopifnot(nrow(test)==26L,sum(test$month_match)==25L,all(test$event_match))
