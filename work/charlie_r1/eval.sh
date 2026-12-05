#!/bin/bash
set -eu
cd "$(dirname "$0")"
T=$1
S=${2:-build/${T}_shots.json}
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
mkdir -p "metric/out/$T"
.venv/bin/python - "$S" "$T" <<'PY'
import json,sys
views=json.load(open(sys.argv[1]))
json.dump([dict(views[0],name='zz_settle')]+views,open(f'build/{sys.argv[2]}_render.json','w'))
PY
godot/render.sh "build/$T.glb" "build/${T}_render.json" "metric/out/$T" "build/${T}_look.json" > "log/${T}_render.log" 2>&1
if [ "$#" -gt 1 ]; then
 ./gpu.sh .venv/bin/python metric/run15.py "$T" "$2"
else
 ./gpu.sh .venv/bin/python metric/run15.py "$T"
fi
