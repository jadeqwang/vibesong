#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
a=../astra_guitar
export XMG_BUILD="$PWD/build/am60.glb" XMG_CHAIN_STEP=2 XMG_CELL_ROUND=.004 XMG_SEGM=.002 XMG_PIN=0 XMG_METAL_TRIS=6000 XMG_TEX=512
mkdir -p phys
test -s build/am60_strap.npz
for script in ag_quality ag_surfacecheck ag_pick_surface;do "$PY" "$a/$script.py" am60;done
"$PY" "$a/xmg_physin.py" build/am60_pose.json phys/in_am60.json
"$PY" "$a/ag_pick_hold.py" am60
node "$a/phys/ag_hold.mjs" phys/am60_pick_in.json phys/am60_pick_hold.json
"$PY" "$a/ag_load_strings.py" am60
node "$a/phys/ag_release.mjs" phys/am60_strings.json phys/am60_string_release.json .933 .70 1
# The physical chain is a coarse proxy. Keep its settled route alongside the
# independently seated, collision-checked display ribbon.
"$PY" "$a/xmgf_chain.py" phys/in_am60.json phys/am60_string_release.json tmp/am60_chain.npy
mv -fT tmp/am60_chain.npy build/am60_chain.npy
"$PY" "$a/ag_recipe.py" export build/am60.glb build/am60_pose.json audit/am60_recipe.json am60
"$PY" "$a/ag_recipe.py" apply build/am60.glb audit/am60_recipe.json tmp/am60_replay.json
mv -fT tmp/am60_replay.json build/am60_pose.json
