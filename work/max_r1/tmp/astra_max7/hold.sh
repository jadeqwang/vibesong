#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
export XMG_BUILD="$PWD/build/am70g.glb" XMG_CHAIN_STEP=2 XMG_CELL_ROUND=.004 XMG_SEGM=.002 XMG_PIN=0 XMG_METAL_TRIS=6000 XMG_TEX=512
mkdir -p phys
cp ../astra_max5/build/am60_pose.json build/am70g_pose.json
cp ../astra_max5/build/am60_strap.npz build/am70g_strap.npz
a=../astra_guitar
for script in ag_quality ag_surfacecheck ag_pick_surface;do "$PY" "$a/$script.py" am70g;done
"$PY" "$a/ag_pick_hold.py" am70g
node "$a/phys/ag_hold.mjs" phys/am70g_pick_in.json phys/am70g_pick_hold.json
"$PY" "$a/xmg_physin.py" build/am70g_pose.json phys/in_am70g.json
"$PY" "$a/ag_load_strings.py" am70g
node "$a/phys/ag_release.mjs" phys/am70g_strings.json phys/am70g_regenerated_release.json .933 .70 1
# Preserve the fitted, exported R5 belt/strap route and its rigid collision cells.
# Recheck first with the new surface supporting the strap, then the released proxy.
"$PY" - <<'PY'
from pathlib import Path
import json
old=json.load(open('../astra_max5/phys/am60_strings.json'))
new=json.load(open('phys/am70g_strings.json'))
assert all(old[k]==new[k] for k in ('pieces','hands','origin','head','mass','horn','tail','contact_bars'))
old['torso']=new['torso']
Path('phys/am70g_fixed_rig.json').write_text(json.dumps(old))
PY
node "$a/phys/ag_release.mjs" phys/am70g_fixed_rig.json phys/am70g_fixed_rig_release.json .933 .70 1
node "$a/phys/ag_release.mjs" ../astra_max5/phys/am60_strings.json phys/am70g_retained_proxy_release.json .933 .70 1
