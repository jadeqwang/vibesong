#!/bin/bash
# diag2.sh TAG [k=v ...] : r4 quick diagnostic (5 zooms: hairline front/q34_l, ptemple, pear, temple front) -> out/TAG_e.jpg (top: render; REFROW=1 adds ref). GEN=0 reuses out/TAG_hair.blend
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; T=$1; shift; B=~/opt/blender-4.5.17-linux-x64/blender
[ "$GEN" != "0" ] && EARNPZ=${EARNPZ:-$PWD/out/ear_j2.npz} $B -b -P gen.py -- $T "$@" 2>&1 | grep -E "^GEN|^EARPUSH|^R4|^R5|^KD|^  File \"/home/jade/Documents|Error" | grep -v "handlers\|faceit\|arp_\|uvpack"
$B -b ../build/${BASE:-j2}.blend -P ${SWAP:-swap.py} -- ${HB:-$PWD/out/${T}_hair.blend} $PWD/out/$T.glb 2>&1 | grep -E "^SWAPPED" >/dev/null
${GD:-godot}/render.sh out/$T.glb ${SHOTS:-shots_e.json} out/${T}_e ${LOOK:-look.json} | grep -iE "error|fail" | head -5
../.venv/bin/python -c "
import cv2,numpy as np,glob
a=[cv2.resize(cv2.imread(f),(400,400),interpolation=cv2.INTER_AREA) for f in sorted(glob.glob('out/${T}_e/*.png')) if 'zz_' not in f]
cv2.imwrite('out/${T}_e.jpg',np.hstack(a),[cv2.IMWRITE_JPEG_QUALITY,88])"
