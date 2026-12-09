#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
base=build/oj_core_j1c_bun3d_f.glb
aj=build/oj_core_j1c_bun3d_f_aj6.glb
look=../../jade_r15/tmp/opus_j5/audit/aj_look.json
./render.sh "$base" out/shots.json renders/f out/look_b.json
"$PY" blind_pack.py
./render.sh "$aj" out/shots.json renders/f_aj6 out/look_b.json
"$PY" publish_sheet.py
./render.sh "$base" out/tagshots.json renders/id_f out/taglook.json
./render.sh "$base" out/canon.json proof/f "$look"
"$PY" pixel_proof_d.py f
"$PY" eye_check_d.py f
./render.sh "$aj" out/canon.json proof/f_aj6 "$look"
"$PY" jacket_check.py
"$PY" jacket_masks.py
for tag in f f_masked f_aj6 f_aj6_masked; do
    if [[ $tag == *aj6* ]]; then model=$aj; else model=$base; fi
    ./score_render.sh "$tag" "$model"
done
