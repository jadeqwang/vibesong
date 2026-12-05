#!/bin/bash
# diag.sh TAG [k=v ...] : quick diagnostic (pear/ptemple profile_l + hairline q34_l zooms only) -> out/TAG_d.jpg ; e.g. hide=24 drops layers 2 and 4
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; T=$1; shift; B=~/opt/blender-4.5.17-linux-x64/blender
$B -b -P gen.py -- $T "$@" 2>&1 | grep -E "^GEN|^KD|^EARPUSH|^  File \"/home/jade/Documents|Error:" 
$B -b ../build/${BASE:-j2}.blend -P swap.py -- $PWD/out/${T}_hair.blend $PWD/out/$T.glb 2>&1 | grep -E "^SWAPPED" >/dev/null
godot/render.sh out/$T.glb ${SHOTS:-shots_d.json} out/${T}_d ${LOOK:-look.json} | grep -iE "error|fail" | head -5
../.venv/bin/python -c "
import cv2,numpy as np,glob
a=[cv2.resize(cv2.imread(f),(512,512),interpolation=cv2.INTER_AREA) for f in sorted(glob.glob('out/${T}_d/*.png')) if 'zz_' not in f]
cv2.imwrite('out/${T}_d.jpg',np.hstack(a),[cv2.IMWRITE_JPEG_QUALITY,88])"
