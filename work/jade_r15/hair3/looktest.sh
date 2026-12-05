#!/bin/bash
# looktest.sh GLBTAG NAME 'k=v;k=v' : render 3 heads (front, q34_l, profile_l) of out/GLBTAG.glb with look.json hair overrides -> out/lk_NAME/, prints hair V vs the drawing
cd /home/jade/Documents/vibesong/work/jade_r15/hair3
../.venv/bin/python - "$2" "$3" <<'P'
import json,sys
L=json.load(open('look.json'))
for kv in sys.argv[2].split(';'):
    if kv: k,v=kv.split('='); L['hair'][k]=json.loads(v)
json.dump(L,open(f'out/lk_{sys.argv[1]}.json','w'),indent=1)
P
godot/render.sh out/$1.glb shots_l.json out/lk_$2 out/lk_$2.json | grep -iE "error|fail" | head -3
../.venv/bin/python - "$2" <<'P'
import sys,cv2,numpy as np; sys.path.insert(0,'.'); from lib import *
T=sys.argv[1]; o=[]
for v in ['head_front','head_q34_l','head_profile_l']:
    a=cv2.imread(f'{R2}/{v}.png'); b=cv2.imread(f'out/lk_{T}/{v}.png'); m=(a.max(2)<92)&(b.max(2)<110); m[700:]=False
    o.append('%s ref %.0f/%.0f ren %.0f/%.0f'%(v[5:],a.max(2)[m].mean(),np.percentile(a.max(2)[m],90),b.max(2)[m].mean(),np.percentile(b.max(2)[m],90)))
print(T,' | '.join(o))
P
