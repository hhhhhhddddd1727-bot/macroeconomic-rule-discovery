# Independent WDI and IMF/BIS fits. No dependence on prepared forecast panels.
source("common.R")
cat(R.version.string,"; WDI and IMF/BIS\n")
reserved <- function(id) {
  stopifnot(grepl("^[A-Z]{3}$",id))
  path <- tempfile()
  on.exit(unlink(path))
  writeBin(charToRaw(id),path)
  hex <- strsplit(substr(system2("sha256sum",shQuote(path),stdout=TRUE),1,64),"")[[1]]
  # 16 = 1 mod 5, so summing hex digits gives the full SHA-256 residue.
  stopifnot(length(hex)==64)
  sum(strtoi(hex,16))%%5==0
}
# Fixed-threshold Huber optimization by iteratively weighted least squares.
# Weight=1 inside +/-3 points, weight=3/|residual| outside. No scale refit.
Huber <- function(f,d) {
  X <- model.matrix(f,d)
  b <- lm.fit(X,d$y)$coefficients
  for(k in seq_len(500)) {
    u <- d$y-drop(X%*%b)
    w <- 3/pmax(3,abs(u))
    b1 <- lm.wfit(X,d$y,w)$coefficients
    delta <- max(abs(b1-b))
    b <- b1
    if(delta<1e-12) break
  }
  score <- max(abs(crossprod(X,pmin(3,pmax(-3,d$y-drop(X%*%b))))))/nrow(X)
  stopifnot(delta<1e-12,score<1e-8)
  list(coef=b,max_gradient=score,k=k,formula=f)
}
cluster <- function(d,l,k=1,B=10000,seed=51215) {
  agg <- rowsum(cbind(d,rep(1,length(d))),l,reorder=TRUE)
  z <- blocks(nrow(agg),k,B,seed)
  dist <- colSums(matrix(agg[z,1],nrow(z)))/colSums(matrix(agg[z,2],nrow(z)))
  c(low=unname(quantile(dist,.025)),high=unname(quantile(dist,.975)))
}
assess_panel <- function(d,study,cut,models) {
  stopifnot(!anyDuplicated(d[c("iso3","target")]))
  d <- d[complete.cases(d),]
  codes <- unique(d$iso3)
  d$hold <- vapply(setNames(codes,codes),reserved,logical(1))[d$iso3]
  train <- d[d$target<=cut & !d$hold,]
  test <- d[d$target>cut,]
  cat(study,": train",nrow(train),"in",length(unique(train$iso3)),"; test",nrow(test),"in",
      length(unique(test$iso3)),"; withheld",sum(test$hold),"in",length(unique(test$iso3[test$hold])),"\n")
  fits <- lapply(models,Huber,d=train)
  coefficients <- do.call(rbind,lapply(names(fits),function(nm) {
    z <- fits[[nm]]
    data.frame(model=nm,n=nrow(train),iterations=z$k,max_gradient=z$max_gradient,
               term=names(z$coef),estimate=z$coef)
  }))
  save_table(coefficients,paste0(study,"_coefficients"))
  print(subset(coefficients,term=="product"),digits=8,row.names=FALSE)
  pr <- as.data.frame(lapply(fits,function(z) drop(model.matrix(z$formula,test)%*%z$coef)))
  if(study=="WDI") {
    pr$zero <- 0
    splits <- list(early=test$target<=2014,late=test$target>=2015,binding=test$product>0)
  } else {
    pr$persistence <- test$g; pr$median <- test$trend
    splits <- list(early=test$target<2020,pandemic=test$target%in%2020:2021,from2022=test$target>=2022)
  }
  splits <- c(list(full=rep(TRUE,nrow(test)),reserved=test$hold,not_reserved=!test$hold),splits)
  m <- by_period(test$y,pr,splits)
  print(subset(m,period%in%c("full","reserved")),digits=7,row.names=FALSE)
  save_table(m,paste0(study,"_metrics"))
  save_table(data.frame(test[c("iso3","target","hold","y")],pr),paste0(study,"_rows"),FALSE)
  l <- abs(test$y-pr$candidate)-abs(test$y-pr$additive)
  e <- tapply(l,test$iso3,mean)
  ye <- tapply(l,test$target,mean)
  cat("candidate minus additive loss:",mean(l),"; 95% intervals for pooled mean;\n")
  ci <- rbind(country=cluster(l,test$iso3),time=cluster(l,test$target,3,seed=51216))
  print(ci,digits=7)
  save_table(data.frame(resample=rownames(ci),delta=mean(l),ci,equal_country_delta=mean(e),
             fraction_countries_won=mean(e<0),fraction_years_won=mean(ye<0)),paste0(study,"_paired"))
}
# Provider values in the archived WDI country-calendar extract (before any modeling).
x <- read.csv(datafile("teams","alt","wdi.csv"),na.strings=c("","."))
stopifnot(!anyDuplicated(x[c("iso3","year")]),all(x$cover>=0,na.rm=TRUE))
panels <- base::split(x,x$iso3)
W <- do.call(rbind,lapply(panels,function(p) {
  p <- p[order(p$year),]; a <- p$account
  stopifnot(all(p$year==1970:2024),nrow(p)==55)
  i <- 6:54
  D <- pmax(-a[i],0);R <- pmax(1-p$cover[i]/3,0)
  data.frame(iso3=p$iso3[i],target=p$year[i]+1,y=a[i+1]-a[i],
             gap=vapply(i,function(j) median(a[j-1:5]),numeric(1))-a[i],D=D,R=R,
             product=D*R,level=a[i],change=a[i]-a[i-1],lc=log1p(p$cover[i]))
}))
assess_panel(W,"WDI",2004,list(candidate=y~gap+D+R+product,additive=y~gap+D+R,
                                dynamic=y~gap+D+R+level+change+lc))
