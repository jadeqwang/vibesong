#!/bin/bash
# build19_ear.sh TAG [earsculpt args] : r19 ear build = prep18 (no earplace) -> earsculpt -> build17 (hair round 5 f13 snapshots) -> ear region scores.
# SCULPT=0 skips earsculpt, EARAO=0 keeps the r18 per-vertex ear paint (both together = the j6 recipe with f13 hair: the baseline).
cd /home/jade/Documents/vibesong/work/jade_r15; T=$1; shift
NOEAR=1 ./prep18.sh $T
[ "$SCULPT" != "0" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/earsculpt.py $T "$@" 2>&1 | grep -E "^EARSCULPT|Error|line [0-9]"
HAIRLOOK=$PWD/build/hair3_look_snap_f13.json HAIRBLEND=$PWD/build/hair3_snap_f13.blend ./build17.sh $T eyes=1,0 closedcards
for r in ear ear2 pear; do .venv/bin/python tools/region.py $T $r 2>&1 | grep -E "core lpips|Error|line [0-9]"; done
