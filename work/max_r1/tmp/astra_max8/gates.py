"""Audit all actual RGB differences; retain row runs as half-open integer intervals."""
import json,sys
from pathlib import Path
import cv2,numpy as np
from regions import boxes
from play_windows import orbit,project_boxes
from sources import base
def read(p):
    a=cv2.imread(str(p),cv2.IMREAD_UNCHANGED)
    if a is None:raise ValueError(p)
    return a
def collar(p):
    a=read(p).astype(int)
    cloth=(a[:,:,0]+a[:,:,2])/2-a[:,:,1]>60
    rows=np.where(cv2.dilate(cloth.astype('u1'),np.ones((3,3),'u1')))[0]
    return int(rows.min()) if len(rows) else len(a)
def runs(d):
    out={}
    for y in np.flatnonzero(d.any(1)):
        row=np.r_[False,d[y],False]
        out[str(y)]=np.flatnonzero(row[1:]!=row[:-1]).tolist()
    return out
def audit(tag):
    results={};coordinates={}
    old=Path('../astra_max5/audit');local=Path('audit')
    for mode,count,newdir,olddir in (
        ('canonical',13,local/tag/'scored',base),
        ('guitar_canonical',13,local/(tag+'g')/'scored',old/'am60/scored'),
        ('double',6,local/tag/'detail2',local/'om42a/detail2'),
        ('blink',5,local/tag/'blinktest',local/'om42a/blinktest'),
        ('body',4,local/tag/'basebody',local/'om42a/basebody'),
        ('hold',7,local/(tag+'g')/'match',old/'am60/match'),
        ('orbit',9,local/(tag+'g')/'eyes',local/'am60/eyes')):
        data={};coordinates[mode]={}
        imgs=sorted(newdir.glob('*.png'));assert len(imgs)==count,(newdir,len(imgs))
        for f in imgs:
            a=read(f);b=read(olddir/f.name);changed=(a!=b).any(2);n=int(changed.sum());v=f.stem
            ym=changed.shape[0]
            if mode in ('canonical','guitar_canonical','double'):
                mult=2 if mode=='double' else 1
                regions=[np.multiply(r,mult).tolist() for r in boxes(v[5:])]
                if mult==1:
                    collars=[collar(s.parent/'scored_id'/f.name) for s in (olddir,newdir)]
                else:collars=[2*collar(base.parent/'scored_id'/f.name)]
            elif mode=='hold':
                regions=project_boxes()[v];collars=[collar(s.parent/'matchid'/f.name) for s in (olddir,newdir)]
            elif mode=='blink':
                regions=boxes('front');collars=[collar(base.parent/'scored_id/head_front.png')]
            elif mode=='body':
                regions={'body_y+000':[(343,148,380,178),(386,148,423,178)],'body_y+024':[(330,146,357,180),(358,146,402,180)],'body_y+085':[(340,144,369,176)],'body_y+180':[]}[v]
                collars=[190] # A stricter line at the neck, above the standing shirt.
            else:regions=orbit[v];collars=[ym] # The close-up ends above the collar.
            window=np.zeros_like(changed)
            for x,y,X,Y in regions:window[max(0,y):Y,max(0,x):X]=True
            outside=int((changed&~window).sum());below=int(changed[min(collars):].sum())
            data[v]=dict(changed=n,outside=outside,below=below,windows=regions,collar_rows=collars)
            coordinates[mode][v]=runs(changed)
        results[mode]=data
    (local/'pixels.json').write_text(json.dumps(results,indent=1))
    (local/'changed_runs.json').write_text(json.dumps(coordinates,separators=(',',':')))
    assert all(r['outside']==r['below']==0 for mode in results.values() for r in mode.values()),[(m,v,r['outside'],r['below']) for m,data in results.items() for v,r in data.items() if r['outside'] or r['below']]
def scores(tag):
    out={}
    for model,base in [(tag,'om42a_check'),(tag+'g','am60')]:
        modes={}
        for mode in ('raw','masked'):
            old,new=[json.loads(p.read_text()) for p in [Path('../astra_max5/audit/canonical')/base/(mode+'.json'),Path('audit/canonical')/model/(mode+'.json')]]
            assert len(old)==len(new)==13
            modes[mode]={v:{k:[old[v][k],r[k],r[k]-old[v][k]] for k in ('lpips','lpips_vgg')} for v,r in new.items()}
        out[model]=modes
    Path('audit/scores.json').write_text(json.dumps(out,indent=1))
    assert max(score[2] for m in out.values() for mode in m.values() for view in mode.values() for score in view.values())<=.0005
if __name__=='__main__':
    tag=sys.argv[1];audit(tag);scores(tag)
