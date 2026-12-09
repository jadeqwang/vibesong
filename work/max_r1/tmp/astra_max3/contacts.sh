#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
a=../astra_guitar
export XMG_BUILD="$PWD/build/am59.glb" XMG_CHAIN_STEP=2 XMG_CELL_ROUND=.004 XMG_SEGM=.002 XMG_PIN=0 XMG_METAL_TRIS=6000 XMG_TEX=512
mkdir -p phys
# The verified original strap mesh and chain route belong to the am32 hold used by am49.
test -s build/am59_strap.npz
ln -sfn ../../astra_max2/build/am32_chain.npy build/am59_chain.npy
for script in ag_quality ag_surfacecheck ag_pick_surface;do "$PY" "$a/$script.py" am59;done
"$PY" "$a/xmg_physin.py" build/am59_pose.json phys/in_am59.json
"$PY" "$a/ag_pick_hold.py" am59
node "$a/phys/ag_hold.mjs" phys/am59_pick_in.json phys/am59_pick_hold.json
"$PY" "$a/ag_load_strings.py" am59
node "$a/phys/ag_release.mjs" phys/am59_strings.json phys/am59_string_release.json .933 .70 1
