# Run only after followup.R. Load public outputs solely for discrepancy accounting.
source("common.R")
repo <- Sys.getenv("MR_RELEASE",datafile("publication-v010"))
pub <- function(f) file.path(repo,"followup",f)
obj <- function(f) jsonlite::fromJSON(pub(f))
tab <- function(f,public=TRUE) read.csv(file.path(if(public) "results" else "_local",paste0(f,".csv")))
d <- tab("D_rows",FALSE); a <- tab("ABC_rows",FALSE)
ref <- read.csv(pub("phase2/results/vintage_d_forecasts.csv"))
refB <- read.csv(pub("phase2-duration/results/predictions.csv"))
refC <- read.csv(pub("phase2-flows/results/predictions.csv"))
cal <- tab("D_calendar"); cal0 <- obj("phase2-vintage-d/release_calendar.json")
D <- obj("phase2-vintage-d/results.json")
A <- obj("phase2/results/us_discovery.json")
B <- obj("phase2-duration/results/scores.json")
C <- obj("phase2-flows/results/results.json")
out <- list()
check <- function(key,x,y,tol=1e-9) {
  stopifnot(length(x)>0,length(x)==length(y),is.null(out[[key]]))
  dif <- if(is.numeric(x) && is.numeric(y)) abs(x-y) else as.numeric(as.character(x)!=as.character(y))
  dif[is.na(x)&is.na(y)] <- 0; dif[xor(is.na(x),is.na(y))] <- Inf
  out[[key]] <<- data.frame(check=key,n=length(dif),max_abs=max(dif),tolerance=tol,failures=sum(dif>tol))
}
check("D planning calendar",cal$origin,cal0$origin)
check("D origin as-of dates",cal$cutoff,cal0$forecast_information_cutoff)
check("D endpoint months",cal$endpoint,cal0$endpoint)
# The one unavailable target has a blank CSV date vs a JSON null.
cal$release[cal$release==""] <- NA_character_
check("D first joint dates",cal$release,cal0$target_information_date)
check("D eligibility",cal$reason=="",lengths(cal0$excluded)==0)
check("D scored months",d$origin,substr(ref$origin,1,7))
check("D scored endpoints",d$endpoint,substr(ref$target_ref,1,7))
check("D scored release dates",d$release,ref$target_day)
check("D actual",d$y,ref$y)
check("D momentum shares and AR terms",as.matrix(d[c("m","S15","S27",paste0("d",1:6))]),
      as.matrix(ref[c("mom","share15","share27",paste0("d",0:5))]))
check("D six forecast series",as.matrix(d[c("zero","drift","momentum","gap.1","AR6","D")]),
      as.matrix(ref[c("no_change","drift","momentum","gap","AR6","D")]))
# Additional training row test if the original non-distributed intermediate is available.
if(file.exists(datafile("phase2-vintage-d","training.json"))) {
  r <- tab("D_training",FALSE)
  t <- jsonlite::fromJSON(datafile("phase2-vintage-d","training.json"))
  check("D optional archived training months",r$origin,t$origin)
  check("D optional archived training inputs and outcome",as.matrix(r[c("m","gap","S15","S27","y",paste0("d",1:6))]),
        as.matrix(t[c("m","gap","d_share","l_share","actual",paste0("delta",0:5))]))
}
coefD <- tab("D_coefficients")
check("D OLS model coefficients",coefD$estimate,unlist(D$coefficients[-1]))
infD <- obj("phase2-vintage-d/training_inference.json")$estimates
check("D HAC SE p and limits",as.matrix(subset(coefD,model=="D",select=c(se,p,low,high))),
      t(sapply(infD,function(i) c(i$hac6_se,i$p_normal,i$ci95))))
met <- tab("D_metrics")
check("D paper period metrics",as.vector(t(as.matrix(met[met$period%in%c("full","in2020","from2021"),c("MAE","RMSE","signed")]))),
      unlist(D$metrics_pp))
g <- tab("D_gates")
check("D twenty gate components",as.vector(t(cbind(g$delta<=-.02,g$relative_gain>=.05,g$boot_high<0,
    g$RMSE_delta<=0,g$from2021_delta<=0))),unlist(D$required_criteria))
