#!/bin/bash
# final.sh : base -> fit -> assemble jade_r13mh -> Godot shots_final -> sheet -> publish media + glb for the 3D viewer
set -e; V=/home/jade/Documents/vibesong; R=$V/work/jade_r13_mh; B=/home/jade/opt/blender-4.5.17-linux-x64/blender; cd $R
if [ "$1" != "nobase" ]; then
$B -b --offline-mode -P tools/build_base.py -- base/cfg1.json $R/base/mh1.blend 2>&1 | grep -E "MISSING|SAVED|Error|Traceback"
$B -b ../jade_r12/build/jade_r12.blend -P tools/fit_body.py -- base/fitted.blend 2>&1 | grep -E "SAVED|Error|Traceback" | cut -c1-60
fi
python3 tools/gen_shots.py
$B -b base/fitted.blend -P tools/assemble.py -- jade_r13mh 2>&1 | grep -E "EXPORTED|Error|Traceback|line [0-9]"
godot/render.sh build/jade_r13mh.glb godot/shots_final.json godot/out/final
$V/.venv/bin/python tools/sheet_final.py godot/out/final | tail -1
tools/publish_media.sh godot/out/final 2>&1 | tail -3
cp build/jade_r13mh.glb $V/docs/pages/jade_char_local/media/3d/jade_r13mh.glb
echo FINAL_DONE
