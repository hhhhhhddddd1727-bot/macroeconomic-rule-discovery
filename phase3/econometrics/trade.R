# Independent T1 development replay from the common masked calendar extract.
source('utilities.R')
source('huber.R')
check('../theory/T1_SCREEN.md','a1727899f95ba56da274ec1b281c3ca7d64ef66e8f638c937b30451f965ecc14')
check('../data/private/wdi_dev.csv','ce276fd18248e3fca96e8e7089342a762faf32e89c6439803bfd98cbe3886c9d')
x <- read.csv('../data/private/wdi_dev.csv')
index <- paste(x$iso3,x$year)
stopifnot(!anyDuplicated(index),min(x$year)>=1980,max(x$year)<=2012)
lagx <- function(series,n) series[match(paste(x$iso3,x$year-n),index)]
past <- vapply(2:6,function(i)lagx(x$inv_share,i),numeric(nrow(x)))
S <- (lagx(x$inv_share,1)-apply(past,1,median))/5
Q <- 10*log(x$tot/lagx(x$tot,1))
m <- data.frame(iso3=x$iso3,target=x$year+1,inv=x$inv,cons=x$cons,gdp=x$gdp,Q,
                D=pmax(-Q,0),S,P=pmax(S,0),actual=lagx(x$inv-x$cons,-1))
m$Z <- m$D*m$P
train <- na.omit(m[m$target%in%2007:2009,])
test <- na.omit(m[m$target%in%2010:2012,])
spec <- actual~inv+cons+gdp+Q+D+S+P+Z
candidate <- huber(spec,train,10)
matched <- huber(update(spec,.~.-Z),train,10)
ols <- lm(spec,train,singular.ok=FALSE)
out <- data.frame(test[c('iso3','target','actual')],candidate=candidate$predict(test),
     matched=matched$predict(test),zero=0,persist=test$inv-test$cons,
     train_median=median(train$actual),active=test$Z>0)
own_score('trade',out)
coef <- data.frame(term=names(candidate$beta),huber=candidate$beta,ols=coef(ols))
save_table(coef,'trade_parameters')
models <- c('candidate','matched','zero','persist','train_median')
wt <- function(d) 1/as.numeric(table(d$target)[as.character(d$target)])
describe <- function(label,d) {
    s <- t(vapply(d[models],function(u) scores(d$actual,u,wt(d)),numeric(3)))
    data.frame(sample=label,model=rownames(s),s,n=nrow(d),countries=length(unique(d$iso3)))
}
score <- rbind(describe('development',out),describe('development_active',out[out$active,]),
    describe('development_inactive',out[!out$active,]))
save_table(score,'trade_metrics')
res <- do.call(rbind,lapply(models[-1],function(k) {
    data.frame(control=k,paired(out$target-1,out$iso3,out$target-1,out$actual,
              out$candidate,out[[k]],1,2009:2011,wt(out)))
}))
save_table(res,'trade_dependence')
g <- abs(out$matched-out$actual)-abs(out$candidate-out$actual)
gates <- data.frame(train=nrow(train),dev=nrow(out),countries=length(unique(out$iso3)),
        train_active=sum(train$Z>0),dev_active=sum(out$active),
        cb=unname(candidate$beta['Z']),ols=unname(coef$ols[coef$term=='Z']),
        min_pct=min(res$gain_pct),active_gain=weighted.mean(g[out$active],wt(out[out$active,])),
        years_better=sum(tapply(g,out$target,mean)>0))
gates$advance <- with(gates,train>=100 & dev>=100 & countries>=20 & train_active>=15 &
          dev_active>=15 & cb<=-.5 & ols<0 & min_pct>=2 & active_gain>0 & years_better>=2)
save_table(gates,'trade_gates')
print(head(score,5),digits=7,row.names=FALSE); print(gates,digits=7,row.names=FALSE)
