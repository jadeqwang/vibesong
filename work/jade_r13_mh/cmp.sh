#!/bin/bash
# cmp.sh TAG BASE [flags]: assemble + quick final-framing shots + 3-way sheet (concept | r12 04b | r13) -> godot/out/TAG/cmp.jpg
cd /home/jade/Documents/vibesong/work/jade_r13_mh; T=$1; BASE=$2; shift; shift
M=/home/jade/Documents/vibesong/docs/pages/jade_char_local/media
SH=shots_quick.json; [[ " $* " == *" dev "* ]] && SH=shots_quick_dev.json
/home/jade/opt/blender-4.5.17-linux-x64/blender -b $BASE -P tools/assemble.py -- $T "$@" 2>&1 | grep -E "EXPORTED|Error|Traceback|line [0-9]|rror"
cd godot && ./render.sh ../build/$T.glb $SH out/$T && cd out/$T && montage $M/ref_h2_face_front.jpg $M/face_front.jpg face_front.png $M/ref_h2_face_q34.jpg $M/face_q34.jpg face_q34.png expr_smile.png expr_sing.png expr_blink.png -tile 3x3 -geometry 560x560+2+2 cmp.jpg
