#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"; source env.sh
model=build/oj_core_j1c_bun3d_e.glb; look=../../jade_r15/tmp/opus_j5/audit/aj_look.json
./render.sh "$model" out/shots.json renders/e out/look_b.json
./render.sh "$model" out/tagshots.json renders/id_e out/taglook.json
./render.sh "$model" out/canon.json proof/e "$look"
"$PY" pixel_proof_d.py e
"$PY" eye_check_d.py e
./score_render.sh e "$model"
./score_render.sh e_masked "$model"
./render.sh build/oj_core_j1c_bun3d_e_aj6.glb out/canon.json proof/e_aj6 "$look"
./render.sh build/oj_core_j1c_bun3d_e_aj6.glb out/shots.json renders/e_aj6 out/look_b.json
"$PY" jacket_check.py
"$PY" jacket_masks.py
./score_render.sh e_aj6 build/oj_core_j1c_bun3d_e_aj6.glb
./score_render.sh e_aj6_masked build/oj_core_j1c_bun3d_e_aj6.glb
"$PY" measure.py renders/e out/hair_e.npz out/pens_e.json > renders/e/measure.log
"$PY" pen_width.py renders/e out/pens_e.json
"$PY" phys_check.py out/hair_e.npz
"$PY" check_fit.py out/hair_e.npz > out/fit_e.json
"$PY" core_check.py
"$PY" mesh_check.py
echo GATES_DONE
