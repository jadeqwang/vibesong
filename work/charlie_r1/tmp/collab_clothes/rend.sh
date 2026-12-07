#!/bin/bash
# xcc render wrapper: low-priority GPU gate + isolated godot copy (synced from the shared project before each run, then the xcc
# proxy-hide patch applied: patch/viewer_xcc_hide.py + masked shader twins). usage: rend.sh GLB SHOTS OUTDIR [LOOK]
D=$(cd "$(dirname "$0")" && pwd)
rsync -a --delete --exclude .godot "$D/../../godot/" "$D/godot/"
PY="$D/../../.venv/bin/python"
"$PY" "$D/patch/viewer_xcc_hide.py" "$D/godot/viewer.gd"
for s in "$D"/godot/shaders/film_*.gdshader; do "$PY" "$D/patch/mkshader.py" "$s" "$D/godot/shaders/xcc_mask_$(basename "$s")"; done
LOOK=${4:-$D/../../build/p29x1_look.json}
"$D/../../../../tools/collab/gpu_yield.sh" "$D/godot/render.sh" "$1" "$2" "$3" "$LOOK"
