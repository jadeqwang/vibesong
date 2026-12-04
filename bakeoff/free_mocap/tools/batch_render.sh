#!/bin/bash
# free_mocap: render every compare panel json given (render/<id>/p<k>.json) whose frame dir is missing/short, inside ONE GPU-lock
# acquisition (fewer lock round-trips than compare.py's per-panel lock). Then run compare.py SPEC --stack-only.
#   flock /tmp/vibesong-gpu.lock bakeoff/free_mocap/tools/batch_render.sh render/a/p0.json render/a/p1.json ...
H=$(cd "$(dirname "$0")/.." && pwd); BL=/home/jade/opt/blender-4.5.17-linux-x64/blender
for j in "$@"; do d=${j%.json}
  need=$(python3 -c "import json;p=json.load(open('$j'));print(int(round((p['t'][1]-p['t'][0])*p['fps'])))")
  have=$(ls $d/f*.jpg 2>/dev/null | wc -l)
  [ "$have" -ge "$need" ] && { echo "SKIP $j ($have)"; continue; }
  rm -f $d/*.jpg; $BL -b --factory-startup --python $H/tools/render_cmp.py -- $j 2>&1 | grep RENDER_CMP || echo "FAIL $j"
done
