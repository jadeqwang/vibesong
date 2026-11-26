#!/usr/bin/env bash
# walk_mocapB identity: two mirror trees from ONE src snapshot (mirror/post = with the mocapB hooks, mirror/pre = the same snapshot
# with every '(walk_mocapB)' line removed + mocapB.js deleted), so agent (a)'s concurrent edits can't skew it. Flag off,
# --cast r10, --cast r10 --pants v1: 11 stills each, pre vs post.
set -uo pipefail
ENG=/home/jade/Documents/vibesong/engine; PY=$ENG/../.venv/bin/python; O=$ENG/out/dev/mocap_r12/ident; M=$ENG/out/dev/mocap_r12/mirror; export TMPDIR=$ENG/out/dev/tmp
F="--show main --res 1280x720 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --art2d pl"
T="5.0 40.0 77.9 81.7 82.5 83.6 83.9 84.2 84.8 85.3 86.0"; st() { local d=$1; mkdir -p $d; echo $T | tr ' ' '\n' | sed "s#.*#&:$d/t&.png#" | paste -sd, -; }
for side in pre post; do cd $M/$side
  node render.js $F --stills "$(st $O/off_$side)" 2>&1 | tail -1
  node render.js $F --cast r10 --stills "$(st $O/r10_$side)" 2>&1 | tail -1
  node render.js $F --cast r10 --pants v1 --stills "$(st $O/p1_$side)" 2>&1 | tail -1
done
for k in off r10 p1; do echo "== $k: pre vs post"; $PY $ENG/out/review/chars3d_r7/body/pixdiff.py $O/${k}_pre $O/${k}_post; done
