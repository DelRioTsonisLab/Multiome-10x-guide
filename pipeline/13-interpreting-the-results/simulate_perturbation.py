import pickle
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mudata
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scenicplus.simulation import GBM_KWARGS, simulate_perturbation, train_gene_expression_models

project_dir = Path.home() / "multiome"
scenic_dir = project_dir / "results" / "scenicplus"
out_dir = scenic_dir / "perturbation"
out_dir.mkdir(exist_ok=True)
celltype_column = "celltype"
n_genes = 10000
n_iter = 5
threshold = 0.2
n_cpu = 60
summary = pd.read_csv(scenic_dir / "plots" / "eregulon_summary.csv")
factors = sorted(summary.groupby("cell_type")["TF"].first().unique())

scplus_mdata = mudata.read(str(scenic_dir / "Snakemake" / "scplusmdata.h5mu"))
df_exp = scplus_mdata["scRNA_counts"].to_df()
celltypes = scplus_mdata["scRNA_counts"].obs[celltype_column]
direct = scplus_mdata.uns["direct_e_regulon_metadata"]
extended = scplus_mdata.uns["extended_e_regulon_metadata"]
gene_to_tf = (pd.concat([direct[["Gene", "TF"]], extended[["Gene", "TF"]]]).drop_duplicates()
              .groupby("Gene")["TF"].apply(list).to_dict())
genes = direct.sort_values("triplet_rank")["Gene"].drop_duplicates().head(n_genes).tolist()

regressors_file = out_dir / f"regressors_{n_genes}.pkl"
if regressors_file.exists():
    with open(regressors_file, "rb") as fh:
        regressors = pickle.load(fh)
else:
    jobs = []
    for chunk in np.array_split(np.array(genes, dtype=object), n_cpu * 4):
        chunk = list(chunk)
        if not chunk:
            continue
        columns = sorted(set(chunk) | {tf for gene in chunk for tf in gene_to_tf[gene]})
        jobs.append(delayed(train_gene_expression_models)(
            df_EXP=df_exp[columns], gene_to_TF={gene: gene_to_tf[gene] for gene in chunk},
            genes=chunk, regressor_type="GBM", regressor_kwargs={**GBM_KWARGS, "random_state": 42}))
    regressors = {}
    for part in Parallel(n_jobs=n_cpu)(jobs):
        regressors.update(part)
    with open(regressors_file, "wb") as fh:
        pickle.dump(regressors, fh)
print(len(regressors), "gene models")

mean_before = df_exp.groupby(celltypes).mean()
for factor in factors:
    rounds = simulate_perturbation(df_EXP=df_exp, perturbation={factor: 0}, keep_intermediate=True,
                                   n_iter=n_iter, regressors=regressors)
    log2fc = {
        step: np.log2((matrix.groupby(celltypes).mean() + 1e-12) / (mean_before + 1e-12))
        .mask(mean_before == 0).drop(columns=factor)
        for step, matrix in rounds.items() if step > 0
    }
    last = log2fc[max(log2fc)]
    last.T.rename_axis(index="gene").to_csv(out_dir / f"{factor}_log2fc.csv")
    changed = last.stack().rename("log2FC").reset_index()
    changed.columns = ["cell_type", "gene", "log2FC"]
    changed = changed[changed["log2FC"].abs() > threshold].sort_values(["cell_type", "log2FC"])
    changed.to_csv(out_dir / f"{factor}_changed_genes.csv", index=False)
    print(factor, ":", len(changed), "changes beyond", threshold, "in",
          changed["cell_type"].nunique(), "cell types")

    panels = list(last.index)
    fig, axes = plt.subplots(1, len(panels), figsize=(4.5 * len(panels), 4), squeeze=False)
    for ax, celltype in zip(axes[0], panels):
        top = last.loc[celltype].abs().nlargest(10).index
        for gene in top:
            ax.plot([step - 1 for step in sorted(log2fc)],
                    [log2fc[step].loc[celltype, gene] for step in sorted(log2fc)],
                    marker="o", label=gene)
        ax.axhline(0, color="black", linewidth=1)
        ax.set_title(celltype)
        ax.set_xlabel("round of spreading (0 = knock-out only)")
        ax.set_ylabel("log2 fold change")
        ax.legend(fontsize=7)
    fig.suptitle(f"Simulated knock-out of {factor}", y=1.04)
    fig.savefig(out_dir / f"{factor}_rounds.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
