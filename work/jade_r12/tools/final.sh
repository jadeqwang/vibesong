#!/bin/bash
# Final build + renders for the review page. usage: final.sh  (takes the GPU lock per step)
set -e; V=/home/jade/Documents/vibesong; R=$V/work/jade_r12; cd $V
.venv/bin/python $R/tools/paint_face.py
/home/jade/opt/blender-4.5.17-linux-x64/blender -b $R/base/base_prep.blend --python $R/tools/assemble.py -- jade_r12 2>&1 | grep -iE "EXPORTED|Error|Traceback"
cd $R; godot/render.sh build/jade_r12.glb godot/shots_final.json godot/out/final_b
cd $V; .venv/bin/python $R/tools/sheet2.py $R/godot/out/final_b | tail -1
cp $R/build/jade_r12.glb $R/animtest/char.glb
sed -i 's#^\$V/.venv/bin/python \$D/fix_hands.py.*#cp $D/char.glb $D/char_fixed.glb   \# warp bug fixed upstream; fix_hands.py no longer needed#' $R/animtest/retarget.sh
cd $R/animtest; ./retarget.sh; ./batch.sh
echo FINAL_DONE
