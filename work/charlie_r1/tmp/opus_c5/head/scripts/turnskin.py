"""turnskin.py TAG BASE OUT.jpg: turnaround head crops, BASE | TAG with (changed & warm-skin) in red, other changes in blue."""
import sys,cv2,numpy as np
from scipy.ndimage import binary_fill_holes
sys.path.insert(0,'.')
from ac_measure import masks
t,bs,out=sys.argv[1:4];tiles=[]
for i,n in enumerate(['front','q34','profile','back']):
    a,b=[cv2.imread(f'r_{x}/xcc_body_p{i}.png') for x in (bs,t)]
    top=int(np.where((masks(i,'r_oc02id')==2).any(1))[0][0])
    def skin(im):
        lab=cv2.cvtColor(im[:top],cv2.COLOR_BGR2LAB).astype(int)
        return binary_fill_holes((lab[:,:,1]>137)&(lab[:,:,0]>90)&(lab[:,:,2]>140))
    d=(a[:top]!=b[:top]).any(2);m=skin(a)|skin(b)
    v=b.copy();v[:top][d&~m]=(255,0,0);v[:top][d&m]=(0,0,255)
    ys,xs=np.nonzero(m);cx=int(xs.mean())
    c=lambda im:cv2.resize(im[40:250,max(0,cx-110):cx+110],None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST)
    tiles.append(np.hstack([c(a),c(v)]));print(n,'changed',int(d.sum()),'on warm skin',int((d&m).sum()))
w=max(x.shape[1] for x in tiles);cv2.imwrite(out,np.vstack([np.pad(x,((0,4),(0,w-x.shape[1]),(0,0))) for x in tiles]))
