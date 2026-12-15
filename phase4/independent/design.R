# Common data import, eligibility screen and covariance contrast.
source("independent/read_workbook.R")
require_sha("LOCK.md","d6a008455e7be09d77d60090899d7cb5c25bd5a580fe0963fc0a31d8104732c9")
book <- read_usmpd()
RNGkind(kind="Mersenne-Twister",normal.kind="Inversion",sample.kind="Rejection")
windows <- list(primary=c("2022-03-01","2024-12-31"),
                holdout=c("2025-01-01","2026-12-31"),
                contrast=c("2019-01-01","2021-12-31"))
# Unique ordered date keys have been asserted within each sheet.
select_rows <- function(bounds) {
  dates <- sort(unique(do.call(c, lapply(book[1:3], function(z) z$Date))))
  dates <- dates[dates>=as.Date(bounds[1]) & dates<=as.Date(bounds[2])]
  index <- lapply(book[1:3], function(z) match(dates,z$Date))
  s <- book$STMT[index$STMT,]
  p <- book$PC[index$PC,]
  m <- book$ME[index$ME,]
  fields <- function(df) as.matrix(df[,c("ED2","ED4")])*100
  rates <- cbind(fields(s),fields(p),fields(m))
  colnames(rates) <- c("S2","S4","P2","P4","M2","M4")
  screens <- cbind(joined=complete.cases(as.data.frame(index)),
                   same_timestamp=s$time_sec==m$time_sec,
                   scheduled=s$Unscheduled==0 & m$Unscheduled==0,
                   flagged=m$PC==1,
                   half_hour=p$time_sec-s$time_sec==1800,
                   complete=complete.cases(rates))
  screens[is.na(screens)] <- FALSE
  passed <- apply(screens,1,cumprod)
  counts <- c(unique_dates=length(dates),
              STMT=sum(!is.na(index$STMT)), PC=sum(!is.na(index$PC)),
              ME=sum(!is.na(index$ME)),
              setNames(rowSums(passed),colnames(screens)))
  keep <- passed[nrow(passed),]==1L
  list(date=dates[keep], X=rates[keep,,drop=FALSE],counts=counts)
}

asymmetry <- function(x) {
  cov(x[,1],x[,4])-cov(x[,2],x[,3])
}
