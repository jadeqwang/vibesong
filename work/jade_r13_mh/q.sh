#!/bin/bash
# q.sh TAG [BASE] [assemble flags...] : assemble + render quick sheet -> godot/out/TAG/sheet.jpg
cd /home/jade/Documents/vibesong/work/jade_r13_mh; T=$1; BASE=${2:-base/mh0.blend}; shift; shift
/home/jade/opt/blender-4.5.17-linux-x64/blender -b $BASE -P tools/assemble.py -- $T dev "$@" 2>&1 | grep -E "EXPORTED|Error|Traceback|line |PAINT_OK|rror|MEASURE"
cd godot && ./render.sh ../build/$T.glb ${SHOTS:-shots_q.json} out/$T && cd out/$T && montage front.png q34.png side.png /home/jade/Documents/vibesong/docs/pages/jade_char_local/media/ref_h2_face_front.jpg smile.png open.png blink.png /home/jade/Documents/vibesong/docs/pages/jade_char_local/media/ref_h2_face_q34.jpg -tile 4x2 -geometry 480x480+2+2 sheet.jpg
