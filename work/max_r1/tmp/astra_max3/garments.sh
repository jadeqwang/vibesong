#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
"$PY" - <<'END'
from pathlib import Path
p=Path('../astra_guitar/ag14_garments.py')
s=p.read_text().replace('ag14','am59').replace('../astra_hair/build/ah10c.glb','../astra_max2/build/am31.glb')
exec(compile(s,str(p),'exec'))
Path('tmp/overlap.py').write_text(Path('../astra_guitar/ag14_overlap.py').read_text().replace('ag14','am59'))
END
"$GATE" flock /tmp/vibesong-gpu.lock ~/opt/blender-4.5.17-linux-x64/blender -b --offline-mode --threads 1 --factory-startup --python-exit-code 1 -P tmp/overlap.py
