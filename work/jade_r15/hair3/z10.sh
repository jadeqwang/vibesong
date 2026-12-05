#!/bin/bash
# z10.sh TAG [TAG..] : r10 tag-coloured CPU temple zooms (profile_l, profile_r, q34_l, front) -> out/TAG_z10.png (env AMIN, default .02)
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; export BASE8=${BASE8:-q8}; . ./env8.sh; O=$TMPDIR/z10_$$; mkdir -p $O
../.venv/bin/python cpuz10.py $O/a.png profile_l 0.0 1.455 -0.02 0.055 ${AMIN:-0.02} "$@" 2>&1 | grep -v "Warn\|tags:"
../.venv/bin/python cpuz10.py $O/b.png profile_r 0.0 1.455 -0.02 0.055 ${AMIN:-0.02} "$@" 2>&1 | grep -v "Warn\|tags:"
../.venv/bin/python cpuz10.py $O/c.png q34_l 0.075 1.45 0.0 0.055 ${AMIN:-0.02} "$@" 2>&1 | grep -v "Warn\|tags:"
../.venv/bin/python cpuz10.py $O/d.png front 0.075 1.45 0.0 0.055 ${AMIN:-0.02} "$@" 2>&1 | grep -v "Warn\|tags:"
../.venv/bin/python -c "
import cv2,numpy as np,sys
n=len(sys.argv)-1; t=[cv2.resize(cv2.imread('$O/%s.png'%k),(500*n,500)) for k in 'abcd']
cv2.imwrite('out/$1_z10.png',np.vstack(t) if len(sys.argv)>2 else np.vstack([np.hstack(t[:2]),np.hstack(t[2:])]))" "$@"; rm -rf $O
