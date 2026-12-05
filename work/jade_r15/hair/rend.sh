#!/bin/bash
# rend.sh TAG : Godot render of out/TAG.glb at the 5 neutral shots -> out/TAG_r/, side-by-side sheet with the references, coverage
cd /home/jade/Documents/vibesong/work/jade_r15/hair
../godot/render.sh out/$1.glb shots5.json out/$1_r ../build/f6_look.json | grep -iE "error|fail" | head -5
../.venv/bin/python cov.py out/$1_r
../.venv/bin/python - $1 <<'PY'
import cv2,numpy as np,sys
R='/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2/'; t=sys.argv[1]
V=['head_front','head_q34_l','head_q34_r','head_profile_l','head_profile_r']
row=lambda d:np.hstack([cv2.resize(cv2.imread(d+v+'.png')[30:780,137:887],(600,600),interpolation=cv2.INTER_AREA) for v in V])
cv2.imwrite(f'out/{t}_sheet.jpg',np.vstack([row(R),row(f'out/{t}_r/')]),[cv2.IMWRITE_JPEG_QUALITY,88])
PY
