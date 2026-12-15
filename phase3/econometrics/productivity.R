# B1/B2 and C01: independent R implementation from their written locks.
# Run pwt_input.py first. No reads of sealed observations or other code.
source('utilities.R')
check('../structural/PROTOCOL.md','d498fe1bd362b9395fc7d499600284e7c0b3b3c43949da3c97a0fc4b7fc20a2f')
check('../coordinator/P3_C01_SCREEN.md','0e35b9a74521aff7232f8c3b006be0ca58f2b6ead0fb631a49c5d369a6a0063e')
check('scratch/PWT_dev.csv','eb7abe4e2f7eefa0c14a14d80c6ed6615f4e863a07c6903fdd986a06a2ada6bf')
x <- read.csv('scratch/PWT_dev.csv')
stopifnot(nrow(x)==8094L,!anyDuplicated(x[c('countrycode','year')]),max(x$year)<=2006L)
L <- function(v) log(ifelse(v>0,v,NA_real_))
key <- paste(x$countrycode,x$year)
past <- function(v,h=3L) v[match(paste(x$countrycode,x$year-h),key)]
delta <- function(v,h=3L) (100/h)*(v-past(v,h))
emp <- L(x$emp)
prod <- L(x$rgdpna)-emp
n <- delta(L(x$rnna))
s <- delta(L(x$rkna))
p <- delta(prod); e <- delta(emp)
a <- delta(prod,9L)
response <- delta(prod,-3L)
pp <- pmax(p,0); ep <- pmax(e,0); yp <- pmax(p+e,0)
W <- pmin(pp,pmax(-e,0))
reverse <- pmin(pmax(-p,0),ep)
all <- data.frame(unit=x$countrycode,origin=x$year,target=x$year+3,
        actual=response,p,e,n,a,pp,ep,yp,W,K=s-n,reverse)
fit <- na.omit(all[all$target%in%1970:1991,])
dev <- na.omit(all[all$target%in%1995:2006,])
stopifnot(nrow(fit)>=500L,nrow(dev)>=300L,length(unique(dev$unit))>=30L,
          length(unique(dev$target))==12L)
X <- actual~p+e+n+a+pp+ep+yp
forms <- list(matched=X,quadratic=update(X,.~.+I(p^2)+I(e^2)+p:e+I(n^2)),
              B1=update(X,.~.+W),B2=update(X,.~.+K),rev=update(X,.~.+reverse))
mods <- lapply(forms,function(form) lm(form,fit,singular.ok=FALSE,na.action=na.fail))
yhat <- lapply(mods,predict,newdata=dev)
pred <- data.frame(dev[c('origin','target','unit','actual')],zero=0,
           naive=dev$p,trend=dev$a,mean=mean(fit$actual),yhat[1:4])
controls <- c('zero','naive','trend','mean','matched','quadratic')
effects <- c(B1=unname(coef(mods$B1)['W']),B2=unname(coef(mods$B2)['K']))
terms <- c(B1='W',B2='K')
ledger <- do.call(rbind,lapply(c('B1','B2'),function(v) {
    exposed <- dev[[terms[[v]]]]
    data.frame(pred[c('origin','target','unit','actual',controls)],variant=v,
              candidate=pred[[v]],exposure=exposed,ablation=pred[[v]]-effects[[v]]*exposed)
}))
own_score('structural',ledger)
measures <- t(vapply(pred[c(controls,'B1','B2')],function(m) scores(pred$actual,m),numeric(3)))
save_table(data.frame(model=rownames(measures),measures),'structural_metrics')
print(c(train=nrow(fit),test=nrow(dev),units=length(unique(dev$unit))))
print(measures,digits=7)
diagnostics <- do.call(rbind,lapply(c('B1','B2'),function(model) {
    do.call(rbind,lapply(controls,function(control) {
        data.frame(model,control,
              paired(pred$origin,pred$unit,pred$origin,pred$actual,pred[[model]],
                  pred[[control]],3,1992:2003,panel=TRUE))
    }))
}))
save_table(diagnostics,'structural_dependence')
gates <- do.call(rbind,lapply(c('B1','B2'),function(v) {
    st <- diagnostics[diagnostics$model==v,]
    gain <- abs(dev$actual-pred$matched)-abs(dev$actual-pred[[v]])
    data.frame(model=v,coefficient=effects[[v]],
        sign_ok=if(v=='B1') effects[[v]]<0 else effects[[v]]>0,
        min_abs=min(-st$delta),min_pct=min(st$gain_pct),
        dRMSE=measures['matched','RMSE']-measures[v,'RMSE'],
        gain_early=mean(gain[dev$target<=2000]),gain_late=mean(gain[dev$target>2000]))
}))
gates$advance <- with(gates,sign_ok & min_abs>=.02 & min_pct>=1 &
                            dRMSE>=0 & gain_early>0 & gain_late>0)
