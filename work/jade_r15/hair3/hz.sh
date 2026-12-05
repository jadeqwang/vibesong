#!/bin/bash
# hz.sh TAG [TAG..] : r11 CPU layer-colour zooms (front collar, profile_r behind the ear, profile_l temple, front lower) -> out/TAG_hz.png
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; export BASE8=${BASE8:-q8}; . ./env8.sh; O=$TMPDIR/hz_$$; mkdir -p $O
../.venv/bin/python cpuz10.py $O/a.png front 0.10 1.37 0.0 0.08 0.02 "$@" 2>&1 | grep -v "Warn\|tags:"
../.venv/bin/python cpuz10.py $O/b.png profile_r 0.0 1.41 -0.03 0.08 0.02 "$@" 2>&1 | grep -v "Warn\|tags:"
../.venv/bin/python cpuz10.py $O/c.png profile_l 0.0 1.455 -0.02 0.055 0.02 "$@" 2>&1 | grep -v "Warn\|tags:"
../.venv/bin/python cpuz10.py $O/d.png front 0.10 1.18 0.0 0.14 0.02 "$@" 2>&1 | grep -v "Warn\|tags:"
../.venv/bin/python -c "
import cv2,numpy as np,sys
n=len(sys.argv)-1; t=[cv2.resize(cv2.imread('$O/%s.png'%k),(560*n,560)) for k in 'abcd']
cv2.imwrite('out/$1_hz.png',np.vstack(t) if n>1 else np.vstack([np.hstack(t[:2]),np.hstack(t[2:])]))" "$@"; rm -rf $O
