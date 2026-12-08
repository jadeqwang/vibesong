#!/bin/bash
# opus_c3 render wrapper: private godot copy synced from the shared project, Astra's xcc proxy-hide patch + masked shader twins,
# GPU via tools/collab/gpu_yield.sh -> godot/render.sh -> ./gpu.sh. usage: rend_oc.sh GLB SHOTS OUTDIR [LOOK=ac_look.json]
set -eu
D=$(cd "$(dirname "$0")" && pwd)
rsync -a --delete --exclude .godot "$D/../../godot/" "$D/godot/"
PY="$D/../../.venv/bin/python"
"$PY" "$D/patch/viewer_xcc_hide.py" "$D/godot/viewer.gd"
for s in "$D"/godot/shaders/film_*.gdshader; do "$PY" "$D/patch/mkshader.py" "$s" "$D/godot/shaders/xcc_mask_$(basename "$s")"; done
grep -q 'no_focus=true' "$D/godot/project.godot"
LOOK=${4:-$D/ac_look.json}
export TMPDIR=$D/tmp
"$D/../../../../tools/collab/gpu_yield.sh" "$D/godot/render.sh" "$1" "$2" "$3" "$LOOK"
