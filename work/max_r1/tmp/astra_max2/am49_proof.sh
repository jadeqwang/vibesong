#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source am_env.sh
./am49_rebuild.sh
# Use a second tag for the fresh standing pass to retain Round 1's reference frames.
ln build/am31.glb build/am40.glb
trap 'rm -f build/am40.glb' EXIT
./am_render.sh am40 basebody
./am_gates.sh am40 >audit/am40_standing_gates.log 2>&1
./am_gates.sh am49 >audit/am49_gates.log 2>&1
"$PY" am40_detail.py am32
./am_render.sh am32 detail
"$PY" am_gaze_checks.py am49
for mode in eyes detail match gaze_hold; do ./am_render.sh am49 "$mode"; done
"$PY" am49_verify.py am49
"$PY" am_eye_measure.py am49 audit/am49_iris.json
"$PY" am49_review.py pack am49
"$PY" am49_review.py sheet am49
sha256sum build/am31.glb build/am32.glb build/am49.glb am_jade_sheet.jpg >audit/am49_release.sha256
