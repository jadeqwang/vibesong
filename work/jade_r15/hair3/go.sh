#!/bin/bash
# go.sh TAG [k=v ...] : gen.py -> out/TAG_hair.blend -> swap into build/h9.blend (memory) -> out/TAG.glb -> Godot shots -> out/TAG_r/ -> sheets + IoU
# GEN=0 skips generation (uses HB=path or out/TAG_hair.blend). render.sh takes the GPU lock itself.
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; T=$1; shift; B=~/opt/blender-4.5.17-linux-x64/blender; F='handlers\|faceit\|arp_\|uvpack'
[ "$GEN" != "0" ] && $B -b -P gen.py -- $T "$@" 2>&1 | grep -E "^GEN|^EARPUSH|^  File \"/home/jade/Documents|Error:" | grep -v "$F"
HB=${HB:-$PWD/out/${T}_hair.blend}
$B -b ../build/${BASE:-j2}.blend -P ${SWAP:-swap.py} -- $HB $PWD/out/$T.glb 2>&1 | grep -E "^SWAPPED|Error|line [0-9]" | grep -v "$F"
${GD:-godot}/render.sh out/$T.glb ${SHOTS:-shots.json} out/${T}_r ${LOOK:-look.json} | grep -iE "error|fail|hair surface" | head -8
../.venv/bin/python sheet.py out/${T}_r out/$T 2>&1 | grep -v Warn
