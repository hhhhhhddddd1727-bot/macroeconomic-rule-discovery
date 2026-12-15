# Not an alternative to a failed T2. This is a separate descriptive
# re-estimation only; no new declarations of eligibility or acceptance.
source('fuel.R')
check('../theory/gasoline/WTI_SCREEN.md','f4b1d4adec7f31e5c27dcebcb99bc93915a3360f36db1ccd3dcc3d506c8d4af3')
check('scratch/crude_source.csv','9db57c59fea8c1c2f117d1c046e209d9b4d71271711240e8a3dcd44f724d6a9c')
ref <- read.csv("scratch/crude_source.csv")
ref$date <- as.Date(ref$date)
ref <- ref[order(ref$date),]
stopifnot(!anyDuplicated(ref$date),max(ref$date)<=as.Date("2017-12-31"))
ind <- findInterval(days-3,ref$date)
ind[ind==0] <- NA_integer_
oil <- ref$price[ind]*100/42
oil[which(days-ref$date[ind]>14)] <- NA_real_
changes <- cbind(change(oil),lag1(change(oil)))
cost <- cbind(AR,oil-us/10,changes,abs(changes))
regional <- cbind(cost,r,abs(r),abs(d))
matched <- cbind(regional,med,direction,sigma)
full <- cbind(matched,z)
forms <- list(AR=AR,cost=cost,regional=regional,matched=matched,T2=full)
ok <- complete.cases(full,actual)
indices <- which(ok & days>=as.Date("2003-01-01"))
stopifnot(all(diff(indices)==1L))
out <- do.call(rbind,lapply(indices,function(i) {
    tr <- which(ok & days<days[i])
    stopifnot(length(tr)>=400)
    fitted <- lapply(forms,function(M) {
       fit <- .lm.fit(M[tr,],actual[tr])
       if(fit$rank<ncol(M)) stop('rank deficient')
       c(pred=sum(M[i,]*fit$coefficients),last=unname(tail(fit$coefficients,1)))
    })
    preds <- vapply(fitted,function(m)m[['pred']],numeric(1))
    beta <- fitted$T2[['last']]
    data.frame(date=days[i],actual=actual[i],zero=0,momentum=d[i],
               Z=z[i],as.list(preds),slope=beta,neutral=unname(preds['T2'])-beta*z[i])
}))
own_score('crude',out)
ss <- t(vapply(out[c('zero','momentum',names(forms))],function(m)scores(out$actual,m),numeric(3)))
save_table(data.frame(model=rownames(ss),ss),'crude_metrics')
print(ss,digits=7)
print(c(weeks=nrow(out),active=sum(out$Z!=0),signs=sum(out$slope>0),last=tail(out$slope,1)))
