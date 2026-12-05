#!/bin/bash
# v10.sh TAG LOOK.json name1 name2 ... : r10 GPU peek = shots8.json subset of out/TAG.glb with the private viewer godot10 -> out/TAG_v/<name>.png + hstack out/TAG_v.jpg (one GPU hold; render.sh locks itself)
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; T=$1; L=$2; shift 2
python3 -c "
import json,sys
S=json.load(open('shots8.json')); json.dump([S[0]]+[s for n in sys.argv[1:] for s in S if s['name']==n],open('out/${T}_v_shots.json','w'))" "$@"
nice ${GDV:-godot10}/render.sh out/$T.glb out/${T}_v_shots.json out/${T}_v $L | grep -iE "error|fail" | head -5
../.venv/bin/python -c "
import cv2,numpy as np,sys
a=[cv2.resize(cv2.imread('out/${T}_v/%s.png'%n),(640,640),interpolation=cv2.INTER_AREA) for n in sys.argv[1:]]
cv2.imwrite('out/${T}_v.jpg',np.vstack([np.hstack(a[i:i+3]) for i in range(0,len(a),3)]),[cv2.IMWRITE_JPEG_QUALITY,90])" "$@"
