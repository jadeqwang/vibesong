#!/bin/bash
# build.sh TAG : fit state build/TAG_fit.npz -> textures + build/TAG.blend/.glb -> metric (Godot at the fit's cameras) -> metric/out/TAG/
cd /home/jade/Documents/vibesong/work/jade_r15; T=$1
F='handlers\|faceit\|arp_\|uvpack'
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/export_fit.py $T 2>&1 | grep -E "^EXPORT|Error|line [0-9]"
~/opt/blender-4.5.17-linux-x64/blender -b ../jade_r13_mh/build/jade_r13d.blend -P tools/apply_fit.py -- $T $2 $3 2>&1 | grep -E "^APPLIED|Error|line [0-9]" | grep -v "$F" | cut -c1-400
~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
.venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface"
