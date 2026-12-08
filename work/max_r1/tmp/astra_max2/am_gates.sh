#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source am_env.sh
tag=$1
./am_render.sh "$tag" scored
./am_render.sh "$tag" scored_id
CUDA_VISIBLE_DEVICES='' "$PY" am_score.py "$tag"
for mode in raw masked; do
 cells=$("$PY" ../collab_clothes/audit/xmc_cells.py "audit/canonical/$tag/$mode.json")
 echo "$mode $cells"
 [[ "$cells" == 'CELLS 39/39 []' ]]
done
"$PY" ../collab_clothes/audit/xmc_headproof.py "audit/$tag/scored" "audit/$tag/scored_id" ../astra_hair/audit/ah02c/scored "audit/${tag}_pixels.json"
"$PY" - "$tag" <<'PY'
import sys,json,cv2,numpy as np
from pathlib import Path
tag=sys.argv[1];f=Path(f'audit/{tag}_pixels.json');data=json.loads(f.read_text());assert len(data)==13
for name,r in data.items():
 root=Path('../astra_hair/audit/ah02c')
 idb=cv2.imread(str(root/'scored_id'/name)).astype(int);cloth=(idb[:,:,0]+idb[:,:,2])/2-idb[:,:,1]>60
 yy=np.where(cv2.dilate(cloth.astype('uint8'),np.ones((3,3),'uint8')))[0]
 collar=int(min(yy)) if len(yy) else len(idb)
 a=cv2.imread(f'audit/{tag}/scored/{name}');b=cv2.imread(str(root/'scored'/name));delta=np.any(a!=b,axis=2)
 r.update(approved_collar_row=collar,changed_pixels_above_approved_collar=int(delta[:collar].sum()),changed_pixels_above_render_collar=int(delta[:r['collar_row']].sum()))
f.write_text(json.dumps(data,indent=2));print('Above both collar lines:',max(max(r['changed_pixels_above_approved_collar'],r['changed_pixels_above_render_collar']) for r in data.values()))
assert all(r['changed_pixels_above_approved_collar']==r['changed_pixels_above_render_collar']==0 for r in data.values())
PY
