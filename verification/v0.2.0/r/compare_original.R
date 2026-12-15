# Compare to v0.2.0 aggregate records. Additional optional checks use the
# original private row exports, never as model inputs.
source("common.R")
options(width=120)
repo <- Sys.getenv("MR_RELEASE",datafile("publication-v010"))
metrics <- function(f) jsonlite::fromJSON(file.path(repo,"results","metrics",paste0(f,".json")))
published <- function(f) read.csv(file.path(repo,"results","tables",paste0(f,".csv")))
tab <- function(f) read.csv(file.path("results",paste0(f,".csv")))
rows <- function(f) read.csv(file.path("_local",paste0(f,"_rows.csv")))
out <- list()
check <- function(label,x,y,tol=1e-9) {
  stopifnot(length(x)==length(y),length(x)>0,is.null(out[[label]]))
  dif <- if(is.numeric(x)&&is.numeric(y)) abs(x-y) else as.numeric(as.character(x)!=as.character(y))
  dif[is.na(x)&is.na(y)] <- 0
  dif[xor(is.na(x),is.na(y))] <- Inf
  out[[label]] <<- data.frame(check=label,n=length(dif),max_abs=max(dif),tolerance=tol,failures=sum(dif>tol))
}
z <- metrics("results")
v <- metrics("vintage_results")
p <- metrics("extensions/payroll_outcome")
states <- metrics("state_results")
divisions <- metrics("division_results")
W <- metrics("extensions/reserve_cover")
B <- metrics("extensions/debt_service_growth")
a <- tab("national_metrics")
h <- tab("housing_supplement_metrics")
map <- c(zero="No change",AR6="Unemployment AR",initial="Initial only",
         additive="Additive distinct windows",concurrent="Additive recent claims",
         interaction="Signed pressure interaction")
paymap <- c(zero="zero",drift="drift",momentum="momentum",AR6="AR6",initial="initial",
            concurrent="recent_claims",additive="additive",interaction="pressure")
hmap <- c(zero="Persistence",mature="Mature pipeline",stock="Total pipeline",
          AR_starts="AR + starts",joint="All terms")
score <- function(df,mod,cols=c("MAE","RMSE","signed")) {
  stopifnot(!anyDuplicated(df$model),all(mod%in%df$model))
  as.vector(t(as.matrix(df[match(mod,df$model),cols])))
}
for(mode in c("expanding","fixed")) {
  suff <- if(mode=="fixed") "_fixed" else ""
  check(paste("Revised US metrics",mode),
        score(subset(a,study=="revised"&period=="full"&method==mode),names(map)),
        unlist(z$labor_exploratory$models[paste0(map,suff)]))
  hm <- rbind(subset(a,study=="housing"&period=="full"&method==mode),
              subset(h,method==mode&model%in%c("AR_starts","joint")))
  check(paste("Housing metrics with supplement",mode),score(hm,names(hmap)),
        unlist(z$housing_primary$models[paste0(hmap,suff)]))
}
check("ALFRED claims metrics",score(subset(a,study=="vintage"&period=="full"&method=="expanding"),names(map)),
      unlist(v$metrics[map]))
for(nm in c("fixed","recursive","same_vintage_target")) {
  pm <- if(nm=="recursive") "expanding" else "fixed"
  q <- if(nm=="same_vintage_target") "endpoint_vintage_both_levels" else "full"
  check(paste("Payroll MAE RMSE",nm),
        score(subset(a,study=="payroll"&period==q&method==pm),names(paymap),c("MAE","RMSE")),
        as.vector(rbind(unlist(p[[nm]]$mae[paymap]),unlist(p[[nm]]$rmse[paymap]))))
}
tr <- tab("payroll_transfer")
check("Unemployment to payroll rank correlations",tr$rho[match(names(paymap)[3:8],tr$model)],
      unlist(p$unemployment_transfer_spearman[paymap[3:8]]))
# Regions and divisions: the Census Midwest is labelled North Central in R.
geo <- tab("geographic_metrics")
g <- c(list(states=states$primary,divisions=divisions$primary),
        states$leave_region_out,divisions$leave_one_division_out)
