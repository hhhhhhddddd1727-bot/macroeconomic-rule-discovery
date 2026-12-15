# Convex Huber regression with a fixed *absolute* breakpoint, not
# normalized by an estimated residual standard deviation.
huber <- function(form, data, threshold, wt=rep(1,nrow(data))) {
    stopifnot(all(is.finite(wt)),all(wt>0),length(wt)==nrow(data))
    frame <- model.frame(form,data,na.action=na.fail)
    X <- model.matrix(form,frame); y <- model.response(frame)
    fit <- lm.wfit(X,y,wt,singular.ok=FALSE)
    for(k in seq_len(5000L)) {
        last <- fit
        rw <- threshold/pmax(threshold,abs(fit$residuals))
        fit <- lm.wfit(X,y,wt*rw,singular.ok=FALSE)
        if(max(abs(fit$fitted.values-last$fitted.values)) < 1e-11) break
    }
    score <- crossprod(X,wt*pmax(-threshold,pmin(threshold,fit$residuals)))
    g <- max(abs(score))/sum(wt)
    stopifnot(k<5000L,g < 1e-8,all(is.finite(fit$coefficients)))
    list(beta=fit$coefficients,it=k,max_abs_gradient=g,
         predict=function(new) as.numeric(model.matrix(form,new)%*%fit$coefficients))
}
