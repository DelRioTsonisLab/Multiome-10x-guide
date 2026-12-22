library(Seurat)
library(Signac)
library(ggplot2)
library(patchwork)

project_dir <- file.path(Sys.getenv("HOME"), "multiome")
sample <- "sample1"
side_dir <- file.path(project_dir, "results", "side-analyses")
dir.create(side_dir, recursive = TRUE, showWarnings = FALSE)
genome <- Rsamtools::FaFile(file.path(project_dir, "reference", "GRCg7b", "fasta", "genome.fa"))
obj <- readRDS(file.path(project_dir, "results", "annotation", paste0(sample, "_annotated.rds")))
obj <- subset(obj, cells = colnames(obj)[obj$celltype != "unassigned"])
Idents(obj) <- "celltype"
table(Idents(obj), obj$individual)

DefaultAssay(obj) <- "ATAC"
chrom_sizes <- read.delim(file.path(project_dir, "reference", "chrom_sizes.tsv"), header = FALSE)
peaks <- CallPeaks(
  obj,
  group.by = "celltype",
  effective.genome.size = sum(chrom_sizes$V2),
  additional.args = "-q 0.05"
)
peaks
summary(GenomicRanges::width(peaks))

peak_counts <- FeatureMatrix(fragments = Fragments(obj[["ATAC"]]), features = peaks, cells = colnames(obj))
obj[["peaks"]] <- CreateChromatinAssay(
  counts = peak_counts,
  genome = seqinfo(obj[["ATAC"]]),
  fragments = Fragments(obj[["ATAC"]]),
  annotation = Annotation(obj[["ATAC"]])
)
obj <- RunTFIDF(obj, assay = "peaks")
obj

DefaultAssay(obj) <- "RNA"
celltype_markers <- FindAllMarkers(obj, only.pos = TRUE, min.pct = 0.1, logfc.threshold = 0.1)
celltype_markers <- celltype_markers[celltype_markers$p_val_adj < 0.05, ]
write.csv(celltype_markers, file.path(side_dir, paste0(sample, "_celltype_markers.csv")), row.names = FALSE)
table(celltype_markers$cluster)

library(DESeq2)
compare <- c("RPE", "Lens")
meta <- obj[[]][obj$celltype %in% compare, ]
pb_group <- factor(paste(meta$individual, meta$celltype, sep = "|"))
pb_counts <- LayerData(obj, assay = "RNA", layer = "counts")[, rownames(meta)] %*% t(Matrix::fac2sparse(pb_group))
pb_info <- data.frame(
  row.names = levels(pb_group),
  individual = factor(sub("\\|.*", "", levels(pb_group))),
  celltype = factor(sub(".*\\|", "", levels(pb_group)), levels = rev(compare)),
  n_cells = as.vector(table(pb_group))
)
pb_info

keep_samples <- pb_info$n_cells >= 20
pb_counts <- as.matrix(pb_counts[, keep_samples])
pb_info <- droplevels(pb_info[keep_samples, ])
keep_genes <- rowSums(pb_counts >= 10) >= 3
dds <- DESeqDataSetFromMatrix(countData = pb_counts[keep_genes, ], colData = pb_info, design = ~ individual + celltype)
dds <- DESeq(dds)
res <- results(dds, contrast = c("celltype", compare[1], compare[2]), alpha = 0.05)
summary(res)
de <- as.data.frame(lfcShrink(dds, contrast = c("celltype", compare[1], compare[2]), res = res, type = "ashr"))
de$gene <- rownames(de)
de$significant <- !is.na(de$padj) & de$padj < 0.05 & abs(de$log2FoldChange) >= 0.5
de <- de[order(de$padj), ]
write.csv(de, file.path(side_dir, paste0(sample, "_pseudobulk_deseq2.csv")), row.names = FALSE)
head(de[de$significant, c("gene", "baseMean", "log2FoldChange", "padj")], 20)

