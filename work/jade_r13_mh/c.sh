#!/bin/bash
# b.sh TAG [assemble flags, e.g. nohair] : r13c round: assemble from base/fitted_b.blend with tools_c, render quick shots, overlay on the concept -> godot/out/TAG/
cd /home/jade/Documents/vibesong/work/jade_r13_mh; T=$1; shift
/home/jade/opt/blender-4.5.17-linux-x64/blender -b base/fitted_b.blend -P tools_c/assemble.py -- $T "$@" 2>&1 | grep -E "PROF|EXPORTED|Error|Traceback|line [0-9]|rror|^LM"
python3 tools_c/gen_shots.py quick
godot/render.sh build/$T.glb godot/shots_quick_c.json godot/out/$T >/dev/null 2>&1
/home/jade/Documents/vibesong/.venv/bin/python tools_c/overlay.py godot/out/$T/face_front.png build/${T}_lm.json godot/out/$T/x
REF=ref2_crop.png /home/jade/Documents/vibesong/.venv/bin/python tools_c/overlay.py godot/out/$T/face_front.png build/${T}_lm.json godot/out/$T/x2
REF=ref2_surp.png /home/jade/Documents/vibesong/.venv/bin/python tools_c/overlay.py godot/out/$T/expr_surprised.png build/${T}_lm.json godot/out/$T/xs
