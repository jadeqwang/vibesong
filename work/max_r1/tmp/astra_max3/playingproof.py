"""Log every changed pixel above the playing collar and test it against projected eye surfaces."""
import json,sys
from pathlib import Path
import cv2,numpy as np
from xmg_rig import Rig
base=Path('../astra_max2/audit')
def measure(tag,mode):
    root=Path('audit')/tag;result={};runs={}
    model=Path('build')/(tag+'.glb');names=['MaxFrontHoldLeftEye','MaxFrontHoldRightEye','MaxQuarterLidRightEye','MaxTemporalMargin']
    rig=Rig(model,meshes=names);optics=tag in ('am52','am54','am59')
    local=Path(f'audit/{tag}_{mode}.json')
    shots=json.loads((local if local.is_file() else base/f'am49_{mode}.json').read_text())
    rows=json.loads((base/'am32_playing_pixels.json').read_text())
    for shot in shots:
        name=shot['name'];filename=name+'.png'
        f=root/mode/filename;a=cv2.imread(str(f));b=cv2.imread(str(base/'am49'/mode/filename))
        assert a is not None and b is not None and a.shape==b.shape
        delta=np.any(a!=b,axis=2)
        row=rows.get(mode,{}).get(name,{}).get('collar_row',len(delta))
        delta[row:]=0
        y,x=np.nonzero(delta)
        allowed=np.zeros(delta.shape,dtype='uint8')
        if optics:
            p=dict(shot['pose']);p.update({s:[*shot['gaze'],0] for s in ('LeftEye','RightEye')})
            mats=rig.mats(p)
            yaw,pitch=np.deg2rad([shot['yaw'],shot['pitch']])
            right=np.array([np.cos(yaw),0,-np.sin(yaw)])
            up=np.array([-np.sin(yaw)*np.sin(pitch),np.cos(pitch),-np.cos(yaw)*np.sin(pitch)])
            h,w=delta.shape;scale=h/shot['ortho']
            for n,m in rig.M.items():
                if tag=='am54' and n!='MaxTemporalMargin':continue
                mesh=next(mh for mh in rig.g.J['meshes'] if mh['name']==n);pr=mesh['primitives'][0]
                idx=mesh['extras']['targetNames'].index('FretGaze')
                pos=m['P']+rig.g.get(pr['targets'][idx]['POSITION'])*shot.get('shapes',{}).get('FretGaze',0)
                A=(mats[m['J']]*m['W'][:,:,None,None]).sum(1)
                q=np.einsum('nij,nj->ni',A[:,:3,:3],pos)+A[:,:3,3]-shot['target']
                xy=np.c_[w/2+scale*(q@right),h/2-scale*(q@up)]
                cv2.fillConvexPoly(allowed,cv2.convexHull(np.rint(xy).astype('int32')),1)
            allowed=cv2.dilate(allowed,np.ones((5,5),'uint8'))
        outside=int(np.sum(delta & ~allowed.astype(bool)))
        result[name]=dict(collar_row=row,pixels=len(x),bbox=[int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(x) else [],outside_eye_surfaces=outside)
        if len(x):
            spans=[]
            for yy in np.unique(y):
                pairs=np.flatnonzero(np.diff(np.r_[False,delta[yy],False])).reshape(-1,2)
                spans.append([int(yy),*pairs.ravel().tolist()])
            runs[name]=spans
    Path(f'audit/{tag}_{mode}_diff.json').write_text(json.dumps(result,indent=1))
    Path(f'audit/{tag}_{mode}_runs.json').write_text(json.dumps(runs,separators=(',',':')))
    print(tag,mode,{k:v['pixels'] for k,v in result.items()},'outside',sum(v['outside_eye_surfaces'] for v in result.values()))
    assert all(v['outside_eye_surfaces']==0 for v in result.values()),result
if __name__=='__main__':measure(*sys.argv[1:])
