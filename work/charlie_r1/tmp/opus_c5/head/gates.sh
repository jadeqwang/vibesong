#!/bin/bash
# gates.sh TAG : (astra_c4/gates.sh adapted, run from head/) 13 portraits + ID renders, pixel proof vs ac4z, face proof vs ac4z,
# canonical scorer unmasked + garment-masked.
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
O=/home/jade/Documents/vibesong/work/charlie_r1/tmp/opus_c3
PY=/home/jade/Documents/vibesong/work/charlie_r1/.venv/bin/python
t=$1
for k in shots.json expr_shots.json base.npz; do ln -sf "$O/build/oc02_$k" "build/${t}_$k"; done
export XDG_DATA_HOME="$PWD/tmp/data"
grep -q 'window/size/no_focus=true' godot/project.godot
for k in '' '_id'; do
  dest="metric/out/$t$k"; mkdir -p "$dest"
  look=$PWD/ac_look.json; [[ $k == _id ]] && look=$O/build/oc02_id.json
  if [ "$(find "$dest" -name 'head_*.png' | wc -l)" != 13 ]; then
    for s in render render_expr; do
      /home/jade/Documents/vibesong/tools/collab/gpu_yield.sh godot/render.sh "build/$t.glb" "$O/build/oc02_$s.json" "$dest" "$look" >> "tmp/$t${k}_portraits.log" 2>&1
    done
  fi
  test "$(find "$dest" -name 'head_*.png' | wc -l)" = 13
done
$PY ac_pix.py "$t" ac4z > "$t.pixel.log"
$PY $O/scripts/oc_faceproof.py "$t" ac4z > "$t.face.log"
[ -n "${NOSCORE:-}" ] && exit 0
/home/jade/Documents/vibesong/tools/collab/gpu_yield.sh ./gpu.sh ./score_locked.sh "$t" > "$t.score.log" 2>&1
