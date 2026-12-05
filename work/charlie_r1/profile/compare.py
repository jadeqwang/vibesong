from pathlib import Path
import numpy as np,cv2,json,sys
tags=sys.argv[1:];base=Path('metric/out')
views=['head_front','head_q34_l','head_q34_r','head_profile_l','head_profile_r','head_front_blink','head_front_smile','head_front_sing','head_q34_smile','head_q34_sing']
for t in tags:
    try:
        s=json.loads((base/t/'scores.json').read_text());s.update(json.loads((base/t/'scores_expr.json').read_text()))
        print(t,'LPIPS',' '.join(f"{s[k]['lpips']:.4f}" for k in views if k in s))
    except OSError:pass
for feat in ['jaw','ear','seam']:
    vs=views[3:5] if feat=='jaw' else views[1:5] if feat=='ear' else [*views[:3],*views[6:8]]
    rows=[];err={}
    for name in vs:
        if feat=='jaw':box=(285,530,540,765) if name.endswith('_l') else (535,540,790,775)
        elif feat=='ear':
            box={'head_q34_l':(675,350,780,530),'head_q34_r':(268,355,382,535),'head_profile_l':(510,330,670,540),'head_profile_r':(310,325,475,535)}[name]
        else:
            lm=np.load(f'metric/ref/{name}_mp.npy');x,y=lm[13,:2].astype(int);box=(x-65,y-16,x+65,y+26)
        x0,y0,x1,y1=box
        rr=cv2.imread('../../assets/concepts/charlie_turn_r1/'+name+'.png')[y0:y1,x0:x1]
        imgs=[rr];W,H=tuple(np.round(np.array(rr.shape[1::-1])*(245/rr.shape[1])).astype(int))
        for t in tags:
            path=base/t/(name+'.png')
            im=cv2.imread(str(path))[y0:y1,x0:x1] if path.exists() else rr*0;imgs.append(im)
            err.setdefault(t,[]).append(round(float(abs(cv2.GaussianBlur(rr,(0,0),1.3).astype(float)-cv2.GaussianBlur(im,(0,0),1.3)).mean()),2))
        rows.append(np.hstack([cv2.resize(img,(W,H)) for img in imgs]))
    print(feat,err);cv2.imwrite('profile/compare_'+feat+'.jpg',np.vstack([cv2.resize(r,(r.shape[1],rows[0].shape[0])) for r in rows]))
