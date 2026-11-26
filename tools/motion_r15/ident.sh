#!/usr/bin/env bash
# motion_r15 identity: stills for flag off, r10+pants, mix, mix0, mocapB, keyA, mix+phys r14 (no r15). Usage: ident.sh pre|post
set -uo pipefail
ENG=/home/jade/Documents/vibesong/engine; PY=$ENG/../.venv/bin/python; O=$ENG/out/dev/motion_r15/ident; cd $ENG; export TMPDIR=$ENG/out/dev/tmp
F="--show main --res 1280x720 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --art2d pl"
T="5.0 40.0 77.9 81.7 82.5 83.6 83.9 84.2 84.4 85.3 86.0"; st() { local d=$1; mkdir -p $d; echo $T | tr ' ' '\n' | sed "s#.*#&:$d/t&.png#" | paste -sd, -; }
W=$1
node render.js $F --stills "$(st $O/off_$W)" 2>&1 | tail -1
node render.js $F --cast r10 --pants v1 --stills "$(st $O/p1_$W)" 2>&1 | tail -1
node render.js $F --cast r10 --pants v1 --walk mix --stills "$(st $O/mix_$W)" 2>&1 | tail -1
node render.js $F --cast r10 --pants v1 --walk mix0 --stills "$(st $O/mix0_$W)" 2>&1 | tail -1
node render.js $F --cast r10 --pants v1 --walk mocapB --stills "$(st $O/mb_$W)" 2>&1 | tail -1
node render.js $F --cast r10 --pants v1 --walk keyA --stills "$(st $O/ka_$W)" 2>&1 | tail -1
node render.js $F --cast r10 --pants v1 --walk mix --phys r14 --stills "$(st $O/r14_$W)" 2>&1 | tail -1
if [ "$W" = post ]; then for k in off p1 mix mix0 mb ka r14; do echo "== $k: post vs pre"; $PY $ENG/out/review/chars3d_r7/body/pixdiff.py $O/${k}_pre $O/${k}_post; done; fi
