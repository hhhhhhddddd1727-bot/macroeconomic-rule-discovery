# Independent B3 econometrics, from the written protocol and masked WEO
# source calendar. Estimation, sample selection and scoring use base R.
source('utilities.R')
check('../structural/fiscal/PROTOCOL.md','404055655a449d7ca944f4e7cb01412eb2d9a83c8bebd0d4d27200969d4bd035')
check('VALIDATION_LOCK.md','261aa448fae02ef7ae11cec83984f285ea8dc2bf3976cd309b6df98961e7d82f')
devhash <- '6bf4c7f756a80a045ededc5ab9a718aae36bcec4572984db987eaecc5dc78885'
first.byte <- function(code) {
  stopifnot(grepl('^[A-Z0-9]{3}$',code))
  tmp <- tempfile(tmpdir='scratch')
  writeBin(charToRaw(paste0('phase3:',code)),tmp)
  key <- sha(tmp); unlink(tmp)
  strtoi(substr(key,1,2),16)
}
calendar <- function(file,digest,final=FALSE) {
  check(file,digest)
  a <- read.csv(file, colClasses=c(iso3='character'))
  stopifnot(!anyDuplicated(a[c('iso3','year')]),min(a$year)==1980,
            max(a$year)==if(final) 2024 else 2012)
  codes <- unique(a$iso3)
  reserve <- vapply(codes,first.byte,integer(1))<64L
  b <- data.frame(unit=a$iso3,reserved=unname(reserve[a$iso3]),
                  year=a$year,G=a$ngdp_fy,b=a$balance,d=a$debt)
  stopifnot(!anyNA(b$reserved),final||!any(b$reserved))
  b[order(b$unit,b$year),]
}
construct <- function(x) {
  # Date labels are target years. No available-row lags.
  index <- paste(x$unit,x$year)
  lag <- function(v,k) v[match(paste(x$unit,x$year-k),index)]
  g <- ifelse(x$G>0,x$G,NA_real_)
  S <- x$d-lag(x$d,1)*(lag(g,1)/g)+x$b
  s1 <- lag(S,1); s2 <- lag(S,2); s3 <- lag(S,3)
  three <- function(a,b,c) pmax(pmin(a,b),pmin(a,c),pmin(b,c))
  out <- data.frame(unit=x$unit,reserved=x$reserved,origin=x$year-1,target=x$year,
                    actual=S,naive=s1,lag1=s2,lag2=s3,zero=0,
                    unscaled=three(0,s1,s2),mean3=(s1+s2+s3)/3,
                    median3=three(s1,s2,s3))
  out[is.finite(S)&is.finite(s1)&is.finite(s2)&is.finite(s3),]
}

