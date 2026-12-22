#!/usr/bin/env bash
set -euo pipefail

SAMPLE=${1:?usage: run_topics.sh SAMPLE}
PYCISTOPIC=$HOME/multiome/envs/scenicplus/bin/pycistopic
MALLET=$HOME/multiome/tools/Mallet-202108/bin/mallet
TOPICS_DIR=$HOME/multiome/results/topics
THREADS=31
MEMORY_GB=192

mkdir -p "$TOPICS_DIR/mallet_tmp"
"$PYCISTOPIC" topic_modeling mallet \
  --input "$TOPICS_DIR/${SAMPLE}_cistopic_obj.pkl" \
  --output "$TOPICS_DIR/${SAMPLE}_models.pkl" \
  --topics 2 5 10 15 20 25 30 35 40 45 50 \
  --parallel "$THREADS" \
  --iterations 500 \
  --alpha 50 \
  --alpha_by_topic True \
  --eta 0.1 \
  --eta_by_topic False \
  --seed 555 \
  --temp_dir "$TOPICS_DIR/mallet_tmp" \
  --memory "$MEMORY_GB" \
  --mallet_path "$MALLET"
