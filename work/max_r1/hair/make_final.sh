#!/bin/bash
# make_final.sh : regenerate hair.blend from the drawings + current cameras (gen.py with params_final.txt + calib correction corr_k3.npz), then render/score.
# If the face build changes m1's head or metric/out/m1/shots.json, re-run calibration: ./go.sh x0 $(cat params_final.txt); ../.venv/bin/python calib.py out/x0_fields.npz out/x0_r corr_new.npz none 0.6; then use corr=$PWD/corr_new.npz
cd /home/jade/Documents/vibesong/work/max_r1/hair
./go.sh fin $(cat params_final.txt) corr=$PWD/corr_k3.npz && cp out/fin_hair.blend hair.blend && echo "hair.blend updated"