ggsave(file.path(side_dir, paste0(sample, "_pseudobulk_volcano.png")),
  ggplot(de, aes(x = log2FoldChange, y = -log10(padj), colour = significant)) +
    geom_point(size = 0.6) +
    scale_colour_manual(values = c(`FALSE` = "grey70", `TRUE` = "firebrick")) +
    ggrepel::geom_text_repel(data = head(de[de$significant, ], 20), aes(label = gene), colour = "black", size = 3) +
    labs(x = paste("log2 fold change,", compare[1], "vs", compare[2]), y = "-log10 adjusted p-value"),
  width = 8, height = 7)

vsd <- vst(dds, blind = FALSE)
pca_before <- plotPCA(vsd, intgroup = c("celltype", "individual")) + ggtitle("Pseudobulk samples")
assay(vsd) <- limma::removeBatchEffect(assay(vsd), batch = vsd$individual, design = model.matrix(~ celltype, data = as.data.frame(colData(vsd))))
pca_after <- plotPCA(vsd, intgroup = c("celltype", "individual")) + ggtitle("Differences between individuals removed")
ggsave(file.path(side_dir, paste0(sample, "_pseudobulk_pca.png")), pca_before + pca_after, width = 14, height = 5)

library(edgeR)
design <- model.matrix(~ individual + celltype, data = pb_info)
y <- DGEList(counts = pb_counts)
y <- y[filterByExpr(y, design = design), , keep.lib.sizes = FALSE]
y <- calcNormFactors(y)
fit <- glmQLFit(y, design)
edger_de <- topTags(glmQLFTest(fit, coef = ncol(design)), n = Inf)$table
edger_de$gene <- rownames(edger_de)
write.csv(edger_de, file.path(side_dir, paste0(sample, "_pseudobulk_edger.csv")), row.names = FALSE)
edger_genes <- edger_de$gene[edger_de$FDR < 0.05 & abs(edger_de$logFC) >= 0.5]
c(deseq2 = sum(de$significant), edger = length(edger_genes), both = length(intersect(de$gene[de$significant], edger_genes)))

DefaultAssay(obj) <- "peaks"
dars <- FindAllMarkers(obj, test.use = "LR", latent.vars = "nCount_peaks", only.pos = TRUE, min.pct = 0.1, logfc.threshold = 0.1)
dars <- dars[dars$p_val_adj < 0.05, ]
closest <- ClosestFeature(obj, regions = dars$gene)
dars$closest_gene <- closest$gene_name[match(dars$gene, closest$query_region)]
dars$distance <- closest$distance[match(dars$gene, closest$query_region)]
write.csv(dars, file.path(side_dir, paste0(sample, "_celltype_dars.csv")), row.names = FALSE)
table(dars$cluster)
head(dars[, c("cluster", "gene", "avg_log2FC", "p_val_adj", "closest_gene", "distance")])

obj <- RegionStats(obj, genome = genome, assay = "peaks")
link_genes <- unique(unlist(lapply(split(celltype_markers, celltype_markers$cluster), function(d) head(d$gene[order(-d$avg_log2FC)], 20))))
length(link_genes)
obj <- LinkPeaks(
  obj,
  peak.assay = "peaks",
  expression.assay = "RNA",
  genes.use = link_genes,
  distance = 1e6,
  pvalue_cutoff = 0.01,
  score_cutoff = 0.05
)
links <- as.data.frame(Links(obj[["peaks"]]))
write.csv(links, file.path(side_dir, paste0(sample, "_peak_gene_links.csv")), row.names = FALSE)
nrow(links)
head(links[order(-links$score), c("gene", "peak", "score", "pvalue")])

top_gene <- names(sort(table(links$gene), decreasing = TRUE))[1]
top_gene
ggsave(file.path(side_dir, paste0(sample, "_links_", top_gene, ".png")),
  CoveragePlot(obj, region = top_gene, features = top_gene, assay = "peaks", expression.assay = "RNA", extend.upstream = 1e5, extend.downstream = 1e5),
  width = 12, height = 9)

