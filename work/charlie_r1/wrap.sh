#!/bin/bash
set -eu
cd "$(dirname "$0")"
B=~/opt/blender-4.5.17-linux-x64/blender
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
nice -n 10 "$B" -b ../max_r1/r13/build/max_r13c.blend --python-exit-code 2 -P tools_d/wrap.py -- wrap noexport > log/wrap/mesh.log 2>&1
nice -n 10 "$B" -b build/wrap.blend --python-exit-code 2 -P tools_d/bake_face.py -- wrap 2048 > log/wrap/bake.log 2>&1
nice -n 10 "$B" -b build/wrap.blend --python-exit-code 2 -P tools/export_base.py -- "$PWD/build/r13d_base.npz" > log/wrap/export.log 2>&1
godot/render.sh build/wrap.glb log/wrap/shots0.json log/wrap godot/look_d.json > log/wrap/front.log 2>&1
./gpu.sh .venv/bin/python metric/run.py wrap build/r13d_base.npz build/wrap.glb log/wrap/front0.png > log/wrap/cameras.log 2>&1
cp metric/out/wrap/att.npz build/r13d_att.npz
