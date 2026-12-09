#!/bin/bash
# Bun c release + gates. usage: final_c.sh HAIR.npz PENS.json  (writes build/oj_core_j1c_bun3d_c.glb, renders/c, renders/id_c, proof/c, proof/c_masked)
set -eu; cd "$(dirname "$0")"; source env.sh
H=$1; PJ=$2; G=build/oj_core_j1c_bun3d_c.glb
"$PY" place_pencils.py "$PJ"; "$PY" ferrules.py "$PJ"
CAP=0 "$PY" build.py "$H" out/pencils.npz $G
./render.sh $G out/shots.json renders/c out/look_b.json
./render.sh $G out/tagshots.json renders/id_c out/taglook.json
./proof.sh c $G
"$PY" pixel_proof_c.py c
./score_render.sh c_masked $G
"$PY" eye_check_c.py c
"$PY" measure.py renders/c "$H" "$PJ" > renders/c/measure.log
"$PY" pen_width.py renders/c "$PJ"
"$PY" phys_check.py "$H"
sha256sum $G
