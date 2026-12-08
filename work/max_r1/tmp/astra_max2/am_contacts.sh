#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source am_env.sh
tag=$1; a=../astra_guitar
base=${2:-build/am31.glb}
export XMG_BUILD="$PWD/build/$tag.glb" XMG_CHAIN_STEP=2 XMG_CELL_ROUND=.004 XMG_SEGM=.002 XMG_PIN=0
for script in ag_quality ag_surfacecheck ag_pick_surface;do "$PY" "$a/$script.py" "$tag";done
"$PY" "$a/xmg_physin.py" "build/${tag}_pose.json" "phys/in_$tag.json"
"$PY" "$a/ag_pick_hold.py" "$tag"
node "$a/phys/ag_hold.mjs" "phys/${tag}_pick_in.json" "phys/${tag}_pick_hold.json"
"$PY" "$a/ag_load_strings.py" "$tag"
node "$a/phys/ag_release.mjs" "phys/${tag}_strings.json" "phys/${tag}_string_release.json" .933 .70 1
"$PY" - "$tag" "$base" <<'PY'
import sys
from pathlib import Path
tag=sys.argv[1];p=Path('../astra_guitar/ag14_garments.py')
src=p.read_text().replace('ag14',tag).replace('../astra_hair/build/ah10c.glb',sys.argv[2])
exec(compile(src,str(p),'exec'))
p=Path('../astra_guitar/ag14_overlap.py')
Path('audit/am_overlap.py').write_text(p.read_text().replace('ag14',tag))
PY
~/opt/blender-4.5.17-linux-x64/blender -b --offline-mode --threads 1 --factory-startup --python-exit-code 1 -P audit/am_overlap.py
