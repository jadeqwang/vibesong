#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
tag=$1; base=${2:-am49}
./render.sh "$tag" scored
./render.sh "$tag" scored_id
"$GATE" env CUDA_VISIBLE_DEVICES='' "$PY" ../astra_max2/am_score.py "$tag"
for mode in raw masked; do
  s=$("$PY" ../collab_clothes/audit/xmc_cells.py audit/canonical/"$tag"/"$mode".json)
  echo "$mode $s"
  [[ "$s" == 'CELLS 39/39 []' ]]
done
"$PY" ../fable_max6/headgate.py "$tag" "$base"
