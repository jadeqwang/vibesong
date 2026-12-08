#!/bin/bash
# Dress a pitched xmn body with an already-fitted garment set (dressed T proxy from garm/xmc_chain64.sh, e.g. build/xmc70T.glb):
# in the body's own (upright) frame the pitched body IS the xmn10 body, so the garments are reused unchanged; the un-posing skin matrices
# get the tilt appended (Ms' = Ms @ T^-1) so the garments land on the pitched rest. usage: xmn_redress.sh XMN_TAG DRESSED_T.glb OUT_TAG
set -e; D=/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes; PY=$D/../../.venv/bin/python; N=$D/neck_fable; T=$1; DT=$2; O=$3
cd $D
$PY male/xmn_adapt.py $N/build/$T.glb $N/build/${T}_maxbody.npz $N/build/${T}_adapt.npz
$PY - <<P
import json, numpy as np
from scipy.spatial.transform import Rotation as Rot
S = dict(np.load('$D/build/xmn10T_skin.npz')); tl = json.load(open('$N/build/${T}_rigbody.json')).get('tilt')
if tl:
    R = Rot.from_euler('x', tl['pitch_deg'], degrees=True).as_matrix(); pb = np.array(tl['pivot_blender']); p = np.array([pb[0], pb[2], -pb[1]])
    T4 = np.eye(4); T4[:3, :3] = R; T4[:3, 3] = p - R @ p
    S['Ms'] = S['Ms'] @ np.linalg.inv(T4)
np.savez('$N/build/${T}_Tskin.npz', **S); print('TSKIN', S['Ms'].shape, tl)
P
$PY male/xmc_redress.py $N/build/$T.glb $N/build/${T}_adapt.npz $N/build/${T}_Tskin.npz $DT $N/build/$O.glb
echo REDRESS_OK $O