# Solve LAD's LP without relying on a general optimizer. Warm-start
# via smoothed absolute loss; certify an exact candidate vertex by the
# LP dual. Reject ambiguous/singular vertices or a primal-dual gap.
lad <- function(X,y) {
  b <- .lm.fit(X,y)$coefficients
  for(tau in 10^(0:-7)) {
      for(k in 1:350L) {
          r <- y-drop(X%*%b)
          rw <- (r^2+tau^2)^(-.25)
          fit <- .lm.fit(X*rw,y*rw)
          stopifnot(fit$rank==ncol(X))
          change <- max(abs(b-fit$coefficients))
          b <- fit$coefficients
          if(change < 1e-10) break
      }
  }
  near <- head(order(abs(y-drop(X%*%b))),30)
  sets <- combn(near,ncol(X))
  for(j in seq_len(ncol(sets))) {
      i <- sets[,j]
      if(qr(X[i,])$rank!=ncol(X)) next
      vertex <- solve(X[i,],y[i])
      r <- y-drop(X%*%vertex)
      u <- sign(r)
      u[i] <- solve(t(X[i,]),-crossprod(X[-i,],u[-i]))
      if(any(abs(u[i])>1+1e-9)) next
      gap <- sum(abs(r))-sum(u*y)
      moment <- max(abs(crossprod(X,u)))
      if(abs(gap)>1e-7 || moment>1e-7) next
      return(list(beta=vertex,primal=sum(abs(r)),dual=sum(u*y),gap=gap,
             moment=moment,dual_vertex_max=max(abs(u[i]))))
  }
  stop('No LAD vertex with a verified dual certificate found')
}
estimate <- function(tr) {
  stopifnot(nrow(tr)>=300L,sum(tr$unscaled!=0)>=50L)
  active <- tr[tr$unscaled!=0,]
  q <- active$actual/active$unscaled; w <- abs(active$unscaled)
  i <- order(q)
  j <- i[which(2*cumsum(w[i])>=sum(w))[1]]
  gamma <- q[j]
  X <- cbind(1,tr$naive,tr$lag1)
  ols <- .lm.fit(X,tr$actual); stopifnot(ols$rank==ncol(X))
  l <- lad(X,tr$actual)
  mass <- sort(tapply(w,active$unit,sum)/sum(w),decreasing=TRUE)
  list(gamma=gamma,ols=ols$coefficients,lad=l$beta,
       certificate=data.frame(fit=nrow(tr),countries=length(unique(tr$unit)),
         active=nrow(active),gamma=gamma,max_country=names(mass)[1],mass=unname(mass[1]),
         max_row=max(w)/sum(w),median_country=active$unit[j],
         median_target=active$target[j],primal=l$primal,dual=l$dual,
         gap=l$gap,max_dual_moment=l$moment,max_vertex_dual=l$dual_vertex_max))
}
fitout <- function(fit,prefix) {
  save_table(fit$certificate,paste0(prefix,'_parameters'))
  mat <- rbind(ols=fit$ols,lad=fit$lad)
  save_table(data.frame(model=rownames(mat),intercept=mat[,1],current=mat[,2],lag1=mat[,3]),
             paste0(prefix,'_fitted_benchmarks'))
}
predictors <- function(rows,fit) {
    X <- cbind(1,rows$naive,rows$lag1)
    transform(rows,ols=drop(X%*%fit$ols),lad=drop(X%*%fit$lad),candidate=fit$gamma*unscaled)
}
controls <- c('zero','naive','unscaled','mean3','median3','ols','lad')
test <- function(f,fit,label,final) {
   years <- if(final) 2014:2024 else 2004:2012
   panel <- label=='joint'
   adequate <- nrow(f)>=(if(panel)75 else 150) &&
       length(unique(f$unit))>=(if(panel)10 else 20) && setequal(years,f$target)
   active <- f$unscaled!=0
   metrics <- do.call(rbind,lapply(c(controls,'candidate'),function(k) {
       s <- function(i) scores(f$actual[i],f[[k]][i])
       data.frame(panel=label,model=k,as.list(s(seq_len(nrow(f)))),
                active_MAE=unname(s(active)['MAE']),inactive_MAE=unname(s(!active)['MAE']))
   }))
   save_table(metrics,paste0('fiscal_',label,'_metrics'))
   print(metrics,digits=7,row.names=FALSE)
   loss <- abs(f$actual-f$candidate)
   diagnostics <- do.call(rbind,lapply(controls,function(k) {
       gain <- abs(f$actual-f[[k]])-loss
       first <- f$target<=if(final) 2019L else 2007L
       data.frame(panel=label,control=k,early_gain=mean(gain[first]),late_gain=mean(gain[!first]),
             paired(f$origin,f$unit,f$origin,f$actual,f$candidate,f[[k]],
                    1,years-1,panel=TRUE))
   }))
   save_table(diagnostics,paste0('fiscal_',label,'_dependence'))
   decision <- diagnostics[diagnostics$control%in%if(final)c('zero','lad') else 'zero',]
   gates <- data.frame(panel=label,n=nrow(f),countries=length(unique(f$unit)),active=sum(active),
        adequate=adequate,sign=fit$gamma>0&&fit$gamma<=1,
        absolute=min(-diagnostics$delta),percent=min(diagnostics$gain_pct),
        rmse=metrics$RMSE[metrics$model=='candidate']<=metrics$RMSE[metrics$model=='zero'],
        early=min(decision$early_gain),late=min(decision$late_gain),
        min_country_deletion=-max(decision$max_delete_unit))
   if(final) {
       blocks <- original_blocks(f)
       save_table(blocks,paste0('fiscal_',label,'_block_gate'))
       gates$lower <- min(blocks$lower[blocks$control%in%c('zero','lad')])
       gates$pass <- with(gates,adequate & sign & absolute>=.05 & percent>=2 &
                   rmse & early>0 & late>0 & min_country_deletion>0 & lower>0)
       gates$overlay <- all(diagnostics$check=='numerical_conditions_only')
       gates$cleared <- gates$pass & gates$overlay
   } else {
       gates$advance <- with(gates,adequate & sign & absolute>=.02 & percent>=1 &
               rmse & early>0 & late>0)
   }
   period <- do.call(rbind,lapply(years,function(y) {
        a <- f$target==y
        data.frame(panel=label,target=y,n=sum(a),active=sum(active[a]),
               lapply(f[a,c(controls,'candidate')],function(v)mean(abs(v-f$actual[a]))))
   }))
   save_table(period,paste0('fiscal_',label,'_year_MAE'))
   save_table(gates,paste0('fiscal_',label,'_gates'))
   print(gates,digits=7,row.names=FALSE)
   gates
}
