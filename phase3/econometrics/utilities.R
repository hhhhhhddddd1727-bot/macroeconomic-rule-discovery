# Run all scripts here. Requires R >=4.2, sha256sum or shasum on PATH.
source("inference.R")
options(digits=16,stringsAsFactors=FALSE,warn=2)
dir.create("results",showWarnings=FALSE)
dir.create("scratch",showWarnings=FALSE)
sha <- function(f) {
   stopifnot(file.exists(f))
   out <- if(nzchar(Sys.which("sha256sum"))) system2("sha256sum",shQuote(f),stdout=TRUE) else
            system2("shasum",c("-a","256",shQuote(f)),stdout=TRUE)
   stopifnot(grepl("^[[:xdigit:]]{64} ",out))
   substr(out,1,64)
}
check <- function(f,h) stopifnot(identical(sha(f),h))
save_table <- function(t,name,private=FALSE) {
    write.csv(t,file.path(if(private) "scratch" else "results",paste0(name,".csv")),row.names=FALSE)
}
own_score <- function(path,table) save_table(table,paste0(path,"_R_forecasts"),TRUE)
scores <- function(y,m,w=rep(1,length(y))) {
    e <- m-y
    c(MAE=weighted.mean(abs(e),w), RMSE=sqrt(weighted.mean(e^2,w)),
      bias=weighted.mean(e,w))
}
# Validate agreement on every key separately for actuals and each forecast.
compare <- function(label,reference,replay,keys,fields,tol=1e-6) {
    stopifnot(!anyNA(reference[,keys]),!anyNA(replay[,keys]),
              !anyDuplicated(reference[,keys]),!anyDuplicated(replay[,keys]))
    j <- merge(reference[,c(keys,fields)],replay[,c(keys,fields)],by=keys,all=TRUE)
    stopifnot(nrow(j)==nrow(reference),nrow(j)==nrow(replay),!anyNA(j))
    out <- do.call(rbind,lapply(fields,function(k) {
        d <- abs(j[[paste0(k,'.x')]]-j[[paste0(k,'.y')]])
        data.frame(stream=label,field=k,n=length(d),max_abs=max(d),
                   mean_abs=mean(d),tolerance=tol,beyond=sum(d>tol))
    }))
    save_table(out,paste0(label,'_agreement'))
    print(out[,c('field','n','max_abs','beyond')],row.names=FALSE,digits=5)
    stopifnot(all(out$beyond==0))
    invisible(out)
}
