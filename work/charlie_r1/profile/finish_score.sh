#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
tag=$1
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
for mode in neutral expr; do
 a=()
 if [[ $mode == expr ]]; then a=(build/"${tag}_expr_shots.json"); fi
 nice -n 10 .venv/bin/python profile/cpu_score.py run15.py "$tag" "${a[@]}" > profile/"${tag}_${mode}_final.log" 2>&1
done
