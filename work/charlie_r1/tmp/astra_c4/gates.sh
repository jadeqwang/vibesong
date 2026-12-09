#!/bin/bash
# Run from astra_c4. Opus's two portrait camera sets in their original order.
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
t=$1
for k in shots.json expr_shots.json base.npz; do ln -sf "../../opus_c3/build/oc02_$k" "build/${t}_$k"; done
for k in '' '_id'; do
  dest="metric/out/$t$k"
  mkdir -p "$dest"
  look=ac_look.json
  if [[ $k == _id ]]; then look=../opus_c3/build/oc02_id.json; fi
  grep -q 'window/size/no_focus=true' godot/project.godot
  export XDG_DATA_HOME="$PWD/tmp/data"
  ../../../../tools/collab/gpu_yield.sh scripts/portrait_pair.sh "build/$t.glb" "$dest" "$look" > "tmp/$t${k}_portraits.log" 2>&1
  test "$(find "$dest" -name 'head_*.png' | wc -l)" = 13
done
../../.venv/bin/python ac_pix.py "$t" oc02 > "$t.pixel.log"
../../.venv/bin/python ../opus_c3/scripts/oc_faceproof.py "$t" oc02 > "$t.face.log"
if ../../.venv/bin/python scripts/gate_cache.py "$t" > "$t.score.log"; then
  for k in "$t" "${t}_m"; do ../../.venv/bin/python ac_cells.py "$k" >> "$t.score.log"; done
else
  ./score.sh "$t" > "$t.score.log" 2>&1
fi
