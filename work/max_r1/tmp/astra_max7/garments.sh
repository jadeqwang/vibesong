#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
"$PY" - "${1:-am60}" <<'END'
from pathlib import Path
import sys
tag=sys.argv[1]
p=Path('../astra_guitar/ag14_garments.py')
s=p.read_text().replace('ag14',tag).replace('../astra_hair/build/ah10c.glb','../astra_max2/build/am31.glb')
s=s.replace("abc=uv[s['F']]","uv[:,0]*=2;abc=uv[s['F']]")
exec(compile(s,str(p),'exec'))
Path('tmp/overlap_'+tag+'.py').write_text(Path('../astra_guitar/ag14_overlap.py').read_text().replace('ag14',tag))
END
"$GATE" flock /tmp/vibesong-gpu.lock ~/opt/blender-4.5.17-linux-x64/blender -b --offline-mode --threads 1 --factory-startup --python-exit-code 1 -P "tmp/overlap_${1:-am60}.py"
