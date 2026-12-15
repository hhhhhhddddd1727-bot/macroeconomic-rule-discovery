source('fiscal.R')
dev <- calendar('../data/private/weo_dev.csv',devhash)
a <- construct(dev)
tr <- a[a$target%in%1984:2002,]
fit <- estimate(tr); fitout(fit,'fiscal_development')
print(fit$certificate,digits=8,row.names=FALSE)
f <- predictors(a[a$target%in%2004:2012,],fit)
own_score('fiscal_development',f)
gate <- test(f,fit,'development',FALSE)
