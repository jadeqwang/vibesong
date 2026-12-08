#!/bin/bash
# xmgf: pose json (solver output) -> final pose (gaze) -> strap -> glb -> shots. usage: xmgf_build.sh TAG POSE.json [strap=path.npy]
set -e; cd "$(dirname "$0")"; TAG=$1; POSE=$2; PY=/home/jade/Documents/vibesong/work/max_r1/.venv/bin/python
export XMG_BUILD=${XMG_BUILD:-$PWD/../build/xmc90.glb} XMG_METAL_TRIS=${XMG_METAL_TRIS:-6000} XMG_TEX=512
$PY xmg_finalize.py $POSE build/${TAG}_pose.json ${XMGF_HEAD:-neck_p=9 neck_y=12 head_p=12 head_y=16} | tail -1
$PY xmg_strap.py build/${TAG}_pose.json build/${TAG}_strap.npz ${3:+path=${3#strap=}} | tail -1
$PY xmg_append.py $XMG_BUILD build/${TAG}_pose.json build/$TAG.glb strap=build/${TAG}_strap.npz pick=1 | tail -2
$PY - <<P
import json
d=json.load(open('build/${TAG}_pose.json'))
for src,dst in (('../audit/xmg_body_guitar.json','audit/${TAG}_body.json'),('../audit/xmg_contact.json','audit/${TAG}_contact.json')):
    S=json.load(open(src))
    for s in S: s['pose']=d['pose']; s['gaze']=d['gaze']
    json.dump(S,open(dst,'w'))
P
echo BUILT build/$TAG.glb
