#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
base=build/oj_core_j1c_bun3d_h.glb
aj=build/oj_core_j1c_bun3d_h_aj6.glb
look=../../jade_r15/tmp/opus_j5/audit/aj_look.json
./render.sh "$base" out/shots.json renders/h out/look_b.json
"$PY" blind_pack.py
./render.sh "$aj" out/shots.json renders/h_aj6 out/look_b.json
"$PY" publish_sheet.py
./render.sh "$base" out/tagshots.json renders/id_h out/taglook.json
./render.sh "$base" out/canon.json proof/h "$look"
./render.sh "$aj" out/canon.json proof/h_aj6 "$look"
"$PY" pixel_h.py h f
"$PY" release_pixels.py
"$PY" eye_check.py h f
"$PY" eye_check.py h_aj6 f_aj6
"$PY" jacket_check.py
"$PY" jacket_masks.py
for tag in h_aj6_masked h_aj6 h_masked h; do
    if [[ $tag == *aj6* ]]; then model=$aj; else model=$base; fi
    ./score_render.sh "$tag" "$model"
done
"$PY" measure.py renders/h out/hair_h.npz out/pens_h.json > renders/h/measure.log
"$PY" pen_width.py renders/h out/pens_h.json > renders/h/width.log
