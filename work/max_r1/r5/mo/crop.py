# crop.py OUTDIR TAG out.jpg : side-by-side mouth crops (drawing | render) for expression + neutral views
import sys, cv2, numpy as np
D='/home/jade/Documents/vibesong/assets/concepts/max_turn_r1'; od=sys.argv[1]
rows=[]
for v,(cx,cy) in [('head_front',(512,560)),('head_front_sing',(512,575)),('head_front_smile',(512,560)),('head_q34_sing',(470,575)),('head_q34_smile',(470,560))]:
    try:
        a=cv2.imread(f'{D}/{v}.png'); b=cv2.imread(f'{od}/{v}.png')
        if b is None: continue
        b=cv2.resize(b,(a.shape[1],a.shape[0]))
        h=90; ca=a[cy-h:cy+h, cx-2*h:cx+2*h]; cb=b[cy-h:cy+h, cx-2*h:cx+2*h]
        rows.append(cv2.resize(np.hstack([ca,cb]),None,fx=2,fy=2))
    except Exception as e: print(v,e)
cv2.imwrite(sys.argv[3] if len(sys.argv)>3 else sys.argv[2], np.vstack(rows))
