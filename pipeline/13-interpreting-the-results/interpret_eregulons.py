from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import anndata
import matplotlib.pyplot as plt
import mudata
import pandas as pd
import scanpy as sc
from scenicplus.plotting.dotplot import heatmap_dotplot
from scenicplus.preprocessing.filtering import apply_std_filtering_to_eRegulons
from scenicplus.RSS import plot_rss, regulon_specificity_scores

project_dir = Path.home() / "multiome"
scenic_dir = project_dir / "results" / "scenicplus"
plot_dir = scenic_dir / "plots"
plot_dir.mkdir(exist_ok=True)
group = "scRNA_counts:celltype"

scplus_mdata = mudata.read(str(scenic_dir / "Snakemake" / "scplusmdata.h5mu"))
print(scplus_mdata)

apply_std_filtering_to_eRegulons(scplus_mdata)
kept = scplus_mdata.uns["e_regulon_metadata_filtered"]
all_names = pd.concat([scplus_mdata.uns["direct_e_regulon_metadata"],
                       scplus_mdata.uns["extended_e_regulon_metadata"]])["eRegulon_name"]
print(all_names.nunique(), "eRegulons,", kept["eRegulon_name"].nunique(), "kept")
print(kept.drop_duplicates("eRegulon_name")["eRegulon_name"].str.split("_").str[-1].value_counts())

gene_auc = anndata.concat([scplus_mdata["direct_gene_based_AUC"],
                           scplus_mdata["extended_gene_based_AUC"]], axis=1)
gene_auc.obs = scplus_mdata.obs.loc[gene_auc.obs_names]
sc.pp.neighbors(gene_auc, use_rep="X")
sc.tl.umap(gene_auc)
fig = sc.pl.umap(gene_auc, color=group, return_fig=True)
fig.savefig(plot_dir / "eregulon_umap_celltype.png", dpi=150, bbox_inches="tight")
plt.close(fig)

rss = regulon_specificity_scores(scplus_mudata=scplus_mdata, variable=group,
                                 modalities=["direct_gene_based_AUC", "extended_gene_based_AUC"],
                                 selected_regulons=sorted(kept["Gene_signature_name"].unique()))
rss.to_csv(plot_dir / "eregulon_rss.csv")
plot_rss(data_matrix=rss, top_n=10, num_columns=2, save=str(plot_dir / "eregulon_rss.png"))
plt.close("all")

top = sorted({name for celltype in rss.index for name in rss.loc[celltype].nlargest(3).index})
fig = sc.pl.umap(gene_auc, color=top, ncols=3, return_fig=True)
fig.savefig(plot_dir / "eregulon_umap_top.png", dpi=150, bbox_inches="tight")
plt.close(fig)

for flavour in ("direct", "extended"):
    names = sorted(kept.loc[kept["is_extended"] == (flavour == "extended"), "eRegulon_name"].unique())
    if not names:
        continue
    plot = heatmap_dotplot(
        scplus_mudata=scplus_mdata,
        color_modality=f"{flavour}_gene_based_AUC",
        size_modality=f"{flavour}_region_based_AUC",
        group_variable=group,
        eRegulon_metadata_key=f"{flavour}_e_regulon_metadata",
        color_feature_key="Gene_signature_name",
        size_feature_key="Region_signature_name",
        feature_name_key="eRegulon_name",
        sort_data_by=f"{flavour}_gene_based_AUC",
        subset_feature_names=names,
        orientation="horizontal",
        figsize=(max(8, 0.3 * len(names) + 4), 5),
    )
    plot.save(str(plot_dir / f"eregulon_dotplot_{flavour}.png"), dpi=200, limitsize=False,
              verbose=False)

summary = kept.groupby("Gene_signature_name").agg(eRegulon=("eRegulon_name", "first"),
                                                  genes=("Gene", "nunique"),
                                                  regions=("Region", "nunique"))
summary["cell_type"] = rss.idxmax()[summary.index]
summary["rss"] = rss.max()[summary.index].round(3)
summary = summary.sort_values("rss", ascending=False)
summary.to_csv(plot_dir / "eregulon_summary.csv", index=False)
print(summary.head(20).to_string(index=False))

eregulon = summary["eRegulon"].iloc[0]
links = kept[kept["eRegulon_name"] == eregulon].sort_values("triplet_rank")
links.to_csv(plot_dir / f"{eregulon.replace('/', '')}_links.csv", index=False)
print(links[["Region", "Gene", "importance_R2G", "rho_R2G", "importance_TF2G", "rho_TF2G",
             "triplet_rank"]].head(15).to_string(index=False))
