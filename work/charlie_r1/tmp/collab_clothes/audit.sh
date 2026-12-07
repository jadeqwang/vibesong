#!/bin/bash
# C8 head audit for a dressed build (xcc). usage: audit.sh TAG GLB [PIN] [XLOOK=look_xcc_c.json]
# TAG look = pin look + XLOOK's xcc_hide (proxy hide); the pin reference renders with the plain pin look.
# 1) registers TAG in work/charlie_r1/build (glb hard link + the pin's base/shots/look copies; own xcc tag only)
# 2) renders the pin AND TAG metric views (+expr) with the isolated godot copy (gpu_yield), into metric/out/<TAG> and
#    metric/out/<TAG>_pinref (the pin re-rendered with the same copy, so the diff isolates the garments)
# 3) scores TAG with metric/run15.py (gpu_yield + gpu.sh), then compares every row with the pin's scores and the pixel maxdiff
set -eu
TAG=$1; GLB=$(realpath "$2"); PIN=${3:-p29x1}
C=$(cd "$(dirname "$0")" && pwd); W=$(cd "$C/../.." && pwd)
XLOOK=$(realpath "${4:-$C/look_xcc_c.json}")
cd "$W"
case "$TAG" in xcc*) ;; *) echo "tag must start with xcc"; exit 1;; esac
ln -f "$GLB" "build/$TAG.glb" 2>/dev/null || cp "$GLB" "build/$TAG.glb"
for s in base.npz shots.json expr_shots.json extra_shots.json look.json; do cp "build/${PIN}_$s" "build/${TAG}_$s"; done
mkdir -p "metric/out/$TAG" "metric/out/${TAG}_pinref"
.venv/bin/python - "$TAG" "$XLOOK" <<'PY'
import json,sys
t=sys.argv[1]
L=json.load(open(f'build/{t}_look.json')); L['xcc_hide']=json.load(open(sys.argv[2]))['xcc_hide']; json.dump(L,open(f'build/{t}_look.json','w'),indent=1)
for s,o in (('shots','render'),('expr_shots','render_expr')):
    v=json.load(open(f'build/{t}_{s}.json')); json.dump([dict(v[0],name='zz_settle')]+v,open(f'build/{t}_{o}.json','w'))
PY
for R in render render_expr; do
  "$C/rend.sh" "build/$TAG.glb" "build/${TAG}_$R.json" "metric/out/$TAG" "build/${TAG}_look.json"
  "$C/rend.sh" "build/$PIN.glb" "build/${TAG}_$R.json" "metric/out/${TAG}_pinref" "build/${PIN}_look.json"
done
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
"$W/../../tools/collab/gpu_yield.sh" ./gpu.sh .venv/bin/python metric/run15.py "$TAG"
"$W/../../tools/collab/gpu_yield.sh" ./gpu.sh .venv/bin/python metric/run15.py "$TAG" "build/${TAG}_expr_shots.json"
.venv/bin/python "$C/auditcmp.py" "$TAG" "$PIN"
