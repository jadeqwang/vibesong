#!/bin/bash
# Bun g: renders, blind packs, sheet, pixel/eye/jacket audits and canonical scores. GPU via render.sh / score_render.sh (gpu_yield).
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
base=build/oj_core_j1c_bun3d_g.glb
aj=build/oj_core_j1c_bun3d_g_aj6.glb
look=../../jade_r15/tmp/opus_j5/audit/aj_look.json
./render.sh "$base" out/shots.json renders/g out/look_b.json
./render.sh "$aj" out/shots.json renders/g_aj6 out/look_b.json
./render.sh "$base" out/tagshots.json renders/id_g out/taglook.json
./render.sh "$base" out/canon.json proof/g "$look"
./render.sh "$aj" out/canon.json proof/g_aj6 "$look"
"$PY" measure.py renders/g out/hair_g.npz out/pens_g.json > renders/g/measure.log
"$PY" blind_pack.py
"$PY" publish_sheet.py
"$PY" pixel_proof_g.py g f
"$PY" pixel_proof_g.py g_aj6 f_aj6
"$PY" eye_check_g.py g f
"$PY" jacket_check.py
"$PY" jacket_masks.py
for tag in g g_masked g_aj6 g_aj6_masked; do
    if [[ $tag == *aj6* ]]; then model=$aj; else model=$base; fi
    ./score_render.sh "$tag" "$model"
done
