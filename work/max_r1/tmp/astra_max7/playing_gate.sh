#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
mkdir -p audit/am70g/matchid
"$GATE" tmp/viewer/render.sh build/am70g.glb audit/am70g_match.json audit/am70g/matchid ../collab_clothes/audit/xmc_look_id.json >audit/am70g/matchid/render.log 2>&1
"$PY" - <<'PY'
import json,cv2,numpy as np
from pathlib import Path
from headgate_helpers import collar
out={}
for f in sorted(Path('audit/am60/matchid').glob('*.png')):
    new=Path('audit/am70g');old=Path('audit/am60')
    row=[collar(q/'matchid'/f.name) for q in (old,new)]
    a,b=[cv2.imread(str(q/'match'/f.name)) for q in (old,new)]
    delta=np.any(a!=b,2);out[f.name]=dict(collar_rows=row,above=[int(delta[:y].sum()) for y in row])
Path('audit/am70g_playing_pixels.json').write_text(json.dumps(out,indent=1))
assert len(out)==7 and all(v['above']==[0,0] for v in out.values()),out
print('Seven active-hold views, zero changed pixels above both collar lines.')
PY