# October 2026 IMF DataMapper extract and two contemporaneous BIS flat files.
# Restrict to private nonfinancial sector, Q4, public/normal data.
ISO <- c(AU="AUS",BE="BEL",BR="BRA",CA="CAN",CH="CHE",CN="CHN",CZ="CZE",DE="DEU",
         DK="DNK",ES="ESP",FI="FIN",FR="FRA",GB="GBR",HK="HKG",HU="HUN",ID="IDN",
         IN="IND",IT="ITA",JP="JPN",KR="KOR",MX="MEX",MY="MYS",NL="NLD",NO="NOR",
         PL="POL",PT="PRT",RU="RUS",SE="SWE",TH="THA",TR="TUR",US="USA",ZA="ZAF")
gdp <- jsonlite::fromJSON(datafile("teams","data","imf_sources","NGDP_RPCH.json"))$values$NGDP_RPCH
BIS <- function(type) {
  f <- datafile("teams","data","intl_sources",paste0("BIS_",type,".zip"))
  p <- read.csv(unz(f,unzip(f,list=TRUE)$Name),check.names=FALSE)
  getcol <- function(id) p[[grep(paste0("^",id,":"),names(p))]]
  country <- substr(getcol("BORROWERS_CTY"),1,2); q <- getcol("TIME_PERIOD")
  keep <- startsWith(getcol("OBS_CONF"),"F:") & startsWith(getcol("OBS_STATUS"),"A:") &
          endsWith(q,"Q4") & startsWith(p[[6]],"P:")
  if(type=="GAP") keep <- keep & startsWith(getcol("TC_LENDERS"),"A:") & startsWith(getcol("CG_DTYPE"),"C:")
  if(type=="DSR") stopifnot(setequal(unique(country[keep]),names(ISO)))
  val <- setNames(getcol("OBS_VALUE")[keep],paste(country[keep],substr(q[keep],1,4)))
  stopifnot(!anyDuplicated(names(val)))
  val
}
dsr <- BIS("DSR"); gap <- BIS("GAP")
credit <- do.call(rbind,lapply(names(ISO),function(id) {
  key <- ISO[[id]]
  yr <- 1980:2024
  g <- unname(unlist(gdp[[key]])[as.character(yr)])
  s <- unname(dsr[paste(id,yr)])
  x <- unname(gap[paste(id,yr)])
  i <- 6:44
  trend5 <- function(x) vapply(i,function(j)median(x[j-1:5]),numeric(1))
  v <- s[i]-trend5(s)
  B <- pmax(x[i],0); V <- pmax(v,0)
  data.frame(iso3=key,target=yr[i]+1,y=g[i+1],trend=trend5(g),g=g[i],before=g[i-1],
             B=B,V=V,product=B*V,signed_gap=x[i],stress=v)
}))
assess_panel(credit,"IMF_BIS",2010,list(candidate=y~trend+g+B+V+product,additive=y~trend+g+B+V,
                                        dynamic=y~trend+g+signed_gap+stress+before))
