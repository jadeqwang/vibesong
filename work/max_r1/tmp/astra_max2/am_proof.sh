#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source am_env.sh
stand=${1:-am31}
hold=${2:-am32}
./am_render.sh "$stand" basebody
./am_gates.sh "$stand" >"audit/${stand}_gates.log" 2>&1
./am_gates.sh "$hold" >"audit/${hold}_gates.log" 2>&1
"$PY" am_gaze_checks.py "$hold"
for mode in match eyes hands matchoff eyesoff gaze_hold gaze_sweep; do ./am_render.sh "$hold" "$mode"; done
for mode in eyes match; do
    dst="audit/$hold/${mode}id"
    mkdir -p "$dst"
    "$GATE" "$VIEW" "build/$hold.glb" "audit/${hold}_$mode.json" "$dst" ../collab_clothes/audit/xmc_look_id.json
done
./am_contacts.sh "$hold" "build/$stand.glb"
"$PY" am_pose_pixels.py "$hold"
"$PY" am_verify.py "$hold" "$stand"
"$PY" am_eye_measure.py "$hold"
"$PY" am_posed_caps.py "$hold"
"$PY" am_measures.py "$stand" "$hold"
"$PY" am_review.py pack "$stand" "$hold"
"$PY" am_review.py sheet "$stand" "$hold"
