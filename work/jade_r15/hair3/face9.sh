#!/bin/bash
# face9.sh HAIR.blend TAG : r9 face-cell (q8) regression check. Clones face build q8 as build/TAG.* with JadeHair swapped (new files only: TAG.blend/.glb/_base.npz/_look.json/_shots.json), then the face metric (metric/run15.py takes the GPU lock itself)
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; HB=$1; T=$2; BL=~/opt/blender-4.5.17-linux-x64/blender
cp build/q8_look.json build/${T}_look.json; cp build/q8_shots.json build/${T}_shots.json
SAVE8=$PWD/build/$T.blend nice $BL -b build/q8.blend -P hair3/swap8.py -- $HB $PWD/build/$T.glb 2>&1 | grep -E "^SWAPPED|Error"
nice $BL -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "handlers\|faceit\|arp_\|uvpack"
.venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface" > hair3/out/face9_$T.log
