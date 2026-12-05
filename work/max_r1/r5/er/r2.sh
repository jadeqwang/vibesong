#!/bin/bash
# r2.sh TAG FROM "viewpaint args|none" [noside] : round-2 build. Copy FROM fit state -> geoclean (tongue, jaw underside) -> [PROFSIL=1: profile chin/neck outline]
# -> [GEO=script: extra geometry step(s), python tools/X.py TAG] -> mbuild.sh (export_fit, eyepaint, viewpaint, sidecard, apply_fit, export_base, run15)
cd /home/jade/Documents/vibesong/work/max_r1; T=$1; FR=$2
for f in fit.npz tex.png etex.png vis.npz; do cp build/${FR}_$f build/${T}_$f; done; rm -f build/${T}_fit_preclean.npz
[ -z "$NOCLEAN" ] && nice .venv/bin/python tools/geoclean.py $T 2>&1 | grep -E "GEOCLEAN|Error|line [0-9]"
[ -n "$PROFSIL" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/profsil.py $T iters=4 2>&1 | grep -E "PROFSIL iter 3|Error|line [0-9]"
for g in $GEO; do flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/$g.py $T 2>&1 | grep -E "^[A-Z]+ |Error|line [0-9]"; done
./r5/er/mbuild.sh $T $T "$3" $4
