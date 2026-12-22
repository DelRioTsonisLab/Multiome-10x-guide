import pickle
from pathlib import Path

import pandas as pd
from pycisTopic.cistopic_class import create_cistopic_object_from_fragments

project_dir = Path.home() / "multiome"
sample = "sample1"
handoff_dir = project_dir / "results" / "handoff"
topics_dir = project_dir / "results" / "topics"
fragments = project_dir / "results" / "cellranger-arc" / sample / "outs" / "atac_fragments.tsv.gz"

barcodes = (handoff_dir / f"{sample}_barcodes.txt").read_text().split()
cistopic_obj = create_cistopic_object_from_fragments(
    path_to_fragments=str(fragments),
    path_to_regions=str(topics_dir / f"{sample}_consensus_regions.bed"),
    valid_bc=barcodes,
    project=sample,
)
cell_metadata = pd.read_csv(handoff_dir / f"{sample}_cell_metadata.csv", index_col="barcode")
cistopic_obj.add_cell_data(cell_metadata)
print(cistopic_obj)
print(cistopic_obj.cell_data["celltype"].value_counts())

with open(topics_dir / f"{sample}_cistopic_obj.pkl", "wb") as fh:
    pickle.dump(cistopic_obj, fh)
