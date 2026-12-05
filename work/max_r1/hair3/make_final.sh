#!/bin/bash
# make_final.sh : regenerate hair3/hair.blend on face build m51 (gen.py + params_final3.txt + hair2 calib correction corr_c2.npz), render + score (out/fin_*).
# Needs out/refmask.npz (refmask.py), out/backcam.json (fitback2.py), out/fringe_tips.json (fringe_tips.py) - all in hair3/out (copied from hair2).
# Optional (off in the delivery): out/sil_tips.json (sil_tips.py) for silhouette spikes (sspk=...).
cd /home/jade/Documents/vibesong/work/max_r1/hair3
./go.sh fin $(cat params_final3.txt) corr=$PWD/corr_c2.npz && cp out/fin_hair.blend hair.blend && echo "hair.blend updated"
