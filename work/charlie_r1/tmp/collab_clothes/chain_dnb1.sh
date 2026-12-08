#!/bin/bash
# xcc refit onto dnb, part 1: cameras/rom posefixed, fitall_b, gfit x3 (CPU)
set -e; cd "$(dirname "$0")"; T=dnb; P=../../.venv/bin/python
$P male/xcc_posefix.py ../../build/p29x1.glb build/xcc_$T.glb male/cam2_shots_old.json male/cam2_shots_$T.json >/dev/null
$P male/xcc_posematch.py ../../build/p29x1.glb male/cam2_shots_old.json build/xcc_$T.glb male/cam2_shots_$T.json male/cam2_shots_$T.json
$P male/xcc_posefix.py ../../build/p29x1.glb build/xcc_$T.glb male/rom_old.json male/rom_$T.json >/dev/null
$P -c "
import json; c=json.load(open('xcc_cam2.json')); s=json.load(open('male/cam2_shots_$T.json'))
for r,x in zip(c,s): r['shot']=x
json.dump(c,open('male/xcc_cam2_$T.json','w'),indent=1)"
export XCC_BODY=build/xcc_$T.glb XCC_CAM=male/xcc_cam2_$T.json XCC_ROMPOSES=male/rom_$T.json
$P fitall_b.py ${T}a build/xcc_$T.glb male/xcc_rig_t.npz | head -1
N="nice -n 10 $P"
$N gfit.py garments_${T}a.npz suit04_tee 2 gf_${T}_tee.npz hem sleeve > gf_${T}_tee.log 2>&1 &
$N gfit.py garments_${T}a.npz suit04_jeans 3 gf_${T}_jeans.npz hem > gf_${T}_jeans.log 2>&1 &
$N gfit.py garments_${T}a.npz boots_toigo 4 gf_${T}_boots.npz affine > gf_${T}_boots.log 2>&1 &
wait; tail -1 gf_${T}_tee.log gf_${T}_jeans.log gf_${T}_boots.log
