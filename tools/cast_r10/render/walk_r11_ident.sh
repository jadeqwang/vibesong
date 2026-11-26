#!/usr/bin/env bash
# walk_r11 identity: flag off and --cast r10 (no --walk / --skin), current tree vs the pre-edit copies (out/dev/walk_r11/*.pre.*)
set -euo pipefail
ENG=/home/jade/Documents/vibesong/engine; PY=$ENG/../.venv/bin/python; O=$ENG/out/dev/walk_r11/ident; cd $ENG; export TMPDIR=$ENG/out/dev/tmp
F="--show main --res 1280x720 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --art2d pl"
T="5.0 40.0 77.9 81.7 82.5 83.9 84.6 86.0"; st() { local d=$1; mkdir -p $d; echo $T | tr ' ' '\n' | sed "s#.*#&:$d/t&.png#" | paste -sd, -; }
node render.js $F --stills "$(st $O/off_post)" 2>&1 | tail -1
node render.js $F --cast r10 --stills "$(st $O/r10_post)" 2>&1 | tail -1
P=out/dev/walk_r11
cp src/scenes/act3/turn.js $O/turn.cur; cp render.js $O/render.cur; cp src/core/heromodels/cast_r10.js $O/cast_r10.cur
trap 'cp $O/turn.cur src/scenes/act3/turn.js; cp $O/render.cur render.js; cp $O/cast_r10.cur src/core/heromodels/cast_r10.js' EXIT
cp $P/turn.pre.js src/scenes/act3/turn.js; cp $P/render.pre.js render.js; cp $P/cast_r10.pre.js src/core/heromodels/cast_r10.js
node render.js $F --stills "$(st $O/off_pre)" 2>&1 | tail -1
node render.js $F --cast r10 --stills "$(st $O/r10_pre)" 2>&1 | tail -1
cp $O/turn.cur src/scenes/act3/turn.js; cp $O/render.cur render.js; cp $O/cast_r10.cur src/core/heromodels/cast_r10.js
echo "== flag off: post vs pre"; $PY $ENG/out/review/chars3d_r7/body/pixdiff.py $O/off_pre $O/off_post
echo "== --cast r10: post vs pre"; $PY $ENG/out/review/chars3d_r7/body/pixdiff.py $O/r10_pre $O/r10_post
