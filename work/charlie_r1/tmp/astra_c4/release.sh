#!/bin/bash
# Run from the shared tree with the Opus C3 assets and Charlie virtual environment installed.
set -euo pipefail
cd "$(dirname "$0")"
./setup.sh
source env.sh
./build_body.sh
python3 scripts/select_pose.py build/ac4y_views.json 0=shoes/ac48_pose.json 1=shoes/ac48_pose.json 3=shoes/ac4u_pose.json
scripts/turn_render.sh ac4y build/ac4y_views.json
scripts/replay_hair.sh ac4f
scripts/final_assets.sh ac4f
scripts/turn_render.sh ac4z build/ac4z_views.json
for t in ac4y ac4z; do
    ./gates.sh "$t" || scripts/resume_proofs.sh "$t"
done
scripts/metrics_final.sh ac4z
