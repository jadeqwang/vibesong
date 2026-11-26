#!/usr/bin/env bash
# pants_r12 identity WITHOUT touching the live tree (another agent renders from it): pre-edit copies run from a mirror engine
# (out/dev/pants_r12/mirror: src copy + pre files, everything else symlinked). Flag off and --cast r10: current vs pre.
set -euo pipefail
ENG=/home/jade/Documents/vibesong/engine; PY=$ENG/../.venv/bin/python; O=$ENG/out/dev/pants_r12/ident; MIR=$ENG/out/dev/pants_r12/mirror; export TMPDIR=$ENG/out/dev/tmp
F="--show main --res 1280x720 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --art2d pl"
T="5.0 40.0 77.9 81.7 82.5 83.6 83.9 84.2 84.4 85.3 86.0"; st() { local d=$1; mkdir -p $d; echo $T | tr ' ' '\n' | sed "s#.*#&:$d/t&.png#" | paste -sd, -; }
[ -n "${SKIPPOST:-}" ] || { cd $ENG; node render.js $F --stills "$(st $O/off_post)" 2>&1 | tail -1; node render.js $F --cast r10 --stills "$(st $O/r10_post)" 2>&1 | tail -1; }
cd $MIR; node render.js $F --stills "$(st $O/off_pre)" 2>&1 | tail -1; node render.js $F --cast r10 --stills "$(st $O/r10_pre)" 2>&1 | tail -1
echo "== flag off: post vs pre"; $PY $ENG/out/review/chars3d_r7/body/pixdiff.py $O/off_pre $O/off_post
echo "== --cast r10: post vs pre"; $PY $ENG/out/review/chars3d_r7/body/pixdiff.py $O/r10_pre $O/r10_post
