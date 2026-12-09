#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
base=build/oj_core_j1c_bun3d_j.glb
aj=build/oj_core_j1c_bun3d_j_aj7.glb
look=../../jade_r15/tmp/opus_j5/audit/aj_look.json
./render.sh "$base" out/shots.json renders/j out/look_b.json
./render.sh "$aj" out/shots.json renders/j_aj7 out/look_b.json
./render.sh "$base" out/tagshots.json renders/id_j out/taglook.json
./render.sh "$base" out/canon.json proof/j "$look"
./render.sh "$aj" out/canon.json proof/j_aj7 "$look"
"$PY" pixels_j.py
for tag in j j_masked j_aj7 j_aj7_masked; do
  if [[ $tag == *aj7* ]]; then model=$aj; else model=$base; fi
  ./score_render.sh "$tag" "$model"
done
