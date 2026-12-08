#!/bin/bash
# bones-only re-dump (post-spring poses) for out/pen_<clip>_on, then penetration.py vs springs-off
cd "$(dirname "$0")"; P=/home/jade/Documents/vibesong/.venv/bin/python
for c in run spin dance; do
  nf=$(python3 -c "import json,math;c=json.load(open('cfg/$c.json'));print(int(math.floor((c['t1']-c['t0'])*c['fps']+1e-6)))")
  o=out/pen_${c}_on; mkdir -p $o
  ../../../../tools/collab/gpu_yield.sh ./godot_run.sh anim/$c.glb cfg/${c}_bones.json $o 0 $nf spring | grep -E "done|ERROR" | tr '\n' ' '; echo " [bones $c]"
  $P penetration.py anim/$c.glb $o; $P penetration.py anim/$c.glb out/${c}_off
done