for(id in names(g)) {
  group <- if(id%in%c("states","divisions")) id else paste0("leave_out_",sub("Midwest","North Central",id))
  r <- subset(geo,experiment==group & period=="full")
  ref <- g[[id]]
  check(paste("Geographic metrics and n",id),
    c(r$n_train[1],r$n[1],score(r,c("zero","momentum","initial","additive","concurrent","interaction"))),
    c(ref$n_train,ref$n_test,unlist(ref$metrics)))
}
# IRLS and release optimizer are independent; report discrepancies to full precision.
wm <- tab("WDI_metrics"); bm <- tab("IMF_BIS_metrics")
for(k in c("full","reserved","early")) {
  u <- W$scores[[switch(k,full="all",reserved="withheld_countries",early="past_2005_14")]]
  j <- B[[switch(k,full="all",reserved="country_holdout",early="pre2020")]]
  check(paste("WDI metrics",k),score(wm[wm$period==k,],c("zero","additive","dynamic","candidate"),c("MAE","RMSE")),
        as.vector(rbind(unlist(u$mae),unlist(u$rmse))),1e-6)
  check(paste("IMF BIS metrics",k),score(bm[bm$period==k,],c("additive","dynamic","candidate","persistence","median"),
        c("MAE","RMSE")),unlist(j$metrics),1e-6)
}
wc <- tab("WDI_coefficients"); bc <- tab("IMF_BIS_coefficients")
check("WDI coefficients",wc$estimate,unlist(W$coefficients[c("candidate","additive","dynamic")]),1e-6)
check("IMF BIS coefficients",bc$estimate,unlist(c(B$models[[3]],B$models[[1]],B$models[[2]][c(1:3,5,6,4)])),1e-6)
# Cross-software diagnostics compare statistics, not MacKinnon p-value surfaces.
harmonize <- function(df) {
  m <- c(mature="mature_gap",stock="total_gap",starts="start_gap",m="mom",x="i",xp="ip","(Intercept)"="intercept")
  ok <- df$term%in%names(m)
  df$term[ok] <- m[df$term[ok]]
  df
}
compare_df <- function(x,y,keys,xcols,ycols,label,tol=1e-8) {
  key <- function(t) do.call(paste,t[keys])
  stopifnot(!anyDuplicated(key(x)),!anyDuplicated(key(y)),setequal(key(x),key(y)))
  check(label,as.matrix(x[xcols]),as.matrix(y[match(key(x),key(y)),ycols]),tol)
}
common <- c("series","sample","term")
est <- harmonize(tab("diagnostic_estimates")); est$bandwidth <- est$lags
compare_df(est,published("estimates"),c(common,"model","bandwidth"),c("estimate","se","low","high","p"),
           c("coef","se","lo","hi","p_two_sided"),"OLS HAC: 90 coefficient records")
compare_df(harmonize(tab("diagnostic_VIF")),published("collinearity"),c(common,"model"),c("VIF","condition"),
           c("VIF","standardized_condition"),"VIF and condition numbers")
cols <- c("adf_stat","adf_lags","adf_n","kpss_stat","kpss_lags")
compare_df(harmonize(tab("diagnostic_stationarity")),published("stationarity"),common,cols,cols,
           "ADF and KPSS statistics and orders")
cols <- c("chi_square","df","p","p_holm_six")
compare_df(tab("diagnostic_wald"),published("specification_tests"),c("series","sample","check"),cols,cols,
           "HAC Wald and Holm tests")
# Optional local row-level checks. Public users need only aggregate release files.
for(id in c("revised","vintage","housing")) {
  f <- datafile(paste0(if(id=="revised") "labor" else id,"_predictions.csv"))
  if(file.exists(f)) {
    r <- rows(id); b <- read.csv(f,check.names=FALSE)
    if(id=="housing") {
      a1 <- rows("housing_supplement")
      r$AR_starts <- a1$AR_starts; r$joint <- a1$joint
    }
    cols <- if(id=="housing") hmap else map
    check(paste("Optional",id,"dates"),r$origin,b[[1]])
    check(paste("Optional",id,"outcomes"),r$actual,b$actual_change)
    check(paste("Optional",id,"forecasts"),as.matrix(r[names(cols)]),as.matrix(b[unname(cols)]))
  }
}
f <- datafile("teams","validation","predictions.json")
if(file.exists(f)) {
  r <- rows("payroll"); b <- jsonlite::fromJSON(f)
  check("Optional payroll dates",r$origin,b$origin)
  check("Optional payroll outcomes",r$actual,b$y)
  check("Optional payroll forecasts",as.matrix(r[names(paymap)]),as.matrix(b[paste0("fixed_",paymap)]))
}
for(id in c("state","division")) {
  f <- datafile(paste0(id,"_heldout_forecasts.csv"))
  if(file.exists(f)) {
    b <- read.csv(f); r <- rows(paste0(id,"s"))
    key <- c(id,"month"); r[[id]] <- r$area; r$month <- r$origin
    compare_df(r,b,key,names(r)[4:9],names(b)[9:14],paste("Optional",id,"forecasts"))
    compare_df(r,b,key,"y","y",paste("Optional",id,"outcomes"))
  }
}
for(id in c("WDI","IMF_BIS")) {
  alt <- id=="WDI"
  f <- datafile("teams",if(alt)"alt" else "credit","predictions.csv")
  if(file.exists(f)) {
    b <- read.csv(f,check.names=FALSE); r <- rows(id); key <- c("iso3","target")
    b$target <- b$target_year
    flag <- if(alt)"withheld" else "held"; b[[flag]] <- as.logical(b[[flag]])
    compare_df(r,b,key,if(alt)c("zero","additive","candidate","dynamic") else c("additive","dynamic","candidate","persistence","median"),
               names(b)[if(alt)18:21 else 14:18],paste("Optional",id,"forecasts"),1e-6)
    compare_df(r,b,key,"y",if(alt)"change" else "outcome",paste("Optional",id,"outcomes"))
    compare_df(r,b,key,"hold",if(alt)"withheld" else "held",paste("Optional",id,"holdout flags"))
  }
}
checks <- do.call(rbind,out)
save_table(checks,"original_discrepancies")
cat(R.version.string,"; jsonlite",as.character(packageVersion("jsonlite")),"\n")
print(checks,row.names=FALSE,digits=6)
cat("Discrepancies above tolerance:",sum(checks$failures),"\n")
