#!/usr/bin/env bash
# half1 flag-off identity: current tree vs the pre-edit copies (out/dev/cast_r10/*.pre.js), + flag-on (--cast r10) 2D phase vs flag-off
set -euo pipefail
ENG=/home/jade/Documents/vibesong/engine; PY=$ENG/../.venv/bin/python; O=$ENG/out/dev/cast_r10/ident; cd $ENG; export TMPDIR=$ENG/out/dev/tmp
F="--show main --res 1280x720 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --art2d pl"
T="5.0 20.0 40.0 60.0 77.9 80.9 81.7 82.5 84.0 86.0"; st() { local d=$1; mkdir -p $d; echo $T | tr ' ' '\n' | sed "s#.*#&:$d/t&.png#" | paste -sd, -; }
node render.js $F --stills "$(st $O/h1_post)" 2>&1 | tail -1
node render.js $F --cast r10 --stills "$(st $O/h1_r10)" 2>&1 | tail -1
# pre-edit tree
FILES="src/core/voxfig.js src/scenes/act3/prebattle_props.js src/core/sprites.js render.js tools/models_shots.js src/core/heromodels/bench.js"
for f in $FILES; do cp $f $O/$(basename $f).cur; done
cp out/dev/cast_r10/voxfig.pre.js src/core/voxfig.js; cp out/dev/cast_r10/prebattle_props.pre.js src/scenes/act3/prebattle_props.js; cp out/dev/cast_r10/sprites.pre.js src/core/sprites.js
cp out/dev/cast_r10/render.pre.js render.js; cp out/dev/cast_r10/models_shots.pre.js tools/models_shots.js; cp out/dev/cast_r10/bench.pre.js src/core/heromodels/bench.js
node render.js $F --stills "$(st $O/h1_pre)" 2>&1 | tail -1 || true
for f in $FILES; do cp $O/$(basename $f).cur $f; done
echo "== flag-off post vs pre-edit"; $PY $ENG/out/review/chars3d_r7/body/pixdiff.py $O/h1_pre $O/h1_post
echo "== --cast r10 vs flag-off (t < 81.6 must be 0; the 3D heroes differ after)"; $PY $ENG/out/review/chars3d_r7/body/pixdiff.py $O/h1_post $O/h1_r10
