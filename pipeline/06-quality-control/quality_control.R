library(Seurat)
library(Signac)
library(GenomicRanges)
library(GenomeInfoDb)
library(ggplot2)
library(patchwork)

project_dir <- file.path(Sys.getenv("HOME"), "multiome")
sample <- "sample1"
rna_source <- "cellranger"
gtf_path <- file.path(project_dir, "reference", "Gallus_gallus.bGalGal1.mat.broiler.GRCg7b.110.gtf")
arc_outs <- file.path(project_dir, "results", "cellranger-arc", sample, "outs")
qc_dir <- file.path(project_dir, "results", "qc")
dir.create(qc_dir, recursive = TRUE, showWarnings = FALSE)

arc <- Read10X_h5(file.path(arc_outs, "filtered_feature_bc_matrix.h5"))
rna_counts <- arc$`Gene Expression`
if (rna_source == "cellbender") {
  cellbender <- Read10X_h5(file.path(project_dir, "results", "cellbender", sample, "output_filtered_seurat.h5"))
  rna_counts <- cellbender$`Gene Expression`[, intersect(colnames(rna_counts), colnames(cellbender$`Gene Expression`))]
}
dim(rna_counts)

soup <- read.delim(file.path(project_dir, "results", "souporcell", sample, "clusters.tsv"))
rownames(soup) <- soup$barcode
table(soup$status)
cells <- intersect(colnames(rna_counts), soup$barcode[soup$status == "singlet"])
length(cells)

obj <- CreateSeuratObject(counts = rna_counts[, cells], project = sample, min.cells = 5)
obj$individual <- paste0("cluster", soup[colnames(obj), "assignment"])
table(obj$individual)

gtf <- rtracklayer::import(gtf_path)
mt_ids <- unique(gtf$gene_id[gtf$type == "gene" & as.character(seqnames(gtf)) == "MT"])
gene_ids <- rownames(Read10X_h5(file.path(arc_outs, "filtered_feature_bc_matrix.h5"), use.names = FALSE)$`Gene Expression`)
names(gene_ids) <- rownames(arc$`Gene Expression`)
mt_genes <- intersect(names(gene_ids)[gene_ids %in% mt_ids], rownames(obj[["RNA"]]))
mt_genes
obj[["percent.mt"]] <- PercentageFeatureSet(obj, features = mt_genes, assay = "RNA")

rb_genes <- grep("^RP[SL]", rownames(obj[["RNA"]]), value = TRUE)
rb_genes <- rb_genes[!grepl("^RPS6K", rb_genes)]
blood_genes <- intersect(c("HBA1", "HBAD", "HBZ", "HBBA", "HBE1", "HBE"), rownames(obj[["RNA"]]))
blood_genes
obj[["percent.rb"]] <- PercentageFeatureSet(obj, features = rb_genes, assay = "RNA")
obj[["percent.blood"]] <- PercentageFeatureSet(obj, features = blood_genes, assay = "RNA")

rna_features <- c("nCount_RNA", "nFeature_RNA", "percent.mt", "percent.rb", "percent.blood")
rna_violins_before <- VlnPlot(obj, features = rna_features, ncol = 5, pt.size = 0)
ggsave(file.path(qc_dir, paste0(sample, "_rna_violins.png")), rna_violins_before, width = 20, height = 5)
round(sapply(obj[[c("nCount_RNA", "nFeature_RNA", "percent.mt")]], quantile, probs = c(0.01, 0.05, 0.5, 0.95, 0.99)), 2)

ggsave(file.path(qc_dir, paste0(sample, "_mt_density.png")),
  ggplot(obj[[]], aes(x = percent.mt)) +
    geom_density(fill = "steelblue", alpha = 0.4) +
    geom_vline(xintercept = c(5, 10, 15, 20), linetype = "dashed", colour = "red"),
  width = 7, height = 4)

ggsave(file.path(qc_dir, paste0(sample, "_feature_scatter.png")),
  FeatureScatter(obj, feature1 = "nCount_RNA", feature2 = "percent.mt") +
    FeatureScatter(obj, feature1 = "nCount_RNA", feature2 = "nFeature_RNA") +
    FeatureScatter(obj, feature1 = "nCount_RNA", feature2 = "percent.blood") +
    FeatureScatter(obj, feature1 = "nCount_RNA", feature2 = "percent.rb"),
  width = 21, height = 5)

ggsave(file.path(qc_dir, paste0(sample, "_rna_scatter.png")),
  ggplot(obj[[]], aes(x = nCount_RNA, y = nFeature_RNA, colour = percent.mt)) +
    geom_point(size = 0.4) + scale_x_log10() + scale_y_log10() + scale_colour_viridis_c(),
  width = 6, height = 5)

ggsave(file.path(qc_dir, paste0(sample, "_rna_violins_by_individual.png")), VlnPlot(obj, features = rna_features, ncol = 5, pt.size = 0, group.by = "individual"), width = 20, height = 5)

min_rna_counts <- quantile(obj$nCount_RNA, 0.01)
max_rna_counts <- 20000
min_genes <- quantile(obj$nFeature_RNA, 0.01)
max_genes <- 6000
max_percent_mt <- 20

