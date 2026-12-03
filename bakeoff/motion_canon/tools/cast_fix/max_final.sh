#!/usr/bin/env bash
# cast_fix mc2 (Max): final build + renders (bench, close, back) for max_proud_fix and max_heavyset_fix, then lag-compensated strap gaps.
set -e; cd "$(dirname "$0")/../.."; PY=/home/jade/Documents/vibesong/.venv/bin/python
for c in proud heavyset; do tools/cast_fix/max_build.sh max_${c}_fix sets/max_$c.json 2>&1 | grep -E "hinge Right|taut max|ERROR|^\|" || true; done
for c in max_proud_fix max_heavyset_fix; do
  tools/render_cand.sh $c; $PY tools/cast_fix/max_close.py $c; tools/cast_fix/max_render_close.sh $c
  $PY tools/cast_fix/max_close.py $c --name back --az 150; CAM=back tools/cast_fix/max_render_close.sh $c
done
for c in max_proud_fix max_proud; do
  tools/cast_fix/max_qa_gaps.sh $c > /dev/null 2>&1 || true
  (cd godot; PLAYTHRU_STRAP_DEBUG=lag flock /tmp/vibesong-gpu.lock timeout 900 ../tools/godotw.sh --path . --resolution 320x180 --fixed-fps 30 -- \
     --run run_${c}_qg.json --fps 30 2>&1 | grep "anchor gaps" > ../out/cf_mc2/max/laggaps_$c.txt) || true
done
ls -la out/r_max_*_fix/
