args <- commandArgs(trailingOnly=TRUE)
if(length(args)!=5L) stop("Expected app folder, expression TSV, age in years, stage and output CSV.")
decode_path <- function(path) {
  if (!startsWith(path, "utf8hex:")) return(path)
  hex <- substring(path, 9L)
  if (!grepl("^([0-9a-fA-F]{2})+$", hex)) stop("Invalid encoded path.")
  i <- seq.int(1L, nchar(hex), 2L)
  value <- rawToChar(as.raw(strtoi(substring(hex, i, i+1L), base=16L)))
  Encoding(value) <- "UTF-8"
  value
}
args[2] <- decode_path(args[2])
args[5] <- decode_path(args[5])
folder <- file.path(normalizePath(args[1],winslash="/",mustWork=TRUE),"caiscore_source")
.libPaths(c(folder,.libPaths()))
source(file.path(folder,"b03.R"),encoding="UTF-8")
out <- b03_predict(folder,args[2],args[3],args[4])
write.csv(out,args[5],row.names=FALSE,fileEncoding="UTF-8")
cat("OK B03.1\n")
