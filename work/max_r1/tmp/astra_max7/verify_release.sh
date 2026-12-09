#!/bin/bash
# Run after rebuild.sh with an R5 checkout and its reference renders available.
set -euo pipefail
source "$(dirname "$0")/env.sh"
sha256sum build/am70.glb build/am70g.glb >audit/release.sha256
for pair in 'am70 om42a am80' 'am70g am60 am80g';do
    read -r tag start eyes <<< "$pair"
    ./combine.sh "../astra_max8/build/$eyes.glb" "tmp/eyes_$tag.glb"
    "$PY" proof_assets.py "../astra_max8/build/$eyes.glb" "tmp/eyes_$tag.glb" "build/$tag.glb" >"audit/${tag}_eyes_merge.json"
    "$PY" proof_assets.py "build/$start.glb" "build/$tag.glb" >"audit/${tag}_payload.json"
    "$PY" allcontacts.py "$tag" "tmp/${tag}_pattern.npz" 32 >"audit/${tag}_rom_summary.txt"
    "$PY" panel_check.py "$tag" 32 >"audit/${tag}_panel_summary.txt"
    ./gates.sh "$tag" "$start" >"audit/${tag}_head_final.log" 2>&1
done
./render.sh am70 basebody
./render.sh am70g match
./playing_gate.sh >audit/am70g_active_head.log
./garments.sh am70g >audit/garments_final.log 2>&1
./hold.sh >audit/hold_final.log
"$PY" review.py am70
"$PY" measures.py
./merge_gates.sh
./merge_gates.sh g
