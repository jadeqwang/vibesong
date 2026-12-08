#!/bin/bash
# xmgf: full CPU pipeline for one height variant. usage: xmgf_variant.sh TAG PLACE_NAME DY TILT [solver k=v...]
set -e; cd "$(dirname "$0")"; TAG=$1; PN=$2; DY=$3; TILT=$4; shift 4; PY=/home/jade/Documents/vibesong/work/max_r1/.venv/bin/python
export XMG_BUILD=$PWD/build/xmc90s.glb
$PY - <<P
import json
p=json.load(open('ref/fit_free.json')); p['C'][1]+=$DY; p['scale']=round(p['scale'],4); p['tilt']=$TILT; json.dump(p,open('ref/${PN}_pre.json','w'))
P
$PY xmg_setz.py $XMG_BUILD build/xmgf4_pose.json ref/${PN}_pre.json $PN.json gap_mm=2.5 | head -1
$PY xmgf_solve.py $PN.json ${PN}_s.json tip_top=0.043 "$@" 2>&1 | tail -1 > ${PN}_s.log
./xmgf_build.sh ${TAG}d ${PN}_s.json > /dev/null 2>&1
XMG_CHAIN_STEP=2 $PY xmg_physin.py build/${TAG}d_pose.json phys/in_$TAG.json | tail -1
cd phys; for K in 0.96 0.95 0.94 0.93 0.92; do XMG_PIN=1 XMG_CELL_ROUND=0.006 XMG_SEGM=0.002 node xmg_phys.mjs in_$TAG.json out_${TAG}_$K.json $K >/dev/null 2>&1 & done; wait; cd ..
for K in 0.96 0.95 0.94 0.93 0.92; do echo K $K $($PY -c "
import json;o=json.load(open('phys/out_${TAG}_$K.json'));print(round(o['strap_rest_length_m'],3),round(o['guitar_origin_disp_mm'],1),round(o['headstock_disp_mm'],1),round(o['guitar_rot_deg'],1),round(o['final_linvel_mm_s'],3))") $($PY xmg_physcheck.py build/${TAG}d_pose.json build/${TAG}d_strap.npz phys/out_${TAG}_$K.json | cut -c95-300); done
