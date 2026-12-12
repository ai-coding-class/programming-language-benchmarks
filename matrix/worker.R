# R bitwise operators reserve INT_MIN for NA. XOR two 16-bit halves.
args <- commandArgs(TRUE)
kernel <- function(n,s) {
  lo <- s %% 65536
  hi <- s %/% 65536
  x <- y <- 0
  for (i in seq_len(n)-1) {
    a <- bitwXor((32*lo) %% 65536 + hi %/% 2048, i %% 65536) + 31161
    b <- bitwXor((32*hi) %% 65536 + lo %/% 2048, i %/% 65536) + 40503 + a %/% 65536
    lo <- a %% 65536
    hi <- b %% 65536
    x <- bitwXor(x, lo)
    y <- bitwXor(y, hi)
  }
  y*65536 + x
}
report <- function(bytes) {
  p <- as.integer(bytes)
  t <- numeric(128)
  if (!length(p)) return(t)
  for (i in seq(1,length(p),11)) {
    a <- p[i]-48
    b <- p[i+1]-48
    k <- 1+2*(10*a+b)
    sign <- p[i+3]
    if (a<0 || a>9 || b<0 || b>9 || k>127 || p[i+2]!=9 || p[i+10]!=10 ||
        (sign!=43 && sign!=45)) stop("bad row")
    v <- 0
    for (j in 4:9) {
      d <- p[i+j]-48
      if (d<0 || d>9) stop("bad digit")
      v <- 10*v+d
    }
    t[k] <- t[k]+1
    t[k+1] <- t[k+1]+if (sign==45) -v else v
  }
  t
}
vectorReport <- function(bytes) {
  if (!length(bytes)) return(numeric(128))
  p <- matrix(as.integer(bytes),nrow=11)
  digits <- p[c(1,2,5:10),,drop=FALSE]-48
  k <- 1+10*digits[1,]+digits[2,]
  stopifnot(all(digits>=0 & digits<=9), all(k<=64), all(p[3,]==9),
            all(p[11,]==10), all(p[4,] %in% c(43,45)))
  cents <- colSums(digits[3:8,,drop=FALSE]*10^(5:0))*ifelse(p[4,]==45,-1,1)
  totals <- numeric(64)
  groups <- rowsum(matrix(cents,ncol=1),k)
  totals[as.integer(rownames(groups))] <- groups[,1]
  as.vector(rbind(tabulate(k,64),totals))
}
isloop <- args[1]=="loop"
if (isloop) {
  n <- as.numeric(args[2])
  seed <- as.numeric(args[3])
} else {
  data <- readBin(args[2],"raw",n=file.size(args[2]))
  stopifnot(length(data)%%11==0)
}
if (Sys.getenv("VECTOR_R")=="1") report <- vectorReport
for (i in seq_len(as.numeric(tail(args,1)))) {
  start <- proc.time()[3]
  value <- if (isloop) kernel(n,seed) else report(data)
  elapsed <- proc.time()[3]-start
  cat(sprintf("%.0f",c(elapsed*1e9,value)), "\n")
}
