from pathlib import Path

import pandas as pd
from pycisTopic.iterative_peak_calling import get_consensus_peaks
from pycisTopic.pseudobulk_peak_calling import export_pseudobulk, peak_calling

project_dir = Path.home() / "multiome"
sample = "sample1"
n_cpu = 16
topics_dir = project_dir / "results" / "topics"
fragments = project_dir / "results" / "cellranger-arc" / sample / "outs" / "atac_fragments.tsv.gz"
(topics_dir / "tmp").mkdir(parents=True, exist_ok=True)
(topics_dir / "macs").mkdir(parents=True, exist_ok=True)

cell_metadata = pd.read_csv(project_dir / "results" / "handoff" / f"{sample}_cell_metadata.csv")
chromsizes = pd.read_csv(project_dir / "reference" / "chrom_sizes.tsv", sep="\t", header=None,
                         names=["Chromosome", "End"], dtype={"Chromosome": str})
chromsizes.insert(1, "Start", 0)

bw_paths, bed_paths = export_pseudobulk(
    input_data=cell_metadata,
    variable="celltype",
    chromsizes=chromsizes,
    bed_path=str(topics_dir / "pseudobulk_bed_files"),
    bigwig_path=str(topics_dir / "pseudobulk_bw_files"),
    path_to_fragments={sample: str(fragments)},
    sample_id_col="sample_id",
    n_cpu=n_cpu,
    normalize_bigwig=True,
    temp_dir=str(topics_dir / "tmp"),
)

narrow_peaks = peak_calling(
    macs_path="macs2",
    bed_paths=bed_paths,
    outdir=str(topics_dir / "macs"),
    genome_size=str(chromsizes["End"].sum()),
    n_cpu=n_cpu,
    input_format="BEDPE",
    shift=73,
    ext_size=146,
    keep_dup="all",
    q_value=0.05,
    nolambda=True,
)
for celltype, peaks in narrow_peaks.items():
    print(celltype, len(peaks), "peaks")

consensus = get_consensus_peaks(
    narrow_peaks_dict={celltype: peaks for celltype, peaks in narrow_peaks.items() if len(peaks) > 0},
    peak_half_width=250,
    chromsizes=chromsizes,
)
consensus.to_bed(path=str(topics_dir / f"{sample}_consensus_regions.bed"), keep=True,
                 compression="infer", chain=False)
print(len(consensus), "consensus regions")
