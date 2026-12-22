#!/usr/bin/env bash
set -euo pipefail

ENV_BIN=$HOME/multiome/envs/scenicplus/bin
SNAKEMAKE_DIR=$HOME/multiome/results/scenicplus/Snakemake
CORES=95

export PATH="$ENV_BIN:$PATH"
cd "$SNAKEMAKE_DIR"
snakemake --cores "$CORES" "$@"
