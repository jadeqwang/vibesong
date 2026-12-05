#!/bin/bash
# go.sh TAG [HAIR.blend] : fast loop. swap hair into the h4 scene -> out/TAG.glb -> Godot render at 5 views + zoom regions -> out/TAG_r/, sheets out/TAG_{over,pear,...}.jpg
cd /home/jade/Documents/vibesong/work/jade_r15/hair2; T=$1; HB=${2:-$PWD/hair.blend}
if [ "$HB" != "none" ]; then ~/opt/blender-4.5.17-linux-x64/blender -b ../build/h4.blend -P swap.py -- $HB $PWD/out/$T.glb 2>&1 | grep -E "^SWAPPED|Error|line [0-9]" | grep -v 'handlers\|faceit\|arp_\|uvpack'; fi
../godot/render.sh out/$T.glb shots.json out/${T}_r ../build/h4_look.json | grep -iE "error|fail|hair surface" | head -8
../.venv/bin/python sheet.py out/${T}_r out/$T 2>&1 | grep -v Warn
