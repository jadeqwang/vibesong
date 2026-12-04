#!/bin/bash
# d2.sh TAG [wrap args] : r13d round = wrap (from build/jade_r13c.blend) -> bake face colour -> Godot film-look renders at the r2 framing -> overlay sheet vs r2 (godot_d/out/TAG/ov_sheet_tex.jpg)
cd /home/jade/Documents/vibesong/work/jade_r13_mh; T=$1; shift
B=/home/jade/opt/blender-4.5.17-linux-x64/blender; F='handlers\|faceit\|arp_\|uvpack'
$B -b build/jade_r13c.blend -P tools_d/wrap.py -- $T noexport "$@" 2>&1 | grep -E "^WRAP(PED| lip| follow| dist)|Error|line [0-9]" | grep -v "$F" | cut -c1-500
$B -b build/$T.blend -P tools_d/post.py -- $T "$@" 2>&1 | grep -E "^POST|Error|line [0-9]" | grep -v "$F" | cut -c1-500
$B -b build/$T.blend -P tools_d/bake_face.py -- $T 2>&1 | grep -E "^BAKE|Error|line [0-9]" | grep -v "$F" | cut -c1-300
godot_d/render.sh build/$T.glb ${SHOTS:-godot_d/shots_d.json} godot_d/out/$T ${LOOK:-godot_d/look_d.json} > godot_d/out/$T.log 2>&1
/home/jade/Documents/vibesong/.venv/bin/python d/ov.py godot_d/out/$T tex
