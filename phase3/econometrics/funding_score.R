source('utilities.R')
a <- read.csv("scratch/funding_R_forecasts.csv")
a$year <- as.integer(substr(a$origin,1,4))
stopifnot(nrow(a)==996L,max(a$t)==1435L,min(a$t)==439L)
controls <- c('persistence','median5','AR','linear','matched')
measures <- t(vapply(a[c(controls,'A3','A4')],function(m) scores(a$actual,m),numeric(3)))
save_table(data.frame(model=rownames(measures),measures),'funding_metrics')
print(measures,digits=7)
span <- min(a$t):max(a$t)
h10 <- function(loss) {
    j <- match(span,a$t)
    # Distinguish effective calendar (one structural omission) from
    # compressed eligible-row clock. Report both rather than choose.
    index <- match(a$t,span)
    w <- as.numeric(!is.na(j))
    p <- hac(loss,rep(1,nrow(a)),10)
    z <- hac(replace(numeric(length(j)),index,loss),w,10)
    data.frame(p_hac10=p['p'],l95_hac10=p['l95'],u95_hac10=p['u95'],
               p_hac10_calendar=z['p'],l95_calendar=z['l95'],u95_calendar=z['u95'])
}
diagnostics <- do.call(rbind,lapply(c('A3','A4'),function(model) {
    do.call(rbind,lapply(controls,function(control) {
        l <- abs(a$actual-a[[model]])-abs(a$actual-a[[control]])
        data.frame(model,control,h10(l),
             paired(a$t,rep('US',nrow(a)),a$year,a$actual,a[[model]],a[[control]],2,span))
    }))
}))
save_table(diagnostics,'funding_dependence')
gates <- do.call(rbind,lapply(c('A3','A4'),function(model) {
    slope <- a[[paste0(model,'_slope')]]
    active <- a[[paste0(model,'_active')]]==1
    loss <- abs(a$actual-a[[model]])
    net <- mean((abs(a$actual-a[[paste0(model,'_neutral')]])-loss)[active])
    halves <- sapply(c('matched','persistence'),function(k) {
       tapply(abs(a$actual-a[[k]])-loss,a$year<2022,mean)
    })
    dif <- min(measures[controls,'MAE'])-mean(loss)
    rel <- 100*dif/min(measures[controls,'MAE'])
    ratio <- measures[model,'RMSE']/min(measures[controls,'RMSE'])
    data.frame(model,worst_bp=dif,worst_pct=rel,rmse_ratio=ratio,
        min_half_gain=min(halves),positive=sum(slope>0),last_slope=tail(slope,1),
        active=sum(active),active_gain=net,
        max_p=max(diagnostics$p_hac10[diagnostics$model==model]),
        max_calendar_p=max(diagnostics$p_hac10_calendar[diagnostics$model==model]))
}))
gates$holm <- p.adjust(gates$max_p,'holm')
gates$holm_calendar <- p.adjust(gates$max_calendar_p,'holm')
gates$advance <- with(gates,worst_bp>=.02 & worst_pct>=3 & rmse_ratio<=1.02 &
    min_half_gain>0 & positive>=nrow(a)*2/3 & last_slope>0 & active>=40 &
    active_gain>0 & holm<=.10)
save_table(gates,'funding_gates')
print(gates,digits=5,row.names=FALSE)
