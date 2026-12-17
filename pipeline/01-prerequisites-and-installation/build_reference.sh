#!/usr/bin/env bash
set -euo pipefail

CELLRANGER_ARC=$HOME/multiome/tools/cellranger-arc-2.1.0/cellranger-arc
REF_DIR=$HOME/multiome/reference
CONFIG=$REF_DIR/reference.config
THREADS=32
MEM_GB=64

ulimit -n 32768
cd "$REF_DIR"
"$CELLRANGER_ARC" mkref --config="$CONFIG" --nthreads="$THREADS" --memgb="$MEM_GB"
