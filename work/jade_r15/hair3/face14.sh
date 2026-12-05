#!/bin/bash
# face14.sh TAG [HAIR.blend] [LOOK.json] : r13 face-cell check on r25dA: lean clone build/TAG.* (glb = hair3/out/TAG.glb, look, shots, fit, eyepiv links), hair-inclusive base npz from the hair swapped into build/r25dA.blend in memory,
# then metric/run15.py TAG (takes the GPU lock itself; never run two at once or with region.py: shared scratch). TAG must start with h13. -> hair3/out/face14_TAG.log
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; T=$1; BL=~/opt/blender-4.5.17-linux-x64/blender; case $T in h14x*) ;; *) echo "tag must start with h14x"; exit 1;; esac
HBL=${2:-$PWD/hair3/out/${T}_hair.blend}; mkdir -p $TMPDIR/h14x
[ -s hair3/out/$T.glb ] || nice $BL -b build/r25dA.blend -P hair3/swap8.py -- $HBL $PWD/hair3/out/$T.glb 2>&1 | grep -E "^SWAPPED"
ln -sf $PWD/hair3/out/$T.glb build/$T.glb; cp ${3:-build/r25dA_look.json} build/${T}_look.json; cp build/r25dA_shots.json build/${T}_shots.json
for s in fit.npz eyepiv.npz; do ln -sf $PWD/build/r25dA_$s build/${T}_$s; done
SAVE8=$TMPDIR/h14x/$T.blend nice $BL -b build/r25dA.blend -P hair3/swap8.py -- $HBL $TMPDIR/h14x/$T.glb 2>&1 | grep -E "Error"
nice $BL -b $TMPDIR/h14x/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "handlers\|faceit\|arp_\|uvpack"
rm -f $TMPDIR/h14x/$T.blend $TMPDIR/h14x/$T.glb
export E21_PIV=$PWD/build/r25dA_eyepiv.npz E21_TUCK=1 E21_FILL=1
nice .venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface" > hair3/out/face14_$T.log; grep -E "^head_" hair3/out/face14_$T.log | cut -c1-200
