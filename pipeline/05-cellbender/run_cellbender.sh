#!/usr/bin/env bash
set -euo pipefail

SAMPLE=${1:?usage: run_cellbender.sh SAMPLE EXPECTED_CELLS}
EXPECTED_CELLS=${2:?usage: run_cellbender.sh SAMPLE EXPECTED_CELLS}
CELLBENDER_ENV=$HOME/multiome/envs/cellbender
RAW_H5=$HOME/multiome/results/cellranger-arc/$SAMPLE/outs/raw_feature_bc_matrix.h5
OUT_DIR=$HOME/multiome/results/cellbender/$SAMPLE

mkdir -p "$OUT_DIR"
cd "$OUT_DIR"
"$CELLBENDER_ENV/bin/cellbender" remove-background \
  --input "$RAW_H5" \
  --output output.h5 \
  --cuda \
  --expected-cells "$EXPECTED_CELLS" \
  --posterior-batch-size 512
"$CELLBENDER_ENV/bin/ptrepack" --complevel 5 output_filtered.h5:/matrix output_filtered_seurat.h5:/matrix
