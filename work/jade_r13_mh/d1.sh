#!/bin/bash
# d1.sh TAG [wrap args] : wrap test -> clay/texture eval views + overlay on the r2 turnaround (d/eval/TAG)
cd /home/jade/Documents/vibesong/work/jade_r13_mh; T=$1; shift
B=/home/jade/opt/blender-4.5.17-linux-x64/blender
$B -b build/jade_r13c.blend -P tools_d/wrap.py -- $T nohair "$@" 2>&1 | grep -E "^WRAP|Error|line [0-9]" | grep -v "handlers\|faceit\|arp_\|uvpack" | cut -c1-700
flock /tmp/vibesong-gpu.lock $B -b -P d/eval_head.py -- build/$T.glb d/eval/$T 2>&1 | grep -E "^EVAL"
