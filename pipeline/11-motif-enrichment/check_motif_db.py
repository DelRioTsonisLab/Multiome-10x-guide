from pathlib import Path

import anndata
import pandas as pd
import pyarrow as pa
import pyarrow.feather as feather

project_dir = Path.home() / "multiome"
sample = "sample1"
rankings = project_dir / "results" / "motifs" / f"{sample}.regions_vs_motifs.rankings.feather"
annotation_file = (project_dir / "reference" / "motifs" / "v10nr_clust_public" / "snapshots"
                   / "motifs-v10-nr.hgnc-m0.00001-o0.0.tbl")

db_regions = set(pa.ipc.open_file(pa.memory_map(str(rankings))).schema.names) - {"motifs"}
db_motifs = feather.read_table(rankings, columns=["motifs"]).column("motifs").to_pylist()
print(len(db_regions), "regions and", len(db_motifs), "motifs in the database")

missing = 0
for bed in sorted((project_dir / "results" / "topics" / "region_sets").glob("*/*.bed")):
    if bed.stat().st_size == 0:
        continue
    regions = pd.read_csv(bed, sep="\t", header=None, dtype={0: str})
    names = regions[0] + ":" + regions[1].astype(str) + "-" + regions[2].astype(str)
    missing += len(set(names) - db_regions)
print(missing, "regions of the region sets are missing from the database")

annotation = pd.read_table(annotation_file)
annotated = annotation[annotation["#motif_id"].isin(db_motifs)]
factors = set(annotated["gene_name"])
genes = set(anndata.read_h5ad(project_dir / "results" / "handoff" / f"{sample}_rna.h5ad",
                              backed="r").var_names)
print(annotated["#motif_id"].nunique(), "motifs are linked to", len(factors),
      "transcription factors;", len(factors & genes), "of them are genes in your RNA data")