library(JASPAR2024)
library(TFBSTools)
pfm <- getMatrixSet(db(JASPAR2024()), opts = list(collection = "CORE", tax_group = "vertebrates", all_versions = FALSE))
length(pfm)
DefaultAssay(obj) <- "ATAC"
obj <- AddMotifs(obj, genome = genome, pfm = pfm)
obj <- RunChromVAR(obj, genome = genome)

DefaultAssay(obj) <- "chromvar"
motif_activity <- FindAllMarkers(obj, only.pos = TRUE, mean.fxn = rowMeans, fc.name = "avg_diff", logfc.threshold = 0, min.pct = 0)
motif_activity <- motif_activity[motif_activity$p_val_adj < 0.05, ]
motif_activity$motif_name <- ConvertMotifID(obj, assay = "ATAC", id = motif_activity$gene)
write.csv(motif_activity, file.path(side_dir, paste0(sample, "_motif_activity.csv")), row.names = FALSE)
top_motifs <- unique(unlist(lapply(split(motif_activity, motif_activity$cluster), function(d) head(d$gene[order(-d$avg_diff)], 1))))
data.frame(motif = top_motifs, name = ConvertMotifID(obj, assay = "ATAC", id = top_motifs))
ggsave(file.path(side_dir, paste0(sample, "_motif_activity_umap.png")),
  FeaturePlot(obj, features = head(top_motifs, 6), reduction = "umap_wnn", min.cutoff = "q10", max.cutoff = "q90", ncol = 3),
  width = 15, height = 9)
ggsave(file.path(side_dir, paste0(sample, "_motif_logos.png")), MotifPlot(obj, motifs = head(top_motifs, 6), assay = "ATAC"), width = 12, height = 6)

lineage_types <- c("RPE")
traj <- subset(obj, cells = colnames(obj)[obj$celltype %in% lineage_types])
DefaultAssay(traj) <- "RNA"
traj$CC.Difference <- traj$S.Score - traj$G2M.Score
traj <- FindVariableFeatures(traj)
traj <- ScaleData(traj, vars.to.regress = "CC.Difference")
traj <- RunPCA(traj, npcs = 30)
traj <- RunUMAP(traj, dims = 1:20)
traj <- FindNeighbors(traj, dims = 1:20)
traj <- FindClusters(traj, resolution = 0.2)
ggsave(file.path(side_dir, paste0(sample, "_trajectory_clusters.png")),
  DimPlot(traj, label = TRUE) + DimPlot(traj, group.by = "Phase") + DimPlot(traj, group.by = "celltype"),
  width = 18, height = 5)

start_cluster <- "0"
n_cores <- 8

library(monocle3)
library(SeuratWrappers)
cds <- as.cell_data_set(traj)
cds <- estimate_size_factors(cds)
cds <- cluster_cells(cds, reduction_method = "UMAP")
cds <- learn_graph(cds, use_partition = TRUE, close_loop = FALSE)
start_cells <- colnames(traj)[Idents(traj) == start_cluster]
closest_vertex <- cds@principal_graph_aux[["UMAP"]]$pr_graph_cell_proj_closest_vertex
root_node <- igraph::V(principal_graph(cds)[["UMAP"]])$name[as.numeric(names(which.max(table(closest_vertex[start_cells, ]))))]
cds <- order_cells(cds, root_pr_nodes = root_node)
monocle3_pt <- pseudotime(cds)[colnames(traj)]
monocle3_pt[!is.finite(monocle3_pt)] <- NA
traj$monocle3_pseudotime <- monocle3_pt
ggsave(file.path(side_dir, paste0(sample, "_monocle3_pseudotime.png")),
  plot_cells(cds, color_cells_by = "pseudotime", cell_size = 1) + DimPlot(traj, label = TRUE),
  width = 12, height = 5)
graph_genes <- graph_test(cds, neighbor_graph = "principal_graph", cores = n_cores)
graph_genes <- graph_genes[!is.na(graph_genes$q_value) & graph_genes$q_value < 0.05, ]
graph_genes <- graph_genes[order(-graph_genes$morans_I), ]
write.csv(graph_genes, file.path(side_dir, paste0(sample, "_monocle3_genes.csv")))
head(graph_genes[, c("morans_I", "q_value")], 10)

