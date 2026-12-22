import pickle
import shutil
import subprocess
from pathlib import Path

import anndata
import pandas as pd
from ruamel.yaml import YAML

project_dir = Path.home() / "multiome"
sample = "sample1"
n_cpu = 95
reference_dir = project_dir / "reference"
results_dir = project_dir / "results"
out_dir = results_dir / "scenicplus"
config_file = out_dir / "Snakemake" / "config" / "config.yaml"

if not config_file.exists():
    subprocess.run(["scenicplus", "init_snakemake", "--out_dir", str(out_dir)], check=True)
(out_dir / "tmp").mkdir(exist_ok=True)

chromsizes_file = out_dir / "chromsizes.tsv"
annotation_file = out_dir / "genome_annotation.tsv"
if not chromsizes_file.exists():
    chromsizes = pd.read_table(reference_dir / "chrom_sizes.tsv", header=None,
                               names=["Chromosome", "End"], dtype={"Chromosome": str})
    chromsizes.insert(1, "Start", 0)
    chromsizes.to_csv(chromsizes_file, sep="\t", index=False)
if not annotation_file.exists():
    shutil.copy(reference_dir / "genome_annotation.tsv", annotation_file)

cistopic_file = results_dir / "topics" / f"{sample}_cistopic_obj.pkl"
rna_file = results_dir / "handoff" / f"{sample}_rna.h5ad"
with open(cistopic_file, "rb") as fh:
    cistopic_cells = set(pickle.load(fh).cell_names)
rna_cells = anndata.read_h5ad(rna_file, backed="r").obs_names
matched = sum(f"{barcode}___{sample}" in cistopic_cells for barcode in rna_cells)
print(matched, "of", len(rna_cells), "RNA cells are in the cisTopic object")

motifs_dir = results_dir / "motifs"
yaml = YAML()
config = yaml.load(config_file)
config["input_data"]["cisTopic_obj_fname"] = str(cistopic_file)
config["input_data"]["GEX_anndata_fname"] = str(rna_file)
config["input_data"]["region_set_folder"] = str(results_dir / "topics" / "region_sets")
config["input_data"]["ctx_db_fname"] = str(motifs_dir / f"{sample}.regions_vs_motifs.rankings.feather")
config["input_data"]["dem_db_fname"] = str(motifs_dir / f"{sample}.regions_vs_motifs.scores.feather")
config["input_data"]["path_to_motif_annotations"] = str(
    reference_dir / "motifs" / "v10nr_clust_public" / "snapshots"
    / "motifs-v10-nr.hgnc-m0.00001-o0.0.tbl")
config["output_data"]["genome_annotation"] = str(annotation_file)
config["output_data"]["chromsizes"] = str(chromsizes_file)
config["params_general"]["temp_dir"] = str(out_dir / "tmp")
config["params_general"]["n_cpu"] = n_cpu
config["params_data_preparation"]["bc_transform_func"] = f"\"lambda x: x + '___{sample}'\""
yaml.dump(config, config_file)
print("Workflow ready in", config_file.parent.parent)
