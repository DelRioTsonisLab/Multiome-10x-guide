library(Seurat)

project_dir <- file.path(Sys.getenv("HOME"), "multiome")
sample <- "sample1"
handoff_dir <- file.path(project_dir, "results", "handoff")
dir.create(handoff_dir, recursive = TRUE, showWarnings = FALSE)
obj <- readRDS(file.path(project_dir, "results", "annotation", paste0(sample, "_annotated.rds")))
obj

umap <- Embeddings(obj, reduction = "umap_wnn")
cell_metadata <- data.frame(
  barcode = colnames(obj),
  sample_id = sample,
  celltype = gsub("[^A-Za-z0-9_.-]", "_", obj$celltype),
  cluster = as.character(obj$seurat_clusters),
  individual = obj$individual,
  umap_1 = umap[, 1],
  umap_2 = umap[, 2]
)
head(cell_metadata)
table(cell_metadata$celltype)

write.csv(cell_metadata, file.path(handoff_dir, paste0(sample, "_cell_metadata.csv")), row.names = FALSE)
writeLines(cell_metadata$barcode, file.path(handoff_dir, paste0(sample, "_barcodes.txt")))
