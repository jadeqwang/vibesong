#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
mkdir -p audit/am60/matchid
"$GATE" tmp/viewer/render.sh build/am60.glb audit/am60_match.json audit/am60/matchid ../collab_clothes/audit/xmc_look_id.json >audit/am60/matchid/render.log 2>&1
"$PY" - <<'END'
import cv2,numpy as np,json
from pathlib import Path
from headgate_helpers import collar
base=Path('audit/am59/matchid')
result={};root=Path('audit/am60')
for f in sorted(base.glob('*.png')):
    c0=collar(f);c1=collar(root/'matchid'/f.name)
    a=cv2.imread(str(root/'match'/f.name));b=cv2.imread(str(Path('audit/am59/match')/f.name));d=np.any(a!=b,axis=2)
    result[f.stem]=dict(collar_rows=[c0,c1],changed_pixels=[int(d[:c0].sum()),int(d[:c1].sum())])
    assert c0==c1,(f.name,c0,c1)
assert len(result)==7 and all(x["changed_pixels"]==[0,0] for x in result.values()), result
Path('audit/am60_playing_collars.json').write_text(json.dumps(result,indent=1));print(result)
END
