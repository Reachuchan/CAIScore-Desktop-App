# CAIScore B03.1. Parameters only, no dependency on a saved workspace.
b03_load <- function(folder) {
  z <- readRDS(file.path(folder,"b03.rds"))
  stopifnot(identical(z$version,"B03.1"),length(z$targets)==18,
            identical(as.numeric(z$days),365*(1:5)),length(z$s0)==5,
            abs(z$beta["Age"]-0.0178183652)<1e-8,
            max(abs(z$points-c(99.824314352646,38.296221997188)))<1e-7)
  z
}
b03_clinical <- function(age,stage) {
  if (length(age)!=1L || !is.finite(suppressWarnings(as.numeric(as.character(age)))) ||
      as.numeric(as.character(age))<=0 || as.numeric(as.character(age))>120)
    stop("Enter age in years (0 < age <= 120).")
  if (length(stage)!=1L || !stage %in% c("Stage I","Stage II","Stage III","Stage IV"))
    stop("Select Stage I, II, III or IV.")
}
b03_group <- function(score,points) {
  c("Low","Medium","High")[1L+(score>2.3)+(points>100)]
}
b03_result <- function(z,id,score,age,stage) {
  if (!length(score) || length(id)!=length(score) || !all(is.finite(score)) ||
      any(score<0 | score>5)) stop("Invalid CAIScore.")
  age <- as.numeric(as.character(age))
  stage <- as.character(stage)
  if (any(!c(length(age),length(stage)) %in% c(1L,length(score)))) stop("Clinical data length mismatch.")
  if (any(!is.finite(age)|age<=0|age>120) || !all(stage %in% paste("Stage",c("I","II","III","IV"))))
    stop("Invalid age or stage.")
  stage_beta <- c("Stage I"=0,setNames(unname(z$beta[paste0("Stage=Stage ",c("II","III","IV"))]),paste("Stage",c("II","III","IV"))))
  lp <- as.numeric(score*z$beta[["CAIScore"]]+age*z$beta[["Age"]]+unname(stage_beta[stage])-z$center)
  pts <- z$points[1]+z$points[2]*lp
  os <- outer(exp(lp),z$s0,function(r,s) s^r)
  if (!all(is.finite(os)) || any(os<0 | os>1)) stop("Invalid survival predictions.")
  out <- data.frame(SampleID=as.character(id),CAIScore=as.numeric(score),Age=age,Stage=stage,
                    Total_Points=round(pts,2),Potential_Immune_Escape_Stratum=b03_group(score,pts),
                    stringsAsFactors=FALSE,row.names=NULL)
  for(k in 1:5) out[[paste0("OS_",k,"_Year")]] <- round(os[,k],3)
  out
}
b03_read <- function(path) {
  a <- read.delim(path,header=TRUE,check.names=FALSE,row.names=NULL,stringsAsFactors=FALSE,
                  colClasses="character",quote="",comment.char="",fill=FALSE,fileEncoding="UTF-8-BOM")
  if(ncol(a)<2L || !nrow(a)) stop("Use tab-separated gene and expression columns.")
  g <- trimws(a[[1L]])
  ids <- trimws(names(a)[-1L])
  if(anyNA(g)||any(!nzchar(g))||any(!nzchar(ids))||anyDuplicated(ids))
    stop("Check gene names and unique sample names.")
  if(any(grepl("^[=+@-]|[[:cntrl:]]",ids))) stop("Invalid sample name.")
  v <- matrix(as.numeric(as.matrix(a[,-1L,drop=FALSE])),nrow=nrow(a),dimnames=list(g,ids))
  if(!all(is.finite(v))) stop("Expression values must be finite numbers.")
  if(anyDuplicated(g)) v <- rowsum(v,g,reorder=FALSE)
  v
}
b03_predict <- function(folder,path,age,stage) {
  b03_clinical(age,stage)
  params <- b03_load(folder)
  mat <- b03_read(path)
  ref <- readRDS(file.path(folder,"reference_matrix.rds"))
  common <- intersect(rownames(ref),rownames(mat))
  if(length(common)<1000L) stop("Fewer than 1000 shared genes. Check gene symbols.")
  if(length(intersect(common,params$targets))<2L) stop("Too few matching target genes.")
  ids <- colnames(mat)
  keys <- sprintf("B03Input%06d",seq_len(ncol(mat)))
  colnames(mat) <- keys
  combined <- cbind(ref[common,,drop=FALSE],mat[common,,drop=FALSE])
  rm(ref)
  if(requireNamespace("BiocParallel",quietly=TRUE))
    BiocParallel::register(BiocParallel::SerialParam())
  set.seed(123)
  scores <- CAIScore::CAIScore(expr=combined,geneset=params$targets,scaling="minmax",
            summary_method="sum",auc_nCores=1,kcdf_type="Gaussian",AMS_nbin=10)
  if(!all(keys %in% rownames(scores))) stop("Could not identify the input samples.")
  b03_result(params,ids,scores[keys,"CAIScore"],age,stage)
}

