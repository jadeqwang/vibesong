#!/bin/bash
# trial.sh TAG xF xB [extra planeseam args]: build standing trial, render body views + part mask, measure caps/spans, make zoom sheet
set -euo pipefail
source "$(dirname "$0")/env.sh"
tag=$1;xF=$2;xB=$3;shift 3
"$PY" planeseam.py build/om42a.glb build/$tag.glb $xF $xB --mask tmp/${tag}_sleevemask.png "$@" > audit/${tag}_build.log 2>&1
"$PY" maskglb.py build/$tag.glb build/${tag}_mask.glb tmp/${tag}_sleevemask.png
./render.sh $tag basebody
./render.sh ${tag}_mask basebody
"$PY" capmeasure.py audit/${tag}_mask/basebody audit/$tag/basebody | tee audit/${tag}_caps.json
"$PY" zoom.py $tag
