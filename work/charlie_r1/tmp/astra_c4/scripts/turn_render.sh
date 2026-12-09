#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
source env.sh
tag=$1
shots=$2
./rend_oc.sh "build/$tag.glb" "$shots" "r_$tag"
mkdir -p "r_${tag}id"
for i in 0 1 2 3; do
  target="r_$tag/id_xcc_body_p$i.png"
  test -s "$target"
  ln -sf "../$target" "r_${tag}id/xcc_body_p$i.png"
done
../../.venv/bin/python - "$tag" "$shots" <<'PY'
from pathlib import Path
import sys,json
tag,shots=sys.argv[1:]
p=[s for s in json.load(open(shots)) if s['name'] in [f'xcc_body_p{i}' for i in range(4)]]
assert len(p)==4
Path(f'build/{tag}_body4.json').write_text(json.dumps(p,indent=1)+'\n')
PY
