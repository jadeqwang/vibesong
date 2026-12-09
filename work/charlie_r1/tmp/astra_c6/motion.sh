#!/bin/bash
set -eu
cd "$(dirname "$0")"
source env.sh
t=$1
G=/home/jade/Documents/vibesong/tools/collab/gpu_yield.sh
ln -sfn oc5u_views.json "build/${t}_views.json"
"$G" godot/render.sh "build/$t.glb" ../opus_c3/build/oc01_romshots.json "r_${t}rom" ac_look.json >> "tmp/gate_$t.log" 2>&1
$P - "$t" <<'PY' > gate_${t}_rom.json
import sys,json,cv2,numpy as np
t=sys.argv[1];out={}
for k in ['rest_T','apose_drawing','arms_down','arms_up45','reach_fwd','stride','sit','guitar_approx']:
    B,G,R=cv2.imread(f'r_{t}rom/{k}_proxy.png').astype(int).transpose(2,0,1);g=(np.minimum(G-R,G-B)>15);g[:145]=False;out[k]=int(g.sum())
print(json.dumps(out))
PY
# boot pairs: turnaround (own views) + motion
mkdir -p rom/$t
$P - "$t" <<'PY'
import sys,json,numpy as np
from pathlib import Path
sys.path.insert(0,'../opus_c3');import glbpose
t=sys.argv[1];res=Path('rom')/t/'boot_pairs'
d=glbpose.load(f'build/{t}.glb',meshes=['boots_work']);p=d['meshes']['boots_work'][0]
turn=[s for s in json.load(open(f'build/{t}_views.json')) if s['name'].startswith('xcc_body_p')]
for group,shots in [('turn',turn),('motion',json.load(open('build/ac4y_romshots.json')))]:
    for sh in shots:
        f_=res/(group+'_'+sh['name']);f_.mkdir(exist_ok=True,parents=True)
        m=np.einsum('nk,nkij->nij',p['W'],glbpose.bone_mats(d,sh['pose'])[p['J']]);v=np.einsum('nij,nj->ni',m[:,:3,:3],p['V'])+m[:,:3,3]
        for side in [-1,1]:
            f=p['F'];f=f[(side*p['V'][f,0]>0).all(1)];e=np.unique(np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
            v[f].astype('<f4').tofile(f_/f'f{side}.bin');v[e].astype('<f4').tofile(f_/f'e{side}.bin')
PY
engine=$(find "$HOME/opt/godot-4.7.2" -maxdepth 1 -type f -executable | head -1)
$G ./gpu.sh "$engine" --headless --rendering-driver dummy --path ac_jolt -s foot_pairs.gd -- "$PWD/rom/$t/boot_pairs" >> tmp/gate_$t.log 2>&1
$P -c "
import json;d=json.load(open('rom/$t/boot_pairs/jolt_pairs.json'));print('boot_pair_hits',sum(v['edge_hits_on_opposite_boot'] for v in d.values()),len(d))" > gate_${t}_pairs.txt
