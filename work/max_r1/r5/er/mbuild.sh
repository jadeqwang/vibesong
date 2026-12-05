#!/bin/bash
# mbuild.sh TAG FROM "viewpaint args" [noside] : Max build = copy FROM fit state -> export_fit -> eyepaint -> viewpaint ARGS -> sidecard -> apply_fit -> export_base -> run15
cd /home/jade/Documents/vibesong/work/max_r1; T=$1; FR=$2; VP=$3
F='handlers\|faceit\|arp_\|uvpack'; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
[ "$FR" != "$T" ] && for f in fit.npz tex.png etex.png vis.npz; do cp build/${FR}_$f build/${T}_$f; done
flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/export_fit.py $T 2>&1 | grep -E "^EXPORT|Error|line [0-9]"
flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/eyepaint.py $T fresh eyes=1,0 2>&1 | grep -E "Error|line [0-9]"
[ -n "$EYETEX" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/eyetex.py $T 2>&1 | grep -E "^EYETEX|Error|line [0-9]"
[ -n "$EYEAUTH" ] && nice .venv/bin/python tools/eyeauth.py $T 2>&1 | grep -E "^EYEAUTH|Error|line [0-9]"
[ "$VP" != "none" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/viewpaint.py $T $VP 2>&1 | grep -E "Error|line [0-9]"
[ "$4" != "noside" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/sidecard.py $T 2>&1 | grep -E "Error|line [0-9]"
[ -n "$FEAT" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/featcard.py $T 2>&1 | grep -E "^FEATCARD .* cards|Error|line [0-9]"
[ -n "$NOSEUV" ] && [ -z "$NONOSE" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/nosepaint.py $T $NOSEARGS 2>&1 | grep -E "^NOSEPAINT|Error|line [0-9]"
[ -n "$DEDITHER" ] && nice .venv/bin/python tools/dedither.py $T $DEDITHER 2>&1 | grep -E "^DEDITHER|Error|line [0-9]"
[ -f build/${T}_unfold.npy ] && [ -z "$NOTEXFILL" ] && nice .venv/bin/python tools/texfill.py $T 2>&1 | grep -E "^TEXFILL|Error|line [0-9]"
[ -n "$EAR5" ] && [ -z "$ER_NOGHOST" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/er_ghostwipe.py $T $ER_GHOSTARGS 2>&1 | grep -E "^ERGHOST .* wiped|Error|line [0-9]"
[ -n "$EAR5" ] && [ -z "$ER_NOPAINT" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/er_earpaint.py $T $ER_PAINTARGS 2>&1 | grep -E "^EREARPAINT .* ear texels|Error|line [0-9]"
[ -n "$EAR5" ] && [ -f "${ER_EARGAIN:-none}" ] && nice .venv/bin/python tools/er_eargain.py apply $T 2>&1 | grep -E "^ERGAIN|Error|line [0-9]"
[ -n "$JAWUV" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/jawpaint.py $T $JAWPAINTARGS 2>&1 | grep -E "^JAWPAINT|Error|line [0-9]"
nice ~/opt/blender-4.5.17-linux-x64/blender -b build/m1.blend -P tools/apply_fit.py -- $T 2>&1 | grep -E "^APPLIED|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -f build/${T}_xkeys.npz ] && nice ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/add_xkeys.py -- $T 2>&1 | grep -E "^XKEYS|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -n "$JAWSUB" ] && nice ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/jawsub.py -- $T $JAWSUBARGS 2>&1 | grep -E "^JAWSUB|Error|line [0-9]" | cut -c1-400
nice ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
nice -n 10 .venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "$G" | cut -c1-250