library(slingshot)
library(tradeSeq)
sds <- slingshot(Embeddings(traj, "pca")[, 1:10], clusterLabels = as.character(Idents(traj)), start.clus = start_cluster)
slingLineages(sds)
slingshot_pt <- slingPseudotime(sds)
for (lineage in colnames(slingshot_pt)) traj[[paste0("slingshot_", lineage)]] <- slingshot_pt[, lineage]
ggsave(file.path(side_dir, paste0(sample, "_slingshot_pseudotime.png")),
  FeaturePlot(traj, features = paste0("slingshot_", colnames(slingshot_pt))) & scale_colour_viridis_c(na.value = "grey85"),
  width = 6 * ncol(slingshot_pt), height = 5)
c(monocle3_vs_slingshot = cor(monocle3_pt, slingshot_pt[, 1], method = "spearman", use = "complete.obs"))

counts <- LayerData(traj, assay = "RNA", layer = "counts")
trajectory_genes <- intersect(VariableFeatures(traj), rownames(counts)[Matrix::rowMeans(counts > 0) >= 0.05])
length(trajectory_genes)
set.seed(1)
sce <- fitGAM(counts = counts, sds = sds, genes = trajectory_genes, nknots = 6, parallel = TRUE, BPPARAM = BiocParallel::MulticoreParam(n_cores))
association <- associationTest(sce)
association$padj <- p.adjust(association$pvalue, method = "BH")
association <- association[order(association$padj, -association$waldStat), ]
write.csv(association, file.path(side_dir, paste0(sample, "_tradeseq_association.csv")))
start_end <- startVsEndTest(sce)
start_end$padj <- p.adjust(start_end$pvalue, method = "BH")
write.csv(start_end[order(start_end$padj), ], file.path(side_dir, paste0(sample, "_tradeseq_start_vs_end.csv")))
head(association[, c("waldStat", "meanLogFC", "padj")], 10)
ggsave(file.path(side_dir, paste0(sample, "_tradeseq_smoothers.png")),
  wrap_plots(lapply(head(rownames(association), 4), function(g) plotSmoothers(sce, counts, gene = g) + ggtitle(g))),
  width = 12, height = 8)

library(hdf5r)
loom <- H5File$new(file.path(project_dir, "results", "velocyto", paste0(sample, ".loom")), mode = "r")
loom_cells <- sub("x$", "-1", sub("^.*:", "", loom[["col_attrs/CellID"]][]))
loom_genes <- loom[["row_attrs/Accession"]][]
read_layer <- function(layer) {
  m <- Matrix::Matrix(t(loom[[paste0("layers/", layer)]][, ]), sparse = TRUE)
  dimnames(m) <- list(loom_genes, loom_cells)
  m[, colnames(obj)]
}
spliced <- read_layer("spliced")
unspliced <- read_layer("unspliced")
ambiguous <- read_layer("ambiguous")
loom$close_all()
dim(spliced)

arc_h5 <- file.path(project_dir, "results", "cellranger-arc", sample, "outs", "filtered_feature_bc_matrix.h5")
gene_names <- setNames(rownames(Read10X_h5(arc_h5)$`Gene Expression`), rownames(Read10X_h5(arc_h5, use.names = FALSE)$`Gene Expression`))
rownames(spliced) <- rownames(unspliced) <- rownames(ambiguous) <- unname(gene_names[loom_genes])

obj$unspliced_fraction <- Matrix::colSums(unspliced) / (Matrix::colSums(spliced) + Matrix::colSums(unspliced))
c(spearman_with_cellranger = cor(Matrix::colSums(spliced) + Matrix::colSums(unspliced) + Matrix::colSums(ambiguous), obj$nCount_RNA, method = "spearman"))
tapply(obj$unspliced_fraction, obj$celltype, median)
ggsave(file.path(side_dir, paste0(sample, "_unspliced_fraction.png")), VlnPlot(obj, features = "unspliced_fraction", pt.size = 0) + NoLegend(), width = 10, height = 5)

