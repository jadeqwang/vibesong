#!/bin/bash
S=/tmp/claude-1000/-home-jade-Documents-vibesong/4c005d46-bce8-4410-ae01-574970fca6a7/scratchpad; P=/home/jade/Documents/vibesong
TS="3 8 12.5 14.2 17 22 26 30 33 37 44 49.5 56 60 65 70.5 74.2 79.2 83 86 86.5 90 100 110 120 130 150 165 180"
mk(){ local d=$1; local l=""; for t in $TS; do l="$l,$t:$d/s_$t.png"; done; echo ${l#,}; }
export TMPDIR=$P/engine/out/dev/tmp; rm -rf $S/id; mkdir -p $S/id/base_off $S/id/work_off $S/id/work_on
A="--res 1280x720 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs"
(cd $S/base/engine && node render.js --show main --stills $(mk $S/id/base_off) $A 2>&1 | grep -i "error\|wrote" | tail -2)
(cd $P/engine && node render.js --show main --stills $(mk $S/id/work_off) $A 2>&1 | grep -i "error\|wrote" | tail -2)
(cd $P/engine && node render.js --show main --stills $(mk $S/id/work_on) $A --art2d pl 2>&1 | grep -i "error\|wrote" | tail -2)
cd $S/id; echo "== base_off vs work_off (flag off: core edits removed vs present)"; for t in $TS; do cmp -s base_off/s_$t.png work_off/s_$t.png && echo -n "$t=ok " || echo -n "$t=DIFF "; done; echo
echo "== work_off vs work_on (must be same for >= 83)"; for t in $TS; do cmp -s work_off/s_$t.png work_on/s_$t.png && echo -n "$t=same " || echo -n "$t=diff "; done; echo
