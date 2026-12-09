#!/bin/bash
# Rebuild the retained-color finalists from the oc02 surface and frozen camera definitions.
set -euo pipefail
cd "$(dirname "$0")/.."; source env.sh
p=../../.venv/bin/python
portraits(){
    local t=$1
    mkdir -p "metric/out/$t"
    for s in render render_expr; do
        shots="../opus_c3/build/oc02_$s.json"
        ./rend_oc.sh "build/$t.glb" "$shots" "metric/out/$t" || "$p" scripts/complete_group.py "$shots" "metric/out/$t"
    done
}
"$p" scripts/rear_curls.py build/oc02.glb build/ac46.glb --gain 18 --nape
portraits ac46
"$p" scripts/uv_guard.py mark
./rend_oc.sh tmp/uv.glb tmp/portraits.json tmp/uv || "$p" scripts/complete_group.py tmp/portraits.json tmp/uv
"$p" scripts/uv_guard.py protect build/ac46.glb ac46 build/ac4b.glb tight
portraits ac4b
scripts/turn_render.sh ac4b tmp/all8boot.json
"$p" scripts/uv_guard.py protect build/ac4b.glb ac4b build/ac4c.glb residual
"$p" scripts/bin_guard.py prepare
for s in tmp/bins/batch*.json; do
    ./rend_oc.sh build/oc02.glb "$s" tmp/bins tmp/bins/look.json || "$p" scripts/complete_group.py "$s" tmp/bins
done
"$p" scripts/bin_guard.py build
if [[ ${1:-ac4f} == ac4i ]]; then
    "$p" scripts/highlight.py build/ac4c.glb build/ac4g.glb 2.8
    portraits ac4g
    scripts/turn_render.sh ac4g tmp/all8boot.json
    "$p" scripts/bin_guard.py build ac4g ac4i
fi
