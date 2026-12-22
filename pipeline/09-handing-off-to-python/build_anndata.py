from pathlib import Path

import pandas as pd
import scanpy as sc

project_dir = Path.home() / "multiome"
sample = "sample1"
handoff_dir = project_dir / "results" / "handoff"
arc_outs = project_dir / "results" / "cellranger-arc" / sample / "outs"
cell_metadata = pd.read_csv(handoff_dir / f"{sample}_cell_metadata.csv", index_col="barcode")
adata = sc.read_10x_h5(arc_outs / "filtered_feature_bc_matrix.h5")
adata.var_names_make_unique()
adata

adata = adata[cell_metadata.index].copy()
adata.obs = cell_metadata.loc[adata.obs_names]
adata.obsm["X_umap"] = adata.obs[["umap_1", "umap_2"]].to_numpy()
adata

adata.raw = adata.copy()
sc.pp.normalize_total(adata, target_sum=1e4)
sc.pp.log1p(adata)
print(adata.raw.X.max(), adata.X.max())
print(adata.obs["celltype"].value_counts())

fig = sc.pl.umap(adata, color="celltype", return_fig=True)
fig.savefig(handoff_dir / f"{sample}_umap_python.png", dpi=150, bbox_inches="tight")
adata.write(handoff_dir / f"{sample}_rna.h5ad")
