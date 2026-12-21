#!/usr/bin/env bash
set -euo pipefail

SAMPLE=${1:?usage: run_velocyto.sh SAMPLE}
VELOCYTO=$HOME/multiome/envs/velocyto/bin/velocyto
GTF=$HOME/multiome/reference/Gallus_gallus.bGalGal1.mat.broiler.GRCg7b.110.gtf
ARC_OUTS=$HOME/multiome/results/cellranger-arc/$SAMPLE/outs
OUT_DIR=$HOME/multiome/results/velocyto
SORT_THREADS=16
SORT_MEM_MB=2048

mkdir -p "$OUT_DIR"
"$VELOCYTO" run \
  -b "$ARC_OUTS/filtered_feature_bc_matrix/barcodes.tsv.gz" \
  -o "$OUT_DIR" \
  -e "$SAMPLE" \
  -@ "$SORT_THREADS" \
  --samtools-memory "$SORT_MEM_MB" \
  -t uint32 \
  "$ARC_OUTS/gex_possorted_bam.bam" \
  "$GTF"
