#!/bin/bash
set -eu
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 LPIPS_DEVICE=cpu PYTHONDONTWRITEBYTECODE=1
for r in "${@:2}"; do
 nice -n 10 .venv/bin/python tools/region.py "$1" "$r" > "log/${1}_region_${r}.log" 2>&1
done
