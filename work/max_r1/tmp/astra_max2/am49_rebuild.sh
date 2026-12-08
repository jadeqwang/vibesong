#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source am_env.sh
out=${1:-build/am49.glb}
if [[ ! -s audit/am40/probe/eye_-16_0_body.png ]]; then
    "$PY" am_shots.py am32
    "$PY" am40_probe.py
    mkdir -p audit/am40/probe
    "$GATE" "$VIEW" audit/am40_probe.glb audit/am40_probe.json audit/am40/probe "$LOOK" >audit/am40/probe/run.log
fi
"$PY" am42_eye.py audit/am49_untrimmed.glb
"$PY" am47_canthus.py audit/am49_untrimmed.glb "$out"
if [[ "$out" == build/am49.glb ]]; then
    cp build/am32_pose.json build/am49_pose.json
    "$PY" am_shots.py am49
    "$PY" am40_detail.py am49
fi
