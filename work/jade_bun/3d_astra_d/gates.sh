#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
model=build/oj_core_j1c_bun3d_d.glb
look=../../jade_r15/tmp/opus_j5/audit/aj_look.json
cp ../3d_opus/out/{eye_zones.npz,shots.json,canon.json,tagshots.json,look_b.json,taglook.json} out/
./render.sh "$model" out/shots.json renders/d out/look_b.json
./render.sh "$model" out/tagshots.json renders/id_d out/taglook.json
./render.sh "$model" out/canon.json proof/d "$look"
"$PY" pixel_proof_d.py d
"$PY" eye_check_d.py d
./score_render.sh d "$model"
./score_render.sh d_masked "$model"
./render.sh build/oj_core_j1c_bun3d_d_aj6.glb out/canon.json proof/d_aj6 "$look"
"$PY" jacket_check.py
"$PY" measure.py renders/d out/hair_d.npz out/pens_kc9.json
"$PY" pen_width.py renders/d out/pens_kc9.json
"$PY" phys_check.py out/hair_d.npz
"$PY" check_fit.py out/hair_d.npz > out/fit_d.json
"$PY" core_check.py
"$PY" mesh_check.py
"$PY" jacket_masks.py
./score_render.sh d_aj6 build/oj_core_j1c_bun3d_d_aj6.glb
./score_render.sh d_aj6_masked build/oj_core_j1c_bun3d_d_aj6.glb
./render.sh build/oj_core_j1c_bun3d_d_aj6.glb out/shots.json renders/d_aj6 out/look_b.json
"$PY" jacket_check.py
"$PY" publish_sheet.py
