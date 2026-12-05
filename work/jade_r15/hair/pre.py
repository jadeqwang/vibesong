# venv: reference masks (face region, parting line removed) + cameras -> ref_pre.npz for the Blender-side tools
from lib import *
VV=V5+['head_high_front']; o={}
for v in VV:
    m=ref_masks(v); f=m['face'].astype(np.uint8)
    f=cv2.morphologyEx(f,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))
    o[v+'_face']=f.astype(bool); o[v+'_bg']=m['bg']
    c=cam(SH[v]); o[v+'_cam']=np.concatenate([c['t'],c['r'],c['u'],c['d'],[c['S']]])
np.savez_compressed('ref_pre.npz',views=np.array(VV),**o)
cv2.imwrite('ref_pre.jpg',np.hstack([cv2.resize(o[v+'_face'].astype(np.uint8)*255,(256,256)) for v in VV]))
