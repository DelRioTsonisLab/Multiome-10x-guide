from pathlib import Path

import pandas as pd

snakemake_dir = Path.home() / "multiome" / "results" / "scenicplus" / "Snakemake"
for file_name in ("eRegulon_direct.tsv", "eRegulons_extended.tsv"):
    eregulons = pd.read_table(snakemake_dir / file_name)
    summary = eregulons.groupby("eRegulon_name").agg(genes=("Gene", "nunique"),
                                                     regions=("Region", "nunique"))
    print(file_name, ":", len(summary), "eRegulons from", eregulons["TF"].nunique(), "factors")
    print(summary.sort_values("genes", ascending=False).to_string(), "\n")
