#!/bin/bash
# prep18.sh TAG [earplace args] : r18 geometry prep on a fresh copy of the g6 fit: geoclean (tongue + jaw underside) -> profsil (chin / underside / neck outline) -> earplace.
# Then build with: HAIRLOOK=$PWD/build/hair3_look_snap.json HAIRBLEND=$PWD/build/hair3_snap.blend ./build17.sh TAG eyes=1,0
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp; mkdir -p $TMPDIR   # r20: /tmp tmpfs is full, scratch on disk
cd /home/jade/Documents/vibesong/work/jade_r15; T=$1; shift
for f in fit.npz tex.png etex.png vis.npz xkeys.npz expr_shots.json; do cp build/g6_$f build/${T}_$f; done; rm -f build/${T}_fit_preclean.npz
.venv/bin/python tools/geoclean.py $T | grep -E "GEOCLEAN|Error"
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/profsil.py $T iters=4 2>&1 | grep -E "PROFSIL iter 3|Error|line [0-9]"
cp build/${T}_fit.npz build/${T}_fit_preear.npz
if [ -z "$NOEAR" ]; then flock /tmp/vibesong-gpu.lock .venv/bin/python tools/earplace.py $T "$@" 2>&1 | grep -E "EARPLACE|Error|line [0-9]"; fi
