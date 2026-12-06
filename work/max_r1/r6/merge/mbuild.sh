#!/bin/bash
# mbuild.sh TAG FROM "viewpaint args" [noside] : Max build = copy FROM fit state -> export_fit -> eyepaint -> viewpaint ARGS -> sidecard -> apply_fit -> export_base -> run15
cd /home/jade/Documents/vibesong/work/max_r1; T=$1; FR=$2; VP=$3; PY=".venv/bin/python r5/nz/nzrun.py"
F='handlers\|faceit\|arp_\|uvpack'; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
[ "$FR" != "$T" ] && for f in fit.npz tex.png etex.png vis.npz; do cp build/${FR}_$f build/${T}_$f; done
flock /tmp/vibesong-gpu.lock nice -n 10 $PY tools/export_fit.py $T 2>&1 | grep -E "^EXPORT|Error|line [0-9]"
flock /tmp/vibesong-gpu.lock nice -n 10 $PY tools/eyepaint.py $T fresh eyes=1,0 2>&1 | grep -E "Error|line [0-9]"
[ -n "$EYETEX" ] && flock /tmp/vibesong-gpu.lock nice -n 10 $PY tools/eyetex.py $T 2>&1 | grep -E "^EYETEX|Error|line [0-9]"
[ -n "$EYEAUTH" ] && nice $PY tools/eyeauth.py $T 2>&1 | grep -E "^EYEAUTH|Error|line [0-9]"
[ "$VP" != "none" ] && flock /tmp/vibesong-gpu.lock nice -n 10 $PY tools/viewpaint.py $T $VP 2>&1 | grep -E "Error|line [0-9]"
[ "$4" != "noside" ] && flock /tmp/vibesong-gpu.lock nice -n 10 $PY tools/sidecard.py $T 2>&1 | grep -E "Error|line [0-9]"
[ -n "$FEAT" ] && flock /tmp/vibesong-gpu.lock nice -n 10 $PY tools/featcard.py $T 2>&1 | grep -E "^FEATCARD .* cards|Error|line [0-9]"
[ -n "$NOSEUV" ] && [ -z "$NONOSE" ] && flock /tmp/vibesong-gpu.lock nice -n 10 $PY tools/nosepaint.py $T $NOSEARGS 2>&1 | grep -E "^NOSEPAINT|Error|line [0-9]"
[ -n "$DEDITHER" ] && nice $PY tools/dedither.py $T $DEDITHER 2>&1 | grep -E "^DEDITHER|Error|line [0-9]"
[ -f build/${T}_unfold.npy ] && [ -z "$NOTEXFILL" ] && nice $PY tools/texfill.py $T 2>&1 | grep -E "^TEXFILL|Error|line [0-9]"
[ -n "$EAR5" ] && [ -z "$ER_NOGHOST" ] && flock /tmp/vibesong-gpu.lock nice -n 10 $PY tools/er_ghostwipe.py $T 2>&1 | grep -E "^ER|Error|line [0-9]"   # r5 er
[ -n "$EAR5" ] && flock /tmp/vibesong-gpu.lock nice -n 10 $PY tools/er_earpaint.py $T 2>&1 | grep -E "^ER|Error|line [0-9]"   # r5 er
[ -n "$EARX6" ] && [ -n "$EARX6DS" ] && flock /tmp/vibesong-gpu.lock nice -n 10 $PY tools/x6_despeck.py $T $EARX6DS 2>&1 | grep -E "^X6DESPECK|Error|line [0-9]"   # r6 x: dark marks/hatch round the moved ear -> local skin tone
[ -n "$JAWUV" ] && flock /tmp/vibesong-gpu.lock nice -n 10 $PY tools/jawpaint.py $T $JAWPAINTARGS 2>&1 | grep -E "^JAWPAINT|Error|line [0-9]"
[ -n "$NOSE5" ] && flock /tmp/vibesong-gpu.lock nice -n 10 $PY tools/nz_nosepaint.py $T $NOSE5PAINT 2>&1 | grep -E "^NZPAINT|Error|line [0-9]"
[ -n "$MOUTH5" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python $([ -n "$LIP5" ] && [ -n "$LPOC$LPSL" ] && { [ -n "$MOUTH6DIL" ] && echo r6/m/lp_opencard6.py || echo tools/lp_opencard.py; } || { [ -n "$MOUTH6DIL" ] && echo r6/m/mo_opencard6.py || echo tools/mo_opencard.py; }) $T 2>&1 | grep -E "^MO|Error|line [0-9]"   # r5 mo
[ -n "$LIP5" ] && [ -n "$LPSW" ] && nice .venv/bin/python tools/lp_swatch.py $T 2>&1 | grep -E "^LP|Error|line [0-9]"   # r5 lp: parting swatch texels
[ -n "$MOUTH6CLEAN" ] && nice .venv/bin/python r6/m/cornerclean.py $T $MOUTH6CLEAN 2>&1 | grep -E "^MOUTH6|Error|line [0-9]"   # r6 m: lip-corner speckle texels -> inpaint
[ -n "$NECK6" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python r6/s/neckclean.py $T $NECK6_ARGS 2>&1 | grep -E "^NECKCLEAN|Error|line [0-9]"   # r6 s: neck band low-pass (drawn collar marks)
[ -n "$SKIN6" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python r6/s/templeclean.py $T $SKIN6_ARGS 2>&1 | grep -E "^TEMPLECLEAN|Error|line [0-9]"   # r6 s: drawn-hair marks on forehead/temples
[ -n "$GUTTER6" ] && nice -n 10 .venv/bin/python r6/s/gutterfill.py $T $GUTTER6_ARGS 2>&1 | grep -E "^GUTTERFILL|Error|line [0-9]"   # r6 s: fill atlas gutter (black blobs bleed via mipmaps)
nice ~/opt/blender-4.5.17-linux-x64/blender -b build/m1.blend -P tools/apply_fit.py -- $T 2>&1 | grep -E "^APPLIED|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -n "$LIP5" ] && nice ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/lp_bagsnap.py -- $T $LP_SNAP 2>&1 | grep -E "^LP|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r5 lp: mouth-bag polys seen through culled lip folds
[ -n "$MOUTH5" ] && nice ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/mo_mouth.py -- $T $MO_ARGS 2>&1 | grep -E "^MO|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r5 mo
[ -f build/${T}_xkeys.npz ] && nice ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/add_xkeys.py -- $T 2>&1 | grep -E "^XKEYS|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -n "$JAWSUB" ] && nice ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/jawsub.py -- $T $JAWSUBARGS 2>&1 | grep -E "^JAWSUB|Error|line [0-9]" | cut -c1-400
[ -n "$FACET5" ] && nice ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/fc_fair.py -- $T ${FC_ARGS:-mid=0 prof=$PWD/build/fc_prof3.npz} 2>&1 | grep -E "^FCFAIR|Error|line [0-9]" | cut -c1-600   # r5 fc
nice ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
nice -n 10 .venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "$G" | cut -c1-250
