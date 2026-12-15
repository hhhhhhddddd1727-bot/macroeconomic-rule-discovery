# C02 from the five source ZIP files. All model choices from P3_C02_SCREEN.md.
source('utilities.R')
source('huber.R')
check('../coordinator/P3_C02_SCREEN.md','3abec48f6e361ffadf24224480f27b11f27a7fc2cfb5fb21ef41a9a0e0ba0f3a')
inputs <- read.table("exchange_inputs.sha256",col.names=c("hash","file"))
for(i in seq_len(nrow(inputs))) check(inputs$file[i],inputs$hash[i])
yrs <- 1972:2007
archive <- function(id,part) {
    f <- file.path('../coordinator/raw_fx',paste0(id,'.zip'))
    names <- unzip(f,list=TRUE)$Name
    metadata <- part=='meta'
    n <- grep(if(metadata)'^Metadata_Country_' else '^API_',names,value=TRUE)
    stopifnot(length(n)==1L)
    stream <- unz(f,n,open="r"); on.exit(close(stream))
    lines <- readLines(stream,warn=FALSE,encoding='UTF-8')
    read.csv(text=paste(lines,collapse='\n'),skip=if(metadata)0 else 4,
             colClasses="character",na.strings="",check.names=FALSE)
}
byte <- function(code) {
    tmp <- tempfile(tmpdir="scratch")
    writeBin(charToRaw(paste0('phase3:',code)),tmp)
    h <- sha(tmp); unlink(tmp)
    strtoi(substr(h,1,2),16)
}
meta <- archive('FP.CPI.TOTL','meta')
pool <- sort(meta[[1]][!is.na(meta$Region)])
stopifnot(all(nchar(pool)==3),!anyDuplicated(pool))
eligible <- pool[vapply(pool,byte,integer(1))>=64L]
series <- function(id) {
    # Numeric conversion only inside the development mask.
    f <- archive(id,'data'); codes <- f[['Country Code']]
    stopifnot(!anyDuplicated(codes),all(eligible%in%codes))
    a <- as.matrix(f[match(eligible,codes),as.character(yrs)])
    storage.mode(a) <- "numeric"
    a
}
delta <- function(m) {
    m[m<=0] <- NA_real_
    100*(log(m[,2:ncol(m)])-log(m[,1:(ncol(m)-1)]))
}
cap <- function(m) pmin(pmax(m,-50),50)
share <- function(m,t) pmin(pmax(rowMeans(m[,as.character(t-(1:3))])/100,0),2)
C <- delta(series('FP.CPI.TOTL'))
Y <- C-delta(series('NY.GDP.DEFL.ZS'))
E <- cap(delta(series('PA.NUS.FCRF')))
M <- series('NE.IMP.GNFS.ZS')
X <- series('NE.EXP.GNFS.ZS')
row <- function(t) {
    s <- as.character(t); b <- as.character(t-1L); future <- as.character(t+1L)
    data.frame(country=eligible,year=t,target=Y[,future],yt=cap(Y[,s]),
              lag=cap(Y[,b]),cpi=cap(C[,s]),e=E[,s],prior=E[,b],
              im=share(M,t),ex=share(X,t),row.names=NULL)
}
full <- do.call(rbind,lapply(c(1975:1990,1992:2006),row))
f <- full[complete.cases(full),]
train <- f[f$year<=1990,]; dev <- f[f$year>=1992,]
weights <- function(o) 1/as.numeric(table(o$country)[o$country])
print(c(nfit=nrow(train),ndev=nrow(dev),units=length(unique(dev$country))))
base <- target~yt+lag+cpi+e+prior+im+ex
forms <- list(controls=base,gross_import=update(base,.~.+e:im),
         unrestricted=update(base,.~.+e:im+e:ex),net=update(base,.~.+I(e*(im-ex))))
fits <- lapply(forms,function(ff) huber(ff,train,5,weights(train)))
fore <- data.frame(dev[c('country','year','target')],no_wedge=0,
        persistence=dev$yt,two_year_mean=(dev$yt+dev$lag)/2,
        lapply(fits,function(u) u$predict(dev)),row.names=NULL)
own_score("exchange",fore)
primary <- t(vapply(fore[4:ncol(fore)],function(m) scores(dev$target,m,weights(dev)),numeric(3)))
save_table(data.frame(model=rownames(primary),primary),'exchange_metrics')
terms <- do.call(rbind,lapply(names(fits),function(k) {
    m <- fits[[k]]
    data.frame(model=k,term=names(m$beta),estimate=m$beta,
               iterations=m$it,max_grad=m$max_abs_gradient)
}))
save_table(terms,'exchange_parameters')
comparators <- setdiff(rownames(primary),'net')
evidence <- do.call(rbind,lapply(comparators,function(k) {
    data.frame(control=k,paired(fore$year,fore$country,fore$year,fore$target,
                fore$net,fore[[k]],1,1992:2006,weights(dev)))
}))
save_table(evidence,'exchange_dependence')
gates <- data.frame(net_slope=unname(tail(fits$net$beta,1)),
   min_pct=min(evidence$gain_pct[evidence$control!='unrestricted']),
   unrestricted_gain=primary['unrestricted','MAE']-primary['net','MAE'])
gates$advance <- with(gates,net_slope>0 & min_pct>=2 & unrestricted_gain>=0)
save_table(gates,'exchange_gates')
print(primary,digits=7); print(gates,digits=7,row.names=FALSE)
