#!/bin/bash
# prep19.sh TAG [sculpt19 args, default do=nose; the sphere eyes (do=eyes,nose + EYEBAKE=1 ./build19.sh) are experimental and OFF] : r19 geometry prep = prep18 (fresh g6 fit, geoclean, profsil, ear unmoved) -> sculpt19 (sphere eyes, nostril membrane) -> earsculpt (ear relief)
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp; mkdir -p $TMPDIR   # r20: /tmp tmpfs is full, scratch on disk
cd /home/jade/Documents/vibesong/work/jade_r15; T=$1; shift
rm -f build/${T}_fit_pre19.npz build/${T}_fit_presculpt.npz build/${T}_occ.npz
NOEAR=1 ./prep18.sh $T
.venv/bin/python tools/sculpt19.py $T ${@:-do=nose} 2>&1 | grep -E "^SCULPT|Error|line [0-9]"
.venv/bin/python tools/mouthpoke.py $T 2>&1 | grep -E "^MOUTHPOKE|Error|line [0-9]"
[ -z "$NOEARSCULPT" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/earsculpt.py $T 2>&1 | grep -E "^EARSCULPT|Error|line [0-9]" | tail -3
