#!/bin/bash
# Resume only frozen tags. Validate every expected PNG before restarting a group.
set -euo pipefail
cd "$(dirname "$0")/.."
source env.sh
t=$1
for k in '' '_id'; do
    dest="metric/out/$t$k"
    mkdir -p "$dest"
    look=ac_look.json
    [[ $k != _id ]] || look=../opus_c3/build/oc02_id.json
    for group in render render_expr; do
        shots=../opus_c3/build/oc02_$group.json
        if ! ../../.venv/bin/python scripts/complete_group.py "$shots" "$dest"; then
            ./rend_oc.sh "build/$t.glb" "$shots" "$dest" "$look" >"tmp/${t}${k}_${group}_resume.log" 2>&1 || code=$?
            ../../.venv/bin/python scripts/complete_group.py "$shots" "$dest"
        fi
    done
done
../../.venv/bin/python ac_pix.py "$t" oc02 > "$t.pixel.log"
../../.venv/bin/python ../opus_c3/scripts/oc_faceproof.py "$t" oc02 > "$t.face.log"
if ../../.venv/bin/python scripts/gate_cache.py "$t" > "$t.score.log"; then
    for k in "$t" "${t}_m"; do ../../.venv/bin/python ac_cells.py "$k" >> "$t.score.log"; done
else
    ./score.sh "$t" > "$t.score.log" 2>&1
fi
