#!/usr/bin/env bash
set -euo pipefail

SAMPLE=${1:?usage: make_motif_db.sh SAMPLE}
CTX_SCRIPTS=$HOME/multiome/tools/create_cisTarget_databases
ENV_BIN=$HOME/multiome/envs/scenicplus/bin
GENOME_FASTA=$HOME/multiome/reference/GRCg7b/fasta/genome.fa
CHROM_SIZES=$HOME/multiome/reference/chrom_sizes.tsv
CONSENSUS_BED=$HOME/multiome/results/topics/${SAMPLE}_consensus_regions.bed
MOTIFS=$HOME/multiome/reference/motifs/v10nr_clust_public/singletons
OUT_DIR=$HOME/multiome/results/motifs
BG_PADDING=10000
THREADS=32

export PATH="$ENV_BIN:$PATH"
mkdir -p "$OUT_DIR"
cd "$OUT_DIR"
"$CTX_SCRIPTS/create_fasta_with_padded_bg_from_bed.sh" \
  "$GENOME_FASTA" \
  "$CHROM_SIZES" \
  "$CONSENSUS_BED" \
  "${SAMPLE}_regions_padded.fa" \
  "$BG_PADDING" \
  yes
ls "$MOTIFS" > motifs.txt
"$CTX_SCRIPTS/create_cistarget_motif_databases.py" \
  -f "${SAMPLE}_regions_padded.fa" \
  -M "$MOTIFS" \
  -m motifs.txt \
  -o "$OUT_DIR/$SAMPLE" \
  --bgpadding "$BG_PADDING" \
  -t "$THREADS"
