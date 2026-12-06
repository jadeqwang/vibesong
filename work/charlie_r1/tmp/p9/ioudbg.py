# tmp/p9/ioudbg.py TAG [VIEW=head_q34_l] : q34 IoU masks from geometry only (no render): prints iou, writes tmp/p9/iou_TAG_VIEW.png
# (red = drawing-only, blue = model-only, white = both) + saves the B mask npy for diffs.
import sys,os
tag=sys.argv[1];view=sys.argv[2] if len(sys.argv)>2 else 'head_q34_l'
import shutil
if not os.path.exists(f'build/{tag}_shots.json'): shutil.copy('build/o510_shots.json',f'build/{tag}_shots.json')
sys.argv=['run15.py',tag];sys.path.insert(0,'/home/jade/Documents/vibesong/work/charlie_r1/metric')
sys.path[:0]=['/home/jade/Documents/vibesong/work/charlie_r1/hair','/home/jade/Documents/vibesong/work/charlie_r1/tools']
os.environ['LPIPS_DEVICE']='cpu'
import r15lib as lib, numpy as _np
from preview import render as _render
lib.DEV='cpu'   # CPU raster (as profile/cpu_score.py): no GPU use, no lock needed
def _ids(model,cam,res=1024,nohair=False,V=None):
    sel=~_np.isin(model.cls,[3,5]) if nohair else _np.ones(len(model.cls),bool)
    _,px,dep=lib.project(model.V if V is None else V,cam,res);tri=model.tri.numpy()[sel]
    _,idx,_=_render(_np.c_[px.numpy(),dep.numpy()],tri,res,res);return _np.where(idx>=0,model.cls[sel][_np.maximum(0,idx)],0),None,tri
lib.Model.ids=_ids
import run15 as R
from score import band_of,FH0
from refprep import masks as cm
import numpy as np,cv2
sh=[s for s in R.shots if s['name']==view][0];c=R.shot_to_cam(sh);ref=R.ref_img(view)
idn,_,_=R.M.ids(c,1024,nohair=True);B0=np.isin(np.asarray(idn),[1,2,6]);mr=cm(ref)
lm=np.load(f'{R.W15}/metric/ref/{view}_mp.npy')
eye_y=float(lm[[33,133,362,263],1].mean());chin_y=float(lm[152,1]);brow_y=float(lm[[105,334],1].min())
band=band_of(view,mr['face'],eye_y,chin_y,brow_y,FH0);A=mr['face']&band;B=B0&band
print(tag,view,'iou %.5f'%((A&B).sum()/(A|B).sum()),'A-only',int((A&~B).sum()),'B-only',int((B&~A).sum()))
im=np.zeros(A.shape+(3,),np.uint8);im[A&B]=255;im[A&~B]=(0,0,255);im[B&~A]=(255,0,0);im[~band]//=3
cv2.imwrite(f'tmp/p9/iou_{tag}_{view}.png',im);np.save(f'tmp/p9/iouB_{tag}_{view}.npy',B)