rna_data <- obj[[]]
rna_data$kept <- with(rna_data,
  nCount_RNA > min_rna_counts & nCount_RNA < max_rna_counts &
    nFeature_RNA > min_genes & nFeature_RNA < max_genes &
    percent.mt < max_percent_mt)
with(rna_data, c(
  rna_counts = sum(!(nCount_RNA > min_rna_counts & nCount_RNA < max_rna_counts)),
  genes = sum(!(nFeature_RNA > min_genes & nFeature_RNA < max_genes)),
  percent_mt = sum(!(percent.mt < max_percent_mt)),
  kept = sum(kept)
))

rna_thresholds <- data.frame(
  metric = c("nCount_RNA", "nCount_RNA", "nFeature_RNA", "nFeature_RNA", "percent.mt"),
  value = c(min_rna_counts, max_rna_counts, min_genes, max_genes, max_percent_mt)
)
rna_values <- data.frame(
  metric = rep(c("nCount_RNA", "nFeature_RNA", "percent.mt"), each = nrow(rna_data)),
  value = unlist(rna_data[c("nCount_RNA", "nFeature_RNA", "percent.mt")], use.names = FALSE)
)
ggsave(file.path(qc_dir, paste0(sample, "_rna_thresholds.png")),
  ggplot(rna_values, aes(x = value)) +
    geom_histogram(bins = 100) +
    geom_vline(data = rna_thresholds, aes(xintercept = value), colour = "red", linetype = "dashed") +
    facet_wrap(~ metric, scales = "free", ncol = 3),
  width = 12, height = 4)

cells_start <- ncol(obj)
obj <- subset(obj, cells = rownames(rna_data)[rna_data$kept])
cells_after_rna <- ncol(obj)
c(before = cells_start, after = cells_after_rna)
ggsave(file.path(qc_dir, paste0(sample, "_rna_violins_before_after.png")),
  rna_violins_before / VlnPlot(obj, features = rna_features, ncol = 5, pt.size = 0),
  width = 20, height = 9)

obj <- NormalizeData(obj)
obj <- FindVariableFeatures(obj, nfeatures = 2000)
obj <- ScaleData(obj)
obj <- RunPCA(obj, npcs = 100, verbose = FALSE)
ggsave(file.path(qc_dir, paste0(sample, "_elbow.png")), ElbowPlot(obj, ndims = 100), width = 7, height = 5)

ggsave(file.path(qc_dir, paste0(sample, "_pca.png")),
  DimPlot(obj, reduction = "pca", group.by = "individual") +
    (FeaturePlot(obj, reduction = "pca", features = c("nCount_RNA", "percent.mt", "percent.rb", "percent.blood"), ncol = 4) & scale_colour_viridis_c()),
  width = 30, height = 6)
ggsave(file.path(qc_dir, paste0(sample, "_pca_loadings.png")), VizDimLoadings(obj, dims = 1:4, reduction = "pca", ncol = 4), width = 16, height = 6)
round(cor(Embeddings(obj, reduction = "pca")[, 1:10], obj$nCount_RNA), 2)

obj <- FindNeighbors(obj, dims = 1:50)
obj <- FindClusters(obj, resolution = 1.5)
obj <- RunUMAP(obj, dims = 1:50, reduction.name = "umap_qc")
ggsave(file.path(qc_dir, paste0(sample, "_qc_umap.png")),
  DimPlot(obj, reduction = "umap_qc", label = TRUE) +
    (FeaturePlot(obj, reduction = "umap_qc", features = c("percent.mt", "percent.rb", "percent.blood"), order = TRUE, ncol = 3) & scale_colour_viridis_c()),
  width = 24, height = 6)
ggsave(file.path(qc_dir, paste0(sample, "_qc_by_cluster.png")), VlnPlot(obj, features = c("percent.mt", "percent.rb", "percent.blood", "nCount_RNA"), pt.size = 0, ncol = 1), width = 12, height = 12)

qc_by_cluster <- aggregate(cbind(percent.mt, percent.rb, percent.blood, nCount_RNA) ~ seurat_clusters, data = obj[[]], FUN = mean)
qc_by_cluster$cells <- as.vector(table(obj$seurat_clusters)[as.character(qc_by_cluster$seurat_clusters)])
qc_by_cluster[order(-qc_by_cluster$percent.blood), ]

junk_clusters <- c()
if (length(junk_clusters) > 0) obj <- subset(obj, idents = junk_clusters, invert = TRUE)
cells_after_junk <- ncol(obj)
cells_after_junk
ggsave(file.path(qc_dir, paste0(sample, "_qc_by_cluster_after.png")), VlnPlot(obj, features = c("percent.mt", "percent.rb", "percent.blood"), pt.size = 0, ncol = 1), width = 12, height = 10)

