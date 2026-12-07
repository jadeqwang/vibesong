#!/bin/bash
# xcc render wrapper: low-priority GPU gate + isolated godot copy. usage: rend.sh GLB SHOTS OUTDIR [LOOK]
D=$(cd "$(dirname "$0")" && pwd)
rsync -a --delete --exclude .godot "$D/../../godot/" "$D/godot/"
LOOK=${4:-$D/../../build/p29x1_look.json}
timeout 1200 "$D/../../../../tools/collab/gpu_yield.sh" "$D/godot/render.sh" "$1" "$2" "$3" "$LOOK"
