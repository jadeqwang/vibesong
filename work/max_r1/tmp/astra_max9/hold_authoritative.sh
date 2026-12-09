#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
"$PY" hold_proxy.py extract build/am90g.glb tmp/am90g_hold_surface.glb
export XMG_BUILD="$PWD/tmp/am90g_hold_surface.glb" XMG_CHAIN_STEP=2 XMG_CELL_ROUND=.004 XMG_SEGM=.002 XMG_PIN=0 XMG_METAL_TRIS=6000 XMG_TEX=512
a=../astra_guitar
"$PY" "$a/xmg_physin.py" build/am90g_pose.json phys/in_proxy.json
cp build/am90g_pose.json build/proxy_pose.json
"$PY" "$a/ag_load_strings.py" proxy
"$PY" - <<'PY'
from pathlib import Path
import json
roll7=json.load(open('../astra_max7/phys/am70g_strings.json'))
current=json.load(open('phys/proxy_strings.json'))
assert roll7==current
fixed=json.load(open('../astra_max5/phys/am60_strings.json'))
fixed['torso']=current['torso']
assert fixed==json.load(open('../astra_max7/phys/am70g_fixed_rig.json'))
Path('phys/proxy_fixed.json').write_text(json.dumps(fixed))
PY
node "$a/phys/ag_release.mjs" phys/proxy_fixed.json phys/proxy_fixed_release.json .933 .70 1
node "$a/phys/ag_release.mjs" phys/proxy_strings.json phys/proxy_regenerated_release.json .933 .70 1
"$PY" - <<'PY'
import json
for a,b in [('fixed','fixed_rig'),('regenerated','regenerated')]:
    assert json.load(open('phys/proxy_'+a+'_release.json'))==json.load(open('../astra_max7/phys/am70g_'+b+'_release.json'))
PY
