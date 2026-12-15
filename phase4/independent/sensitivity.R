# Post-primary-lock auxiliary check. No added significance tests or selection.
source("independent/design.R")
require_sha("analysis/SENSITIVITY_LOCK.md","478736db03eb522acd8fc1e11a98f55ec8ac276d4a941b6c061ecfa1d3581fe9")
check <- function(tag) {
  d <- select_rows(windows[[tag]])$X
  s <- d[,1:2]
  p <- d[,3:4]
  T0 <- scale(s+p,scale=FALSE)
  # Solve for the minimum Euclidean norm centered perturbation to A.
  # Column-major order: (all e_2, all e_4), dA/de = (T4, -T2)/(n-1).
  dof <- nrow(d)-1
  g <- c(T0[,2], -T0[,1])/dof
  a <- asymmetry(d)
  e <- matrix(a*g/sum(g*g),ncol=2)
  challenge <- asymmetry(cbind(s-e,p+e))
  norm <- sqrt(sum(e*e)/dof)
  D <- sqrt(dof*sum(g*g))
  stopifnot(max(abs(colMeans(e)))<1e-12,abs(challenge)<1e-11,
            abs(norm*D-abs(a))<1e-11,max(abs((s-e)+(p+e)-(s+p)))<1e-12)
  data.frame(panel=tag,n=nrow(d),A=a,combined_SD_bp=D,tipping_error_RMS_bp=norm,
             challenge_A=challenge,bound_010=D*.10,bound_025=D*.25,
             bound_050=D*.5,bound_100=D)
}
out <- do.call(rbind,lapply(c("primary","holdout"),check))
write.csv(out,"independent/sensitivity.csv",row.names=FALSE)
print(out)
