library(Seurat)
library(Signac)
library(ggplot2)
library(patchwork)
library(clustree)

project_dir <- file.path(Sys.getenv("HOME"), "multiome")
sample <- "sample1"
annotation_dir <- file.path(project_dir, "results", "annotation")
dir.create(annotation_dir, recursive = TRUE, showWarnings = FALSE)
obj <- readRDS(file.path(project_dir, "results", "qc", paste0(sample, "_qc.rds")))
obj

DefaultAssay(obj) <- "RNA"
obj <- NormalizeData(obj)
s_genes <- c(cc.genes$s.genes, "CENPU")
g2m_genes <- c(cc.genes$g2m.genes, "UBE2U", "CCNB1")
obj <- CellCycleScoring(obj, s.features = s_genes, g2m.features = g2m_genes)
table(obj$Phase)

obj <- SCTransform(obj, vars.to.regress = "percent.mt", verbose = FALSE)
obj <- RunPCA(obj, reduction.name = "pca_sct", reduction.key = "pcaSCT_", npcs = 100, verbose = FALSE)
ggsave(file.path(annotation_dir, paste0(sample, "_elbow_rna.png")), ElbowPlot(obj, ndims = 100, reduction = "pca_sct"), width = 7, height = 5)

DefaultAssay(obj) <- "ATAC"
obj <- RunTFIDF(obj)
obj <- FindTopFeatures(obj)
obj <- RunSVD(obj)
ggsave(file.path(annotation_dir, paste0(sample, "_depth_cor.png")), DepthCor(obj, n = 50), width = 12, height = 5)
ggsave(file.path(annotation_dir, paste0(sample, "_elbow_atac.png")), ElbowPlot(obj, ndims = 50, reduction = "lsi"), width = 12, height = 5)

obj <- FindMultiModalNeighbors(
  obj,
  reduction.list = list("pca_sct", "lsi"),
  dims.list = list(1:50, 2:50),
  modality.weight.name = c("RNA.weight", "ATAC.weight")
)
obj <- RunUMAP(obj, nn.name = "weighted.nn", reduction.name = "umap_wnn", reduction.key = "wnnUMAP_")
obj <- RunUMAP(obj, reduction = "pca_sct", dims = 1:50, reduction.name = "umap_rna", reduction.key = "rnaUMAP_")
obj <- RunUMAP(obj, reduction = "lsi", dims = 2:50, reduction.name = "umap_atac", reduction.key = "atacUMAP_")

obj <- FindClusters(obj, graph.name = "wsnn", algorithm = 4, resolution = c(0.8, 1, 1.2, 1.5, 2), verbose = FALSE)
res_cols <- grep("^wsnn_res\\.", colnames(obj[[]]), value = TRUE)
ggsave(file.path(annotation_dir, paste0(sample, "_resolutions.png")),
  wrap_plots(lapply(res_cols, function(col) DimPlot(obj, reduction = "umap_wnn", group.by = col, label = TRUE) + NoLegend() + ggtitle(col))),
  width = 18, height = 12)
ggsave(file.path(annotation_dir, paste0(sample, "_clustree.png")), clustree(obj, prefix = "wsnn_res."), width = 10, height = 12)

cluster_col <- "wsnn_res.1.5"
Idents(obj) <- cluster_col
obj$seurat_clusters <- Idents(obj)
table(Idents(obj))

ggsave(file.path(annotation_dir, paste0(sample, "_umaps.png")),
  DimPlot(obj, reduction = "umap_rna", label = TRUE) + NoLegend() + ggtitle("RNA") +
    DimPlot(obj, reduction = "umap_atac", label = TRUE) + NoLegend() + ggtitle("Chromatin") +
    DimPlot(obj, reduction = "umap_wnn", label = TRUE) + NoLegend() + ggtitle("WNN"),
  width = 18, height = 6)
ggsave(file.path(annotation_dir, paste0(sample, "_modality_weights.png")),
  (FeaturePlot(obj, reduction = "umap_wnn", features = c("RNA.weight", "ATAC.weight")) & scale_colour_viridis_c()) /
    VlnPlot(obj, features = "RNA.weight", pt.size = 0) + NoLegend(),
  width = 14, height = 10)
ggsave(file.path(annotation_dir, paste0(sample, "_umap_metadata.png")),
  DimPlot(obj, reduction = "umap_wnn", group.by = "individual", shuffle = TRUE) +
    DimPlot(obj, reduction = "umap_wnn", group.by = "Phase", shuffle = TRUE) +
    (FeaturePlot(obj, reduction = "umap_wnn", features = c("nCount_RNA", "percent.mt")) & scale_colour_viridis_c()),
  width = 24, height = 6)
table(Idents(obj), obj$individual)

DefaultAssay(obj) <- "RNA"
markers <- FindAllMarkers(obj, only.pos = TRUE)
write.csv(markers, file.path(annotation_dir, paste0(sample, "_cluster_markers.csv")), row.names = FALSE)
markers <- markers[order(markers$cluster, -markers$avg_log2FC), ]
top_markers <- do.call(rbind, lapply(split(markers, markers$cluster), head, n = 5))
top_markers[, c("cluster", "gene", "avg_log2FC", "pct.1", "pct.2")]
obj <- ScaleData(obj, features = unique(top_markers$gene))
ggsave(file.path(annotation_dir, paste0(sample, "_marker_heatmap.png")), DoHeatmap(obj, features = unique(top_markers$gene)) + NoLegend(), width = 14, height = 12)

