#!/bin/bash
# Complete canonical masked + unmasked gate for a rendered model.
set -euo pipefail
cd "$(dirname "$0")"
tag=$1
src=$2
export J6_SCORE_GLB="$src"
p=audit/proof/$tag
if [[ ! -s "$p/head_front_blink.png" ]]; then
 ./render.sh "$src" ../opus_j5/audit/head_shots.json "$p" >"tmp/head_$tag.log" 2>&1
fi
./score.sh "$tag"
mask=audit/id_$tag
./render.sh "$src" ../opus_j5/audit/head_shots.json "$mask" audit/id_look.json >"tmp/id_$tag.log" 2>&1
mkdir -p "${mask}_bare" "${p}_masked"
for f in audit/id_bare/head_*.png; do ln -f "$f" "${mask}_bare/${f##*/}"; done
for f in "$p"/head_*.png; do ln -f "$f" "${p}_masked/${f##*/}"; done
./score.sh "${tag}_masked" "$mask"
