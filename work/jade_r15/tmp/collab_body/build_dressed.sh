#!/bin/bash
# full dressed chain on the xjb03c body: build_dressed.sh TAG  (CPU only; render separately with render.sh)
set -e; cd "$(dirname "$0")"; T=$1; PY=../../.venv/bin/python; RIG=rig/xjb03c.npz; RB=build/xjb03c_rigbody.json; BODY=build/xjb03c_body.npz
mkdir -p garm/$T tex/$T
$PY jb_pants3.py $RIG $RB $BODY garm/$T/pants0.npz ${PANTS_ARGS:-}
$PY jb_pantsdetail.py garm/$T/pants0.npz $BODY garm/straps.json garm/$T/pants.npz ${DETAIL_ARGS:-}
$PY jb_top2.py $RIG $RB $BODY garm/$T/top.npz ${TOP_ARGS:-}
$PY jb_jacket.py $RIG $RB $BODY garm/$T/jacket.npz under=garm/$T/top.npz ${JACKET_ARGS:-}
$PY jb_shoechunk.py garm/shoes2g.npz garm/$T/shoes.npz ${SHOE_ARGS:-}
$PY jb_bake.py $BODY garm/$T/pants.npz garm/$T/top.npz garm/$T/jacket.npz tex/$T garm/$T/shoes.npz
$PY jb_pantstex.py garm/$T/pants.npz $BODY tex/$T/pants.png tex/$T/pants_clean.png step=3 rays=24 && mv tex/$T/pants.png tex/$T/pants_proj.png && mv tex/$T/pants_clean.png tex/$T/pants.png
$PY jb_toptex.py garm/$T/top.npz tex/$T/top.png
$PY jb_shoetex.py garm/$T/shoes.npz tex/jb_shoes_sk.png tex/$T/shoes.png sole_h=${SOLE_H:-0.020} upper=0.86
$PY jb_trims.py garm/$T/jacket.npz $BODY garm/$T/trims.npz tex/$T/trims.png
$PY -I jb_headphones.py garm/$T/hp0.npz tex/$T/hp.png ${HP_ARGS:-kyb=1.5 tilt=-80 kxb=1.3 kx=0.9}
$PY jb_hpphys.py garm/$T/hp0.npz $BODY garm/$T/top.npz garm/$T/jacket.npz garm/$T/hp.npz | grep HPPHYS
$PY jb_dress.py build/xjb03c.glb $RIG $BODY build/$T.glb pants=garm/$T/pants.npz:tex/$T/pants.png top=garm/$T/top.npz:tex/$T/top.png \
  jacket=garm/$T/jacket.npz:tex/$T/jacket.png shoes=garm/$T/shoes.npz:tex/$T/shoes.png headphones=garm/$T/hp.npz:tex/$T/hp.png trims=garm/$T/trims.npz:tex/$T/trims.png