marker_sets <- list(
  RPE = c("TYR", "PMEL", "MITF"),
  Lens = c("BFSP1", "MAFA", "MYPN"),
  Diencephalon = c("RFX4", "RGMA", "SOX21"),
  OS = c("PAX2", "ERBB4", "VAX1"),
  Cornea = c("PDGFA", "KRT14", "COL17A1"),
  Mesenchymal = c("TWIST1", "ALX4", "FOXC2"),
  PCs = c("ALDH1A1", "TBX5", "NEUROG2"),
  nRPC = c("RBP4", "SLC17A6", "POU6F2"),
  CM = c("MECOM", "ZIC1", "SEMA3E"),
  Endothelial = c("VWF", "CDH5", "TIE1"),
  Blood = c("HBA1", "HBBA", "HBZ")
)
marker_sets <- lapply(marker_sets, intersect, rownames(obj[["RNA"]]))
marker_sets
ggsave(file.path(annotation_dir, paste0(sample, "_marker_dotplot.png")), DotPlot(obj, assay = "RNA", features = marker_sets) + RotatedAxis(), width = 22, height = 8)

for (set_name in names(marker_sets)) {
  if (length(marker_sets[[set_name]]) < 2) next
  obj <- AddModuleScore(obj, features = list(marker_sets[[set_name]]), name = paste0("score_", set_name, "_"), assay = "RNA", seed = 1)
}
score_cols <- grep("^score_", colnames(obj[[]]), value = TRUE)
ggsave(file.path(annotation_dir, paste0(sample, "_marker_scores.png")),
  FeaturePlot(obj, reduction = "umap_wnn", features = score_cols, order = TRUE, min.cutoff = "q05", max.cutoff = "q95", ncol = 4),
  width = 20, height = 15)

for (set_name in names(marker_sets)) {
  genes <- marker_sets[[set_name]]
  if (length(genes) == 0) next
  ggsave(file.path(annotation_dir, paste0(sample, "_markers_umap_", set_name, ".png")),
    FeaturePlot(obj, reduction = "umap_wnn", features = genes, order = TRUE, ncol = length(genes)),
    width = 6 * length(genes), height = 5)
}

ggsave(file.path(annotation_dir, paste0(sample, "_markers_violins.png")),
  VlnPlot(obj, features = unique(unlist(marker_sets, use.names = FALSE)), stack = TRUE, flip = TRUE, fill.by = "ident") + NoLegend(),
  width = 14, height = 22)

DefaultAssay(obj) <- "ATAC"
obj[["GeneActivity"]] <- CreateAssayObject(counts = GeneActivity(obj))
obj <- NormalizeData(obj, assay = "GeneActivity", normalization.method = "LogNormalize", scale.factor = median(obj$nCount_GeneActivity))
activity_sets <- lapply(marker_sets, intersect, rownames(obj[["GeneActivity"]]))
ggsave(file.path(annotation_dir, paste0(sample, "_marker_dotplot_activity.png")), DotPlot(obj, assay = "GeneActivity", features = activity_sets) + RotatedAxis(), width = 22, height = 8)

for (set_name in names(marker_sets)) {
  gene <- marker_sets[[set_name]][1]
  if (is.na(gene)) next
  tryCatch(
    ggsave(file.path(annotation_dir, paste0(sample, "_coverage_", gene, ".png")),
      CoveragePlot(obj, region = gene, features = gene, expression.assay = "RNA", extend.upstream = 10000, extend.downstream = 10000),
      width = 10, height = 8),
    error = function(e) message("Skipped ", gene, ": ", conditionMessage(e))
  )
}

score_means <- aggregate(obj[[score_cols]], by = list(cluster = Idents(obj)), FUN = mean)
score_means$best <- sub("^score_(.*)_1$", "\\1", score_cols[apply(score_means[, score_cols], 1, which.max)])
write.csv(score_means, file.path(annotation_dir, paste0(sample, "_cluster_scores.csv")), row.names = FALSE)
score_means[, c("cluster", "best")]

cell_types <- setNames(rep("unassigned", nlevels(Idents(obj))), levels(Idents(obj)))
cell_types[c("0", "4")] <- "RPE"
cell_types[c("1")] <- "Lens"
cell_types
obj$celltype <- unname(cell_types[as.character(Idents(obj))])
table(obj$celltype)

ggsave(file.path(annotation_dir, paste0(sample, "_celltypes.png")),
  DimPlot(obj, reduction = "umap_wnn", group.by = "celltype", label = TRUE, repel = TRUE) +
    DimPlot(obj, reduction = "umap_wnn", label = TRUE) + NoLegend(),
  width = 16, height = 7)
ggsave(file.path(annotation_dir, paste0(sample, "_celltype_dotplot.png")), DotPlot(obj, assay = "RNA", features = marker_sets, group.by = "celltype") + RotatedAxis(), width = 22, height = 7)

saveRDS(obj, file.path(annotation_dir, paste0(sample, "_annotated.rds")))
