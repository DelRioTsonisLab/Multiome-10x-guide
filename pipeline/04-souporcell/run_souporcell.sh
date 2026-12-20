#!/usr/bin/env bash
set -euo pipefail

SAMPLE=${1:?usage: run_souporcell.sh SAMPLE K}
K=${2:?usage: run_souporcell.sh SAMPLE K}
SOUPORCELL_SIF=$HOME/multiome/tools/souporcell_release.sif
FASTA=$HOME/multiome/reference/GRCg7b/fasta/genome.fa
ARC_OUTS=$HOME/multiome/results/cellranger-arc/$SAMPLE/outs
OUT_DIR=$HOME/multiome/results/souporcell/$SAMPLE
THREADS=8

mkdir -p "$OUT_DIR"
gunzip -c "$ARC_OUTS/filtered_feature_bc_matrix/barcodes.tsv.gz" > "$OUT_DIR/barcodes.tsv"
cd "$OUT_DIR"
singularity exec "$SOUPORCELL_SIF" souporcell_pipeline.py \
  -i "$ARC_OUTS/gex_possorted_bam.bam" \
  -b "$OUT_DIR/barcodes.tsv" \
  -f "$FASTA" \
  -t "$THREADS" \
  -o "$OUT_DIR" \
  -k "$K"
