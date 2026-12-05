#!/bin/bash
# face12.sh TAG : r12 face-cell check on u5A: out/TAG_hair.blend swapped into build/u5A.blend (memory) -> hair-inclusive base npz build/TAG_base.npz (the blend is not kept), then metric/run15.py TAG
# (takes the GPU lock itself; never run together with z12.sh / region.py: shared scratch). Needs z12.sh TAG first (glb link + look + shots). -> out/face12_TAG.log
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; T=$1; BL=~/opt/blender-4.5.17-linux-x64/blender
[ -e build/$T.glb ] || { ln -sf $PWD/hair3/out/$T.glb build/$T.glb; cp ${LOOKJ:-hair3/out/look8_u5A.json} build/${T}_look.json; cp build/u5A_shots.json build/${T}_shots.json; }
SAVE8=$TMPDIR/r12_hair/$T.blend nice $BL -b build/u5A.blend -P hair3/swap8.py -- ${HB:-$PWD/hair3/out/${T}_hair.blend} $TMPDIR/r12_hair/$T.glb 2>&1 | grep -E "Error"
nice $BL -b $TMPDIR/r12_hair/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "handlers\|faceit\|arp_\|uvpack"
rm -f $TMPDIR/r12_hair/$T.blend $TMPDIR/r12_hair/$T.glb
export E21_PIV=$PWD/build/u5A_eyepiv.npz E21_TUCK=1 E21_FILL=1
nice .venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface" > hair3/out/face12_$T.log; grep -E "^head_" hair3/out/face12_$T.log | cut -c1-200
