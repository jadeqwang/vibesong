#!/bin/sh
# rv.sh BLEND_OR_GLB TAG : full + head + head-without-graft sheets -> views/s_TAG.png
B=~/opt/blender-4.5.17-linux-x64/blender; P=/home/jade/Documents/vibesong/.venv/bin/python; cd /home/jade/Documents/vibesong/bakeoff/act3_jade
flock /tmp/vibesong-gpu.lock sh -c "$B -b --python tools/views.py -- $1 views/$2 --res 420 > /dev/null 2>&1; $B -b --python tools/views.py -- $1 views/$2h --crop 1.05 1.65 --res 520 > /dev/null 2>&1; $B -b --python tools/views.py -- $1 views/$2b --crop 1.30 1.65 --res 420 --hide hair_down > /dev/null 2>&1"
$P tools/sheet.py views/s_$2.png views/$2_front.png views/$2_q34.png views/$2_side.png views/$2_back.png views/$2h_front.png views/$2h_q34.png views/$2h_side.png views/$2h_back.png views/$2b_q34.png views/$2b_side.png views/$2b_back.png --rows 3
