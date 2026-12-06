#!/bin/bash
# tmp/p9/step.sh (copy) (copy of o7n/step.sh, logs in tmp/o8) SRC TAG SCRIPT.py [args..] : one Blender step on build/SRC.blend -> TAG (hat clips, base export, look from SRC); nv.sh eval unless NOEVAL
set -eu; cd /home/jade/Documents/vibesong/work/charlie_r1; export TMPDIR=$PWD/tmp OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2; B=~/opt/blender-4.5.17-linux-x64/blender
S=$1; T=$2; SC=$3; shift 3
nice -n 10 $B -t 3 -b build/$S.blend --python-exit-code 2 -P $SC -- $T "$@" > tmp/p9/${T}_build.log 2>&1; grep -E "^[A-Z]+ |Error" tmp/p9/${T}_build.log | grep -v INFO || true
.venv/bin/python tools/hat_clip.py build/${T}_raw.glb build/$T.glb
nice -n 10 $B -t 3 -b build/$T.blend --python-exit-code 2 -P tools/export_base.py -- "$PWD/build/${T}_base.npz" > tmp/p9/${T}_export.log 2>&1
cp build/${S}_look.json build/${T}_look.json
[ -n "${NOEVAL:-}" ] || tmp/o6/nv.sh $T $T
