#!/bin/bash
# trial.sh TAG Df Dt Db [extra seam2 args]: build, mask render, colour render, measure, zooms
set -euo pipefail; source "$(dirname "$0")/env.sh"
tag=$1;shift;D="$1 $2 $3";shift 3
$PY ${SEAM:-seam3.py} ../astra_max3/build/am50s.glb build/$tag.glb $D --mask tmp/${tag}_sleeve.png "$@"
$PY maskglb.py build/$tag.glb build/${tag}_mask.glb tmp/${tag}_sleeve.png
./render.sh build/${tag}_mask.glb basebody >/dev/null; ./render.sh $tag basebody >/dev/null
$PY capmeasure.py audit/${tag}_mask/basebody audit/$tag/basebody | tee audit/${tag}_caps.json
$PY zoom.py ../astra_max3/audit/am50s/basebody audit/$tag/basebody audit/${tag}_zf.jpg front 110 225 110 120 3
$PY zoom.py ../astra_max3/audit/am50s/basebody audit/$tag/basebody audit/${tag}_zq.jpg q34 610 225 110 120 3
