# U.S. state and Census-division tests using ETA 539 + seasonally adjusted LAUS.
source("common.R")
cat(R.version.string,"; national geographic sensitivity\n")
file <- function(f) rawfile("state_input",f)
A <- read.csv(file("ar539.csv"),colClasses=c("character","character","NULL","character","numeric",
  rep("NULL",4),"numeric",rep("NULL",15)))
stopifnot(!anyDuplicated(A[c("st","rptdate")]),!anyDuplicated(A[c("st","c2")]),all(as.Date(A$rptdate)-as.Date(A$c2)==7))
laus <- function(f,prefix) {
  x <- read.delim(file(f),strip.white=TRUE,na.strings=c("-",""))
  i <- startsWith(x$series_id,prefix) & endsWith(x$series_id,"0000000000003") & x$period!="M13"
  z <- x[i,]
  u <- setNames(z$value,paste(substr(z$series_id,6,7),paste0(z$year,"-",substr(z$period,2,3))))
  stopifnot(!anyDuplicated(names(u)),length(u)>0)
  u
}
state_rates <- laus("laus_sa.tsv","LASST")
div_rates <- laus("laus_division.tsv","LASRD")
fips <- setNames(sprintf("%02d",setdiff(1:56,c(3,7,11,14,43,52))),state.abb)
divisions <- c("New England","Middle Atlantic","East North Central","West North Central",
               "South Atlantic","East South Central","West South Central","Mountain","Pacific")
members <- setNames(lapply(divisions,function(d) c(state.abb[state.division==d],if(d=="South Atlantic")"DC")),81:89)
stopifnot(length(unique(unlist(members)))==51)
months <- month_seq("1988-01","2024-12")
end <- as.Date(paste0(plus_month(months,1),"-01"))-1L
sat <- end-(as.POSIXlt(end)$wday+1L)%%7L
weeks <- seq(min(sat)-59L*7,max(sat),by="week")
idx <- match(sat,weeks)
agg <- function(v,k) {
  z <- matrix(NA_real_,nrow=length(weeks),ncol=51,dimnames=list(NULL,c(state.abb,"DC")))
  keep <- k%in%as.character(weeks) & A$st%in%colnames(z)
  z[cbind(match(k[keep],as.character(weeks)),match(A$st[keep],colnames(z)))] <- v[keep]
  z
}
initial <- agg(A$c3,A$rptdate)
continued <- agg(A$c8,A$c2)
clip <- function(z) pmin(log(2),pmax(-log(2),z))
panel <- function(id,states,code,rates) {
  I <- rowSums(initial[,states,drop=FALSE]); C <- rowSums(continued[,states,drop=FALSE])
  group <- function(x,w) rowMeans(matrix(x[outer(idx,w:(w+3),"-")],ncol=4))
  x <- clip(log(group(I,0)/group(I,52)))
  p <- clip(log((group(C,4)/group(I,4))/(group(C,56)/group(I,56))))
  cc <- clip(log(group(C,0)/group(C,52)))
  ur <- function(h) unname(rates[paste(code,plus_month(months,h))])
  z <- data.frame(area=id,origin=months,y=ur(6)-ur(0),m=ur(0)-ur(-3),x=x,p=p,xp=x*p,cc=cc)
  z[complete.cases(z),]
}
sp <- do.call(rbind,lapply(state.abb,function(st) panel(st,st,fips[[st]],state_rates)))
dp <- do.call(rbind,lapply(names(members),function(id) panel(id,members[[id]],id,div_rates)))
forms <- list(momentum=y~m,initial=y~m+x,additive=y~m+x+p,concurrent=y~m+x+cc,interaction=y~m+x+p+xp)
run <- function(d,held,name,primary=FALSE) {
  tr <- subset(d,!area%in%held & origin<="2014-06")
  te <- subset(d,area%in%held & origin>="2015-01")
  stopifnot(nrow(te)==length(held)*120)
  models <- fitall(tr,forms)
  yhat <- forecast(models,te)
  i <- te$origin
  scores <- by_period(te$y,yhat,list(full=rep(TRUE,length(i)),pre2020=i<="2019-06",from2022=i>="2022-01"))
  if(primary) {
    cat(name,"training",nrow(tr),"test",nrow(te),"; initial xp:",coef(models$interaction)["xp"],"\n")
    print(subset(scores,period=="full"),digits=8,row.names=FALSE)
    save_table(data.frame(te[c("area","origin","y")],yhat),paste0(name,"_rows"),FALSE)
    save_table(do.call(rbind,lapply(names(models),function(nm){
      b <- coef(models[[nm]])
      data.frame(model=nm,term=names(b),estimate=b)
    })),paste0(name,"_coefficients"))
    # Losses averaged within each month, then month blocks paired across areas.
    L <- rowsum(abs(te$y-as.matrix(yhat)),i)/length(held)
    pairs <- paired(rep(0,nrow(L)),as.data.frame(L),"interaction",c("additive","zero"))
    save_table(pairs,paste0(name,"_paired"))
  }
  data.frame(experiment=name,n_train=nrow(tr),xp=unname(coef(models$interaction)["xp"]),scores)
}
primaryS <- run(sp,c("AL","CA","CO","IL","MA","MI","NC","NY","TX","WA"),"states",TRUE)
primaryD <- run(dp,c("81","83","88"),"divisions",TRUE)
regruns <- lapply(levels(state.region),function(r) run(sp,state.abb[state.region==r],paste0("leave_out_",r)))
divruns <- lapply(names(members),function(id) run(dp,id,paste0("leave_out_",id)))
save_table(do.call(rbind,c(list(primaryS,primaryD),regruns,divruns)),"geographic_metrics")
