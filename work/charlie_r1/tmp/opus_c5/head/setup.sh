#!/bin/bash
# Populate head workspace from astra_c4 (read-only links) with paths fixed for depth.
set -eu
cd "$(dirname "$0")"
A=/home/jade/Documents/vibesong/work/charlie_r1/tmp/astra_c4
O=/home/jade/Documents/vibesong/work/charlie_r1/tmp/opus_c3
mkdir -p build metric/out view tmp scripts
for f in "$A"/*.py "$A"/*.so "$A"/ac_look.json "$A"/seg_body_turn.npz "$A"/xcc_cam2.json "$A"/male; do
  d=$(basename "$f"); [[ -e $d ]] || ln -s "$(readlink -f "$f")" "$d"
done
ln -sf "$A/gpu.sh" gpu.sh
[[ -d godot ]] || cp -a "$A/godot" .
grep -q 'window/size/no_focus=true' godot/project.godot
for n in ac4z.glb ac4z_body4.json ac4z_views.json ac4z_shots.json ac4z_expr_shots.json ac4z_base.npz; do ln -sfn "$A/build/$n" "build/$n"; done
ln -sfn /home/jade/Documents/vibesong/work/charlie_r1/metric/ref metric/ref
for t in ac4z ac4z_id ac4z_m; do ln -sfn "$A/metric/out/$t" "metric/out/$t"; done
for t in oc02 oc02_id oc02_m; do [[ -e $O/metric/out/$t ]] && ln -sfn "$O/metric/out/$t" "metric/out/$t"; done
ln -sfn "$A/r_ac4z" r_ac4z; ln -sfn "$A/r_ac4zid" r_ac4zid; ln -sfn "$A/r_oc02id" r_oc02id
for s in scripts/turn_face.py; do ln -sf "$A/$s" "$s"; done