check("D acceptance",all(g$pass),D$acceptance_passed)
for(id in c("B","C")) {
  u <- if(id=="B") refB else refC
  check(paste(id,"origins"),a$origin,substr(u$origin,1,7))
  check(paste(id,"endpoints"),plus_month(a$origin,6),substr(u[,2],1,7))
  check(paste(id,"actual"),a$y,u$actual_change)
}
check("B seven forecast series",as.matrix(a[c("zero","B0","B","D","AR6","gap.1","drift")]),as.matrix(refB[,4:10]))
check("C seven forecast series",as.matrix(a[c("EU","C","mix36","zero","drift","AR6","gap.1")]),as.matrix(refC[,5:11]))
m <- subset(tab("ABC_metrics"),period=="full"); rownames(m) <- m$model
map <- list(A=c(zero="no_change",drift="drift",gap="aggregate",A="composition"),
            B=c(zero="no_change",B0="drop_G",B="duration_gap",D="current_duration_shares",AR6="direct_AR6",gap="aggregate_gap",drift="historical_drift"),
            C=c(EU="EU",C="EUN",mix36="EUN_mix36",zero="no_change",drift="drift",AR6="AR6",gap="detrended_momentum"),
            D=c(zero="no_change",drift="drift",momentum="momentum",gap="momentum_gap",AR6="direct_AR6",D="D"))
check("A aggregate MAE RMSE",as.vector(t(as.matrix(m[names(map$A),c("MAE","RMSE")]))),unlist(A$metrics))
check("B aggregate metrics",as.vector(t(as.matrix(m[names(map$B),c("MAE","RMSE","signed")]))),unlist(B$scores))
check("C aggregate metrics",as.vector(as.matrix(m[names(map$C),c("MAE","RMSE","signed")])),unlist(C$scores[-1]))
cf <- tab("ABC_coefficients")
check("A coefficient and HAC",as.vector(t(as.matrix(subset(cf,model=="A")[c(1,3,2,4),c("estimate","se","p","low","high")]))),unlist(A$coefficients$composition))
check("B coefficient and HAC",as.vector(t(as.matrix(subset(cf,model=="B",select=c(estimate,se,low,high,p))))),unlist(B$coefficients$duration_gap))
p <- tab("ABC_paired"); q <- subset(tab("D_paired"),period=="full")
p <- rbind(p,q[names(p)])
intervals <- do.call(rbind,lapply(seq_len(nrow(p)),function(i) {
  nm <- p$candidate[i]; ctrl <- p$control[i]
  r <- get(nm)$paired[[map[[nm]][[ctrl]]]]
  z <- switch(nm, A=r$block_ci95, B=r$circular_12_ci95, C=r$block12_CI95_pp, D=r$ci95_12_observed_rows)
  delta <- switch(nm,A=r$mae_difference_composition_minus_baseline,B=r$difference_candidate_minus_rival,
                  C=r$EUN_minus_rival_MAE_pp,D=r$mae_D_minus_control)
  check(paste(nm,"paired mean vs",ctrl),p$delta[i],delta)
  if(nm%in%c("B","C")) check(paste(nm,"HAC vs",ctrl),unlist(p[i,c("HAC_SE","HAC_low","HAC_high")]),
                    if(nm=="B") c(r$HAC$HAC6_se,r$HAC$ci95) else c(r$HAC6_SE_pp,r$HAC6_CI95_pp))
  data.frame(candidate=nm,control=ctrl,R_low=p$boot_low[i],R_high=p$boot_high[i],released_low=z[1],released_high=z[2],
             R_minus_released_low=p$boot_low[i]-z[1],R_minus_released_high=p$boot_high[i]-z[2],
             upper_sign_same=sign(p$boot_high[i])==sign(z[2]),lower_sign_same=sign(p$boot_low[i])==sign(z[1]))
}))
save_table(intervals,"bootstrap_differences")
checks <- do.call(rbind,out)
save_table(checks,"followup_discrepancies")
cat(R.version.string,"; jsonlite",as.character(packageVersion("jsonlite")),"\n")
options(width=130); print(checks,row.names=FALSE,digits=5)
cat("Differences outside tolerance:",sum(checks$failures),"\n")
cat("Bootstrap endpoint sign differences, different random streams:",sum(!intervals$upper_sign_same)+sum(!intervals$lower_sign_same),"\n")
