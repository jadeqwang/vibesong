"""Compare silhouette proposals at the final neutral cameras without camera re-alignment."""
from pathlib import Path
import json,sys
import numpy as np,cv2
from PIL import Image
from score import W,load,game,project,render,reference
base=np.load(W.parent/'build/c44_base.npz')
body=base['Body/V'],base['Body/tri']
cams=json.load(open(W.parent/'build/c44_shots.json'))
def inspect(folder):
   acc=[]
   for name in ['fringe','cap','crown']:
       v,t,uv,im=load(name)
       if folder and (W/folder/(name+'.npz')).exists():v=np.load(W/folder/(name+'.npz'))['v']
       acc.append((game(v),t,uv,im))
   pics=[];scores={}
   for cam in cams:
       name=cam['name']
       if 'blink' in name:continue
       bg=cv2.imread(str(W.parent/'metric/out/c44'/f'{name}.png'))[:,:,::-1].copy()
       dep,ids,_=render(project(cam,body[0]),body[1]);kind=np.where(ids>=0,1,0);cap=None
       tex=bg.copy()
       for i in [0,1]:
           v,t,uv,im=acc[i];d,ids,w=render(project(cam,v),t);sel=(ids>=0)&(d>dep);dep[sel]=d[sel];kind[sel]=i+2
           ww=w[sel];ww=np.c_[1-ww.sum(1),ww];uu=(ww[:,:,None]*uv[ids[sel]]).sum(1)
           tex[sel]=im[np.clip(((1-uu[:,1])*len(im)).astype(int),0,len(im)-1),np.clip((uu[:,0]*im.shape[1]).astype(int),0,im.shape[1]-1)]
       ref,sil,cap=reference(name);a=(kind!=0)[:650];b=sil[:650]
       scores[name]=[round((a&b).sum()/(a|b).sum(),4),round(((kind==3)&cap).sum()/((kind==3)|cap).sum(),4)]
       pics.append(np.hstack([cv2.resize(arr[:700,:,::-1],(320,219)) for arr in [ref,tex]]))
   f=(W/folder) if folder else W
   cv2.imwrite(str(f/'c44_composite.jpg'),np.vstack(pics));(f/'c44_comp_scores.json').write_text(json.dumps(scores,indent=2));print(folder,scores)
for folder in sys.argv[1:] or ['','refinement']:inspect(folder)
