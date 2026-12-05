#!/bin/bash
set -eu
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
./gpu.sh .venv/bin/python -u tools/fit.py c1 iters=500 res=640 lr_eye=0 lr_gaze=.0005 lr_geo=.00009 > log/c1_fit.log 2>&1
sleep 3
./gpu.sh .venv/bin/python -u tools/fit.py c2 init=c1 iters=420 res=896 lr_eye=0 lr_gaze=.00025 lr_geo=.000035 lr_tex=.009 > log/c2_fit.log 2>&1
sleep 3
./gpu.sh .venv/bin/python -u tools/fit.py c3 init=c2 iters=410 res=1024 tex_scale=1 geo=0 cam=0 sh=0 lr_eye=0 lr_gaze=0 lr_tex=.008 > log/c3_fit.log 2>&1
./build_fit.sh c3
