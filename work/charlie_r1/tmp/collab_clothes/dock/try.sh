#!/bin/bash
# usage: dock/try.sh TAG RIGJSON_TAG "rigbody params"   (CPU) -> build/xcc_TAG.glb + meas
set -e; cd /home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes; T=$1; R=$2; PY=../../.venv/bin/python
[ -f male/xcc_rig_$R.npz ] || (cd male && nice -n 10 ~/opt/blender-4.5.17-linux-x64/blender -b --offline-mode --factory-startup -P xcc_male_rig.py -- xcc_rig_$R.npz "$(cat rig_$R.json)" 2>&1 | grep -E "MALERIG|rror")
$PY male/xcc_rigbody.py ../../build/p29x1.glb male/xcc_rig_$R.npz build/xcc_$T.glb $3 2>&1 | grep -E "DOCK|Error|assert" || true
grep -oE '"(folds_after|feet_y)": [-0-9.e]*' build/xcc_${T}_rigbody.json | tr '\n' ' '; echo
cp ../../build/p29x1_base.npz build/xcc_${T}_base.npz
$PY male/xcc_posefix.py ../../build/p29x1.glb build/xcc_$T.glb xcc_shots_v.json male/shots_v_$T.json >/dev/null
$PY male/xcc_posematch.py ../../build/p29x1.glb xcc_shots_v.json build/xcc_$T.glb male/shots_v_$T.json male/shots_v_$T.json >/dev/null
$PY male/xcc_bodymeas.py build/xcc_$T.glb male/shots_v_$T.json male/meas_$T.npz $T | $PY -c "
import sys,json; l=sys.stdin.read(); d=json.loads(l.split(' ',2)[2]); f,q,s,b=d['front'],d['q34'],d['side'],d['back']
print('SH front %+.1f/%+.1f q34 %+.1f/%+.1f back %+.1f/%+.1f | chin-sh %.1f (6.3) nape-sh %.1f (6.2) | depth f %+.1f b %+.1f | bid %.2f | legs %.1f'%(f['L'],f['R'],q['L'],q['R'],b['L'],b['R'],f['chin_to_shoulder_cm']['model'],b['nape_to_shoulder_cm']['model'],s['depth_front_cm'],s['depth_back_cm'],f['bideltoid_hh']['model'],max(v['legs_out_pct'] for v in d.values())))"