edb <- ensembldb::EnsDb(ensembldb::ensDbFromGtf(gtf_path, path = qc_dir))
annotation <- GetGRangesFromEnsDb(ensdb = edb, standard.chromosomes = FALSE)
genome(annotation) <- "GRCg7b"
sizes <- read.delim(file.path(project_dir, "reference", "chrom_sizes.tsv"), header = FALSE, col.names = c("name", "length"))
seq_info <- Seqinfo(seqnames = sizes$name, seqlengths = sizes$length, genome = "GRCg7b")

obj[["ATAC"]] <- CreateChromatinAssay(
  counts = arc$Peaks[, colnames(obj)],
  sep = c(":", "-"),
  genome = seq_info,
  fragments = file.path(arc_outs, "atac_fragments.tsv.gz"),
  min.cells = 5,
  annotation = annotation
)
obj

DefaultAssay(obj) <- "ATAC"
obj <- NucleosomeSignal(obj)
obj <- TSSEnrichment(obj, fast = FALSE)

atac_features <- c("nCount_ATAC", "nFeature_ATAC", "TSS.enrichment", "nucleosome_signal")
atac_violins_before <- VlnPlot(obj, features = atac_features, ncol = 4, pt.size = 0, group.by = "orig.ident")
ggsave(file.path(qc_dir, paste0(sample, "_atac_violins.png")), atac_violins_before, width = 16, height = 5)
ggsave(file.path(qc_dir, paste0(sample, "_atac_density.png")), DensityScatter(obj, x = "nCount_ATAC", y = "TSS.enrichment", log_x = TRUE, quantiles = TRUE), width = 6, height = 5)
ggsave(file.path(qc_dir, paste0(sample, "_fragment_lengths.png")), FragmentHistogram(obj, region = "1-1-2000000"), width = 6, height = 4)
round(sapply(obj[[c("nCount_ATAC", "TSS.enrichment", "nucleosome_signal")]], quantile, probs = c(0.01, 0.05, 0.5, 0.95, 0.99), na.rm = TRUE), 2)

obj$tss_half <- ifelse(obj$TSS.enrichment > median(obj$TSS.enrichment), "upper half", "lower half")
ggsave(file.path(qc_dir, paste0(sample, "_tss_profile.png")), TSSPlot(obj, group.by = "tss_half"), width = 8, height = 4)

ggsave(file.path(qc_dir, paste0(sample, "_atac_violins_by_individual.png")), VlnPlot(obj, features = atac_features, ncol = 4, pt.size = 0, group.by = "individual"), width = 16, height = 5)

min_atac_counts <- 800
max_atac_counts <- 40000
max_nucleosome_signal <- 1
min_tss_enrichment <- 1.5

atac_data <- obj[[]]
atac_data$kept <- with(atac_data,
  nCount_ATAC > min_atac_counts & nCount_ATAC < max_atac_counts &
    nucleosome_signal < max_nucleosome_signal &
    TSS.enrichment > min_tss_enrichment)
atac_data$kept[is.na(atac_data$kept)] <- FALSE
with(atac_data, c(
  atac_counts = sum(!(nCount_ATAC > min_atac_counts & nCount_ATAC < max_atac_counts)),
  nucleosome_signal = sum(!(nucleosome_signal < max_nucleosome_signal), na.rm = TRUE),
  tss_enrichment = sum(!(TSS.enrichment > min_tss_enrichment), na.rm = TRUE),
  kept = sum(kept)
))

atac_thresholds <- data.frame(
  metric = c("nCount_ATAC", "nCount_ATAC", "TSS.enrichment", "nucleosome_signal"),
  value = c(min_atac_counts, max_atac_counts, min_tss_enrichment, max_nucleosome_signal)
)
atac_values <- data.frame(
  metric = rep(c("nCount_ATAC", "TSS.enrichment", "nucleosome_signal"), each = nrow(atac_data)),
  value = unlist(atac_data[c("nCount_ATAC", "TSS.enrichment", "nucleosome_signal")], use.names = FALSE)
)
ggsave(file.path(qc_dir, paste0(sample, "_atac_thresholds.png")),
  ggplot(atac_values, aes(x = value)) +
    geom_histogram(bins = 100) +
    geom_vline(data = atac_thresholds, aes(xintercept = value), colour = "red", linetype = "dashed") +
    facet_wrap(~ metric, scales = "free", ncol = 3),
  width = 12, height = 4)

ggsave(file.path(qc_dir, paste0(sample, "_rna_vs_atac.png")),
  ggplot(atac_data, aes(x = nCount_RNA, y = nCount_ATAC, colour = kept)) +
    geom_point(size = 0.4) + scale_x_log10() + scale_y_log10(),
  width = 6, height = 5)

obj <- subset(obj, cells = rownames(atac_data)[atac_data$kept])
ggsave(file.path(qc_dir, paste0(sample, "_atac_violins_before_after.png")),
  atac_violins_before / VlnPlot(obj, features = atac_features, ncol = 4, pt.size = 0, group.by = "orig.ident"),
  width = 16, height = 9)
c(start = cells_start, after_rna = cells_after_rna, after_junk = cells_after_junk, after_chromatin = ncol(obj))

saveRDS(obj, file.path(qc_dir, paste0(sample, "_qc.rds")))
