#!/bin/bash
# Garment head proof for a dressed new-body build (xcc): unmasked audit_body (own look) + flat-ID render + garment-masked scores +
# pixel proof vs the bare body's renders. usage: garmproof.sh TAG GLB LOOK BARETAG
set -eu; TAG=$1; GLB=$2; LOOK=$(realpath "$3"); BARE=$4
C=$(cd "$(dirname "$0")" && pwd); W=$(cd "$C/../.." && pwd); cd "$C"
LOOK=$LOOK ./audit_body.sh "$TAG" "$GLB" p29x1
python3 -c "
import json;L=json.load(open('$LOOK'))
for k in ('XCC_Tee','XCC_Denim','XCC_Boots'): L[k]=dict(L.get(k,{}),tint=[1.0,0.0,1.0],spec_amount=0.0,env_specular=0.0,fuzz_amount=0.0)
json.dump(L,open('$W/build/${TAG}_look_id.json','w'),indent=1)"
mkdir -p "$W/metric/out/${TAG}_id"
for R in render render_expr; do ./rend.sh "$W/build/$TAG.glb" "$W/build/${TAG}_$R.json" "$W/metric/out/${TAG}_id" "$W/build/${TAG}_look_id.json"; done
cd "$W"; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
"$W/../../tools/collab/gpu_yield.sh" ./gpu.sh .venv/bin/python "$C/score_masked.py" "$TAG" | tail -n 2
.venv/bin/python "$C/audit_cells.py" "$TAG" | head -n 2
.venv/bin/python "$C/audit_cells.py" "${TAG}_m" | head -n 2
.venv/bin/python "$C/pixproof.py" "$TAG" "$BARE"
echo GARMPROOF_DONE $TAG