save_table(gates,'structural_gates'); print(gates,digits=6,row.names=FALSE)
# Post-screen identification stress, no change to sign requirement.
rows <- rbind(fit,dev)
identity <- data.frame(
   max_abs_identity=max(abs(with(rows,W+reverse-pp-ep+yp))),
   W_coef=effects[['B1']], reverse_coef=unname(coef(mods$rev)['reverse']),
   coef_sum=effects[['B1']]+unname(coef(mods$rev)['reverse']),
   max_fit_diff=max(abs(fitted(mods$B1)-fitted(mods$rev))),
   max_forecast_diff=max(abs(yhat$B1-yhat$rev)),
   W_active=sum(dev$W>1e-10),reverse_active=sum(dev$reverse>1e-10))
stopifnot(max(abs(identity[,c('coef_sum','max_fit_diff','max_forecast_diff')]))<1e-8)
save_table(identity,'B1_reparameterization'); print(identity,digits=6,row.names=FALSE)

# Separate C01, country-balanced WLS with common finite support.
rel <- L(x$cgdpo)-emp
gap <- rel-rel[match(paste('USA',x$year),key)]
capital <- delta(L(x$rnna)-emp)
ct <- data.frame(country=x$countrycode,year=x$year,y=response,M=p,L=a,E=e,G=gap,
                  K=capital,D=pmax(0,-capital))
tr <- na.omit(ct[ct$year%in%1975:1994,]); ts <- na.omit(ct[ct$year%in%1998:2003,])
weights <- function(o) 1/as.numeric(table(o$country)[o$country])
forms <- list(controls=y~M+L+E+G,matched_linear=y~M+L+E+G+K,candidate=y~M+L+E+G+K+D)
mods <- lapply(forms,function(form) lm(form,tr,weights=weights(tr),singular.ok=FALSE))
out <- data.frame(ts[c('country','year','y')],recent_persistence=ts$M,
                  long_persistence=ts$L,fixed_mean=weighted.mean(tr$y,weights(tr)),
                  lapply(mods,predict,newdata=ts))
own_score('capital',out)
summ <- t(vapply(out[4:ncol(out)],function(m) scores(out$y,m,weights(ts)),numeric(3)))
save_table(data.frame(model=rownames(summ),summ),'capital_metrics')
print(c(train=nrow(tr),test=nrow(ts),units=length(unique(ts$country))))
print(summ,digits=7)
evidence <- do.call(rbind,lapply(setdiff(rownames(summ),'candidate'),function(k) {
   data.frame(control=k,paired(out$year,out$country,out$year,out$y,
               out$candidate,out[[k]],3,1998:2003,weights(ts)))
}))
save_table(evidence,'capital_dependence')
g <- data.frame(coef_D=unname(coef(mods$candidate)['D']),
                min_gain=min(evidence$gain_pct[evidence$control!='controls']))
g$advance <- with(g,coef_D<0 & min_gain>=2)
save_table(g,'capital_gates'); print(g,digits=6,row.names=FALSE)
