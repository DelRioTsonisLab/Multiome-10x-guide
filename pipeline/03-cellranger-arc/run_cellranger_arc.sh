#!/usr/bin/env bash
set -euo pipefail

SAMPLE=${1:?usage: run_cellranger_arc.sh SAMPLE}
CELLRANGER_ARC=$HOME/multiome/tools/cellranger-arc-2.1.0/cellranger-arc
REFERENCE=$HOME/multiome/reference/GRCg7b
LIBRARIES=$HOME/multiome/libraries/$SAMPLE.csv
RESULTS_DIR=$HOME/multiome/results/cellranger-arc
CORES=60
MEM_GB=128

ulimit -n 65535
mkdir -p "$RESULTS_DIR"
cd "$RESULTS_DIR"
"$CELLRANGER_ARC" count \
  --id="$SAMPLE" \
  --reference="$REFERENCE" \
  --libraries="$LIBRARIES" \
  --localcores="$CORES" \
  --localmem="$MEM_GB" \
  --create-bam=true
