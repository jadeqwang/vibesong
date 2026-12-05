#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
src=$1;tag=$2;shift 2
b=$HOME/opt/blender-4.5.17-linux-x64/blender
export TMPDIR=$PWD/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
nice -n 10 "$b" -b -t 3 build/"$src".blend --python-exit-code 2 -P finish/apply.py -- "$tag" "$@" > finish/"$tag"_build.log
.venv/bin/python tools/hat_clip.py build/"${tag}_raw.glb" build/"$tag".glb
nice -n 10 "$b" -b -t 3 build/"$tag".blend --python-exit-code 2 -P tools/export_base.py -- "$PWD/build/${tag}_base.npz" > finish/"$tag"_export.log
for f in look shots expr_shots extra_shots;do cp build/"${src}_${f}.json" build/"${tag}_${f}.json";done
rm build/"${tag}_raw.glb"
