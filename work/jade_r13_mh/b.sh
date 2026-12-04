#!/bin/bash
# b.sh TAG [assemble flags, e.g. nohair] : r13b round: assemble from base/fitted_b.blend with tools_b, render quick shots, overlay on the concept -> godot/out/TAG/
cd /home/jade/Documents/vibesong/work/jade_r13_mh; T=$1; shift
/home/jade/opt/blender-4.5.17-linux-x64/blender -b base/fitted_b.blend -P tools_b/assemble.py -- $T "$@" 2>&1 | grep -E "EXPORTED|Error|Traceback|line [0-9]|rror|^LM"
python3 tools_b/gen_shots.py quick
godot/render.sh build/$T.glb godot/shots_quick_b.json godot/out/$T >/dev/null 2>&1
/home/jade/Documents/vibesong/.venv/bin/python tools_b/overlay.py godot/out/$T/face_front.png build/${T}_lm.json godot/out/$T/x
