#!/bin/bash
# make_final.sh : regenerate hair2/hair.blend on face build m38 (gen.py + params_final.txt + calib correction corr_c2.npz), render + score (out/fin_*).
# Needs out/refmask.npz (refmask.py), out/backcam.json (fitback2.py), out/fringe_tips.json (fringe_tips.py) - all in hair2/out.
# If the face build changes the head or build/m38_shots.json: BASE=mNN (and lib.py's shots file), re-run fitback2 + calibration:
#   ./go.sh x0 $(cat params_final.txt); ../.venv/bin/python calib.py out/x0_fields.npz out/x0_r corr_new.npz none 0.6  (then a 2nd pass with prev=corr_new, gain .5)
cd /home/jade/Documents/vibesong/work/max_r1/hair2
./go.sh fin $(cat params_final.txt) corr=$PWD/corr_c2.npz && cp out/fin_hair.blend hair.blend && echo "hair.blend updated"