phase_genes <- intersect(unique(unlist(lapply(split(celltype_markers, celltype_markers$cluster), function(d) head(d$gene[order(-d$avg_log2FC)], 1)))), rownames(spliced))
phase_genes <- head(phase_genes, 6)
spliced_total <- Matrix::colSums(spliced)
unspliced_total <- Matrix::colSums(unspliced)
phase <- do.call(rbind, lapply(phase_genes, function(g) data.frame(
  gene = g,
  spliced = spliced[g, ] / spliced_total * 1e4,
  unspliced = unspliced[g, ] / unspliced_total * 1e4,
  celltype = obj$celltype
)))
ggsave(file.path(side_dir, paste0(sample, "_phase_portraits.png")),
  ggplot(phase, aes(x = spliced, y = unspliced, colour = celltype)) +
    geom_point(size = 0.4, alpha = 0.6) +
    facet_wrap(~ gene, scales = "free") +
    labs(x = "spliced, per 10,000 spliced", y = "unspliced, per 10,000 unspliced"),
  width = 14, height = 8)

library(CellChat)
obj$samples <- factor(obj$individual)
cellchat <- createCellChat(obj, group.by = "celltype", assay = "RNA")
cellchat@DB <- subsetDB(CellChatDB.human)
cellchat <- subsetData(cellchat)
cellchat <- identifyOverExpressedGenes(cellchat, min.cells = 10)
cellchat <- identifyOverExpressedInteractions(cellchat)
cellchat <- computeCommunProb(cellchat, type = "triMean")
cellchat <- filterCommunication(cellchat, min.cells = 10, min.samples = 2)
cellchat <- computeCommunProbPathway(cellchat)
cellchat <- aggregateNet(cellchat)
communication <- subsetCommunication(cellchat)
write.csv(communication, file.path(side_dir, paste0(sample, "_cellchat_interactions.csv")), row.names = FALSE)
nrow(communication)
head(communication[order(-communication$prob), c("source", "target", "ligand", "receptor", "pathway_name", "prob")], 10)

group_size <- as.numeric(table(cellchat@idents))
png(file.path(side_dir, paste0(sample, "_cellchat_circles.png")), width = 2400, height = 1200, res = 200)
par(mfrow = c(1, 2), xpd = TRUE)
netVisual_circle(cellchat@net$count, vertex.weight = group_size, weight.scale = TRUE, label.edge = FALSE, title.name = "Number of interactions")
netVisual_circle(cellchat@net$weight, vertex.weight = group_size, weight.scale = TRUE, label.edge = FALSE, title.name = "Interaction strength")
dev.off()
cellchat <- netAnalysis_computeCentrality(cellchat, slot.name = "netP")
png(file.path(side_dir, paste0(sample, "_cellchat_roles.png")), width = 3000, height = 1800, res = 200)
ComplexHeatmap::draw(netAnalysis_signalingRole_heatmap(cellchat, pattern = "outgoing") + netAnalysis_signalingRole_heatmap(cellchat, pattern = "incoming"))
dev.off()
saveRDS(cellchat, file.path(side_dir, paste0(sample, "_cellchat.rds")))

library(ComplexUpset)
marker_genes <- split(celltype_markers$gene, celltype_markers$cluster)
all_genes <- unique(unlist(marker_genes))
upset_data <- as.data.frame(lapply(marker_genes, function(g) all_genes %in% g), check.names = FALSE)
upset_data$chromatin <- ifelse(all_genes %in% dars$closest_gene, "DAR nearby", "no DAR nearby")
ggsave(file.path(side_dir, paste0(sample, "_marker_upset.png")),
  upset(upset_data, intersect = names(marker_genes), name = "cell types", min_size = 5, width_ratio = 0.2,
    base_annotations = list("Marker genes" = intersection_size(mapping = aes(fill = chromatin)))),
  width = 12, height = 7)

saveRDS(obj, file.path(side_dir, paste0(sample, "_side.rds")))
