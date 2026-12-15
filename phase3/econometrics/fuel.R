# Development-only T2. Requires fuel_input.py. All transformations below.
source('utilities.R')
check('../theory/gasoline/SCREEN.md','18011d8f59cca844f3dc07678fc39f5a8ddd53d063ad5d34ea3b08b93c332a51')
check('scratch/fuel_source.csv','01e065d5f1e1826a0069d02344014e62bf4f4c717a8e6f1d4beeb04b701970bd')
x <- read.csv('scratch/fuel_source.csv')
x$date <- as.Date(x$date)
stopifnot(!anyDuplicated(x[c('date','series')]),min(x$date)>=as.Date('1993-01-01'),
          max(x$date)<=as.Date("2017-12-31"))
days <- seq(as.Date('1993-01-04'),as.Date('2017-12-31'),by=7)
weekly <- function(k) {
    m <- x[x$series==k,]
    round(1000*m$price[match(days,m$date)])
}
spots <- function(k) {
   m <- x[x$series==k,]
   weekday <- as.integer(format(m$date,'%u'))
   bt <- split(m$price[weekday<=5],as.character((m$date-weekday+8L)[weekday<=5]))
   av <- vapply(bt,function(v) if(length(v)>=3) 100*mean(v) else NA_real_,numeric(1))
   unname(av[as.character(days)])
}
lag1 <- function(x,l=1L) c(rep(NA_real_,l),head(x,-l))
change <- function(x) c(NA_real_,diff(x))
us <- weekly('NUS'); d <- change(us)/10
r <- vapply(c('R10','R20','R30','R40','R50'),function(k)change(weekly(k))/10,
            numeric(length(days)))
z <- apply(r,1,function(x) {
    a <- sort(x,na.last=TRUE)
    if(anyNA(x)) NA_real_ else max(0,a[2])+min(0,a[4])
})
sigma <- sqrt(rowMeans((r-rowMeans(r))^2))
med <- apply(r,1,median); direction <- rowSums(sign(r))
cycle <- 2*pi*as.numeric(days-as.Date('1993-01-01'))/365.2425
q1 <- spots('RGC'); q2 <- spots('Y35NY')
cost <- cbind(q1-us/10,q2-us/10,change(q1),change(q2),lag1(change(q1)),lag1(change(q2)))
AR <- cbind(1,d,lag1(d),lag1(d,2),lag1(d,3),sin(cycle),cos(cycle))
cost <- cbind(AR,cost,abs(cost))
regional <- cbind(cost,r,abs(r),abs(d))
matched <- cbind(regional,med,direction,sigma)
full <- cbind(matched,z)
forms <- list(AR=AR,cost=cost,regional=regional,matched=matched,T2=full)
actual <- c(tail(d,-1),NA)
ok <- complete.cases(full,actual)
indices <- which(ok & days>=as.Date("2003-01-01"))
# The first scheduled origin lacks training history. Descriptive only;
# never lower the 400 or 650 thresholds to score this as eligible.
ntrain <- (cumsum(ok)-as.integer(ok))[indices]
timing <- data.frame(first=days[min(indices)],n_initial=ntrain[1],
       eligible=sum(ntrain>=400),ineligible=sum(ntrain<400),
       first_eligible=min(days[indices[ntrain>=400]]),last=days[max(indices)])
save_table(timing,'fuel_eligibility')
print(timing)
indices <- indices[ntrain>=400]
# Every common historical row has negative spot-minus-retail bases.
# Consequently both absolute bases duplicate signed columns, up to sign.
# Rank of a design restricted to earlier rows cannot exceed rank on all rows.
ranks <- do.call(rbind,lapply(names(forms),function(m) {
   X <- forms[[m]]; initial <- ok & days<days[indices[1]]
   data.frame(model=m,columns=ncol(X),initial_rank=qr(X[initial,])$rank,
              all_complete_rank=qr(X[ok,])$rank)
}))
save_table(ranks,'fuel_ranks')
checks <- data.frame(complete=sum(ok),max_Gulf_basis=max(cost[ok,8]),
        max_NY_basis=max(cost[ok,9]),timing,calendar_gaps=sum(diff(indices)>1),
        minimum_weeks=650,all_full_rank=all(ranks$all_complete_rank==ranks$columns))
checks$eligible_for_screen <- with(checks,eligible>=minimum_weeks & calendar_gaps==0 & all_full_rank)
stopifnot(!checks$eligible_for_screen,checks$max_Gulf_basis<0,checks$max_NY_basis<0,
          ranks$all_complete_rank[ranks$model=='T2']==32L)
save_table(checks,'fuel_guard')
print(ranks);print(checks,digits=6)
cat("T2 ineligible: no forecast comparison. No shorter tests or reduced designs substituted.\n")
