"""Fast silhouette metrics from the mesh only (measure.py rules): per view protrusion area (H^2), centroid above chin (H), centroid x (px)
for v5 vs 3D. usage: qm.py HAIR.npz [PENCILS_prev.npz]"""
import sys; sys.path.insert(0,'.'); from lib3d import *
from scipy import ndimage
h=np.load(sys.argv[1]); g=GLB(CORE); BV,BF=load_mesh(g,'Body'); BF=BF[BV[BF][:,:,1].min(1)>1.25]
def hairmask(im, chin):
    lum = im.astype(float) @ [0.11, 0.59, 0.3]; m = ndimage.binary_opening(lum < 70, iterations=3); m[chin:] = False
    lab, k = ndimage.label(m); s = ndimage.sum(m, lab, range(1, k + 1)); return lab == (np.argmax(s) + 1)
_cache={}
def prot(m,shell,H,chin):
    pr=m&~shell; lab,n=ndimage.label(pr)
    if not n: return 0,0,0
    s=ndimage.sum(pr,lab,range(1,n+1)); big=lab==(np.argmax(s)+1); yy,xx=np.nonzero(big)
    return big.sum()/H/H,(chin-yy.mean())/H,xx.mean()
tot=0;res={}
for v in VIEWS:
    c=cams.cam(v); k=c.res/c.S*c.s; L=LM[v]; H=L['chin']-L['top']
    head=raster([(BV,BF,1)],v)>0; shell=cv2.dilate(head.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(.033*k)+1,)*2))>0
    a=cv2.imread(f'{V5}/{v}.png'); m5=ndimage.binary_fill_holes(ndimage.binary_closing(hairmask(a,L['chin']),iterations=4))
    lab=raster([(BV,BF,1),(h['V'],h['F'],2)],v); m3=lab==2; m3[L['chin']:]=False
    p5=prot(m5,shell,H,L['chin']); p3=prot(m3,shell,H,L['chin'])
    top5=np.nonzero(m5)[0].min(); top3=np.nonzero(m3)[0].min()
    res[v]=dict(v5=[round(float(x),3) for x in p5],d3=[round(float(x),3) for x in p3],rise=round((top5-top3)/H,3))
    print(f"{v:16s} area v5 {p5[0]:.3f} 3d {p3[0]:.3f} | c_H v5 {p5[1]:.3f} 3d {p3[1]:.3f} | cx v5 {p5[2]:.0f} 3d {p3[2]:.0f} | top rise {res[v]['rise']:+.3f}")
import json; json.dump(res,open(sys.argv[1].replace('.npz','_qm.json'),'w'))
