#!/bin/bash
# gates.sh TAG BASEDIR(scored folder parent of the starting build)
set -euo pipefail
source "$(dirname "$0")/env.sh"
tag=$1; base=${2:-../astra_max3/audit/am50s}
./render.sh "$tag" scored >/dev/null
./render.sh "$tag" scored_id >/dev/null
"$GATE" env CUDA_VISIBLE_DEVICES='' "$PY" ../astra_max2/am_score.py "$tag"
for mode in raw masked; do
  s=$("$PY" ../collab_clothes/audit/xmc_cells.py audit/canonical/"$tag"/"$mode".json)
  echo "$mode $s"
done
"$PY" - "$tag" "$base" <<'PY'
import sys,json,numpy as np,cv2
from pathlib import Path
from headgate_helpers import collar
tag,base=sys.argv[1],Path(sys.argv[2]);root=Path('audit')/tag;rows={}
px=lambda p:cv2.imread(str(p)).astype(int)
for fn in sorted((base/'scored').glob('*.png')):
    delta=np.any(px(root/'scored'/fn.name)!=px(fn),axis=2)
    c=[collar(f/'scored_id'/fn.name) for f in (base,root)]
    rows[fn.name]=dict(collar_rows=c,above=[int(delta[:y].sum()) for y in c],total=int(delta.sum()))
Path(f'audit/{tag}_canonical_pixels.json').write_text(json.dumps(rows,indent=1))
print(len(rows),'views; above-collar changed:',sum(sum(r['above']) for r in rows.values()),'; total changed',sum(r['total'] for r in rows.values()))
PY
