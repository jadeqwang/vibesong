#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export TMPDIR=$PWD/tmp OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
src=$1
tag=$2
shift 2
b=$HOME/opt/blender-4.5.17-linux-x64/blender
nice -n 10 "$b" -t 3 -b build/"$src".blend --python-exit-code 2 -P profile/apply.py -- "$tag" "$@" > profile/"$tag"_build.log
.venv/bin/python tools/hat_clip.py build/"$tag"_raw.glb build/"$tag".glb
nice -n 10 "$b" -t 3 -b build/"$tag".blend --python-exit-code 2 -P tools/export_base.py -- "$PWD/build/${tag}_base.npz" > profile/"$tag"_export.log
cp build/o510_look.json build/"${tag}_look.json"
cp build/o510_shots.json build/"${tag}_shots.json"
cp build/o510_expr_shots.json build/"${tag}_expr_shots.json"
.venv/bin/python tools/shot_set.py "$tag" "$tag"
