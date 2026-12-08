#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source am_env.sh
mkdir -p build audit/ag14eyes
"$PY" am_selected.py build/am31.glb
if [[ ! -f audit/ag14eyes/eye_-16_0.png ]]; then
    "$GATE" "$VIEW" ../astra_guitar/build/ag14.glb audit/am_base_eyes.json audit/ag14eyes "$LOOK"
fi
./am_play.sh build/am31.glb am32
"$PY" am_shots.py am32
"$PY" am_poseproof.py am32
"$PY" am_verify.py am32 am31
mkdir -p audit/replay_steps
for asset in build/am32_*.glb; do mv "$asset" audit/replay_steps/; done
