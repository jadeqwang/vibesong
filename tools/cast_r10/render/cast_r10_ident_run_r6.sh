#!/usr/bin/env bash
# r6 default-mode identity after the cast_r10 edits (same commands as models_r7 face_r8/ident_r8b.sh, r6 part)
set -euo pipefail
ENG=/home/jade/Documents/vibesong/engine; PY=$ENG/../.venv/bin/python; B=$ENG/out/review/chars3d_r7/body; O=$ENG/out/dev/cast_r10/ident/r6post; cd $ENG
export TMPDIR=$ENG/out/dev/tmp
R6="--fig native --figscale 1.3 --figres 2.5"; LOOK="--show main --res 1920x1080 --look k08b+cs"
mkdir -p $O
node render.js $LOOK $R6 --stills "101.5:$O/ctx_101.5.png,150.5:$O/ctx_150.5.png" 2>&1 | tail -1
$PY $B/ident_specs.py $O; node tools/models_shots.js $R6 --res 1000x1300 --bench $O/spec.json 2>&1 | grep -E "pageerror|Error|bench wrote" || true
echo "== r6 default vs pre"; $PY $B/pixdiff.py $B/work/ident/pre $O
