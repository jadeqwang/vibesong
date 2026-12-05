#!/bin/bash
# z12.sh TAG [regions...] : r12 lean clone of face build u5A with out/TAG.glb (links only: build/TAG.glb, _look.json, _shots.json, _fit.npz, _eyepiv.npz), then tools/region.py 8x zooms (takes the GPU lock itself).
# LOOKJ=path overrides the look json. Default regions: temple temple2. Scores -> out/z12_TAG.log
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; T=$1; shift
ln -sf $PWD/hair3/out/$T.glb build/$T.glb; cp ${LOOKJ:-hair3/out/look8_u5A.json} build/${T}_look.json; cp build/u5A_shots.json build/${T}_shots.json
for s in fit.npz eyepiv.npz; do ln -sf $PWD/build/u5A_$s build/${T}_$s; done
export E21_PIV=$PWD/build/${T}_eyepiv.npz E21_TUCK=1 E21_FILL=1
for r in ${@:-temple temple2}; do REGZOOM=${RZ:-8} nice .venv/bin/python tools/region.py $T $r 2>&1 | grep -E "^$r|Error"; done | tee hair3/out/z12_$T.log
