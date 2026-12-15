# Independent development replay from the pre-score A protocol.
# No access to any 2015+ observations. No other implementation imported.
source('utilities.R')
root <- '../monetary'
check(file.path(root,'protocol.md'),'e4d6a9a3bf4311a9b96b3787b92654d5b228d0af41f9cdad09d699575ac86c6b')
hash <- read.table(file.path(root,'sources.sha256'),col.names=c('hash','file'))
quarter <- function(series,counts=3L) {
    key <- paste0('raw/',series,'.csv')
    file <- file.path(root,key)
    check(file,hash$hash[hash$file==key])
    a <- read.csv(file); t <- as.Date(a$observation_date)
    x <- a[[series]]
    stopifnot(all(t>=as.Date('1975-01-01')),all(t<as.Date('2015-01-01')),
              !anyDuplicated(t),all(is.finite(x)),all(x>0))
    q <- (as.integer(format(t,'%Y'))-1975L)*4L+(as.integer(format(t,'%m'))+2L)%/%3L
    stopifnot(all(tabulate(q,160L)%in%counts))
    unname(as.vector(tapply(x,q,mean)))
}
rents <- quarter('CUUR0000SEHA')
prices <- quarter('CPIAUCNS')
mort <- quarter('MORTGAGE30US',11:14)/1200
houses <- quarter('USSTHPI',1L)
back <- function(x,k=1L) c(rep(NA_real_,k),head(x,-k))
growth <- function(x) 100*(log(x)-log(back(x,4)))
r <- growth(rents)
p <- growth(prices)
d <- growth(mort/(-expm1(-360*log1p(mort))))
g <- back(growth(houses)-r)
f <- back(d)
gp <- pmax(g,0); fp <- pmax(f,0)
z1 <- pmax(g+f,0)-gp-fp
z2 <- pmin(gp,fp)
yy <- c(tail(r,-4),rep(NA_real_,4))
m <- data.frame(yy,r,r1=back(r),r2=back(r,2),r3=back(r,3),p,d,g,f,gp,fp,z1,z2)
stopifnot(identical(which(complete.cases(m)),8:156))
spec <- list(AR=yy~r+r1+r2+r3,macro=yy~r+r1+p+d,
       linear=yy~r+r1+p+d+g+f, matched=yy~r+r1+p+d+g+f+gp+fp,
       A1=yy~r+r1+p+d+g+f+gp+fp+z1,A2=yy~r+r1+p+d+g+f+gp+fp+z2)
forecasts <- lapply(85:156,function(t) {
    train <- m[8:(t-4),]
    stopifnot(nrow(train)>=70)
    mods <- lapply(spec,function(form) lm(form,train,na.action=na.fail,singular.ok=FALSE))
    one <- vapply(mods,function(model) as.numeric(predict(model,m[t,])),numeric(1))
    b1 <- unname(coef(mods$A1)['z1']); b2 <- unname(coef(mods$A2)['z2'])
    out <- data.frame(t, year=(t-1)%/%4+1975L, q=(t-1)%%4+1L,
          actual=yy[t],persistence=r[t],mean20=mean(r[(t-19):t]),
          as.list(one),slope_A1=b1,slope_A2=b2,z_A1=z1[t],z_A2=z2[t],
          off_A1=unname(one['A1'])-b1*z1[t],off_A2=unname(one['A2'])-b2*z2[t])
    out$origin <- paste0(out$year,'Q',out$q)
    out
})
a <- do.call(rbind,forecasts)
own_score('rent',a)
controls <- c('persistence','mean20','AR','macro','linear','matched')
measures <- t(vapply(a[c(controls,'A1','A2')],function(m) scores(a$actual,m),numeric(3)))
save_table(data.frame(model=rownames(measures),measures),'rent_metrics')
diagnostics <- do.call(rbind,lapply(c('A1','A2'),function(model) {
    do.call(rbind,lapply(controls,function(control) {
        l <- abs(a$actual-a[[model]])-abs(a$actual-a[[control]])
        p <- hac(l,rep(1,nrow(a)),4)
        data.frame(model,control,p_hac4=p['p'],l95_hac4=p['l95'],u95_hac4=p['u95'],
             paired(a$t,rep('US',72),a$year,a$actual,a[[model]],a[[control]],4,85:156))
    }))
}))
save_table(diagnostics,'rent_dependence')
gates <- do.call(rbind,lapply(c('A1','A2'),function(model) {
    z <- a[[paste0('z_',model)]]
    slope <- a[[paste0('slope_',model)]]
    active <- abs(z)>1e-10
    loss <- abs(a$actual-a[[model]])
    net <- mean((abs(a$actual-a[[paste0('off_',model)]])-loss)[active])
    halves <- sapply(c('matched','persistence'),function(k) {
        tapply(abs(a$actual-a[[k]])-loss,a$year<2005,mean)
    })
    dif <- min(measures[controls,'MAE'])-mean(loss)
    rel <- 100*dif/min(measures[controls,'MAE'])
    drms <- min(measures[controls,'RMSE'])-measures[model,'RMSE']
    data.frame(model,worst_pp=dif,worst_pct=rel,worst_RMSE=drms,
        min_half_gain=min(halves),positive=sum(slope>0),last_slope=tail(slope,1),
        active=sum(active),active_gain=net,
        max_p=max(diagnostics$p_hac4[diagnostics$model==model]))
}))
gates$holm <- p.adjust(gates$max_p,'holm')
gates$advance <- with(gates,worst_pp>=.025 & worst_pct>=5 & worst_RMSE>=0 &
    min_half_gain>0 & positive>=48 & last_slope>0 & active>=8 & active_gain>0 & holm<=.10)
save_table(gates,'rent_gates')
print(measures,digits=7); print(gates,digits=5,row.names=FALSE)
