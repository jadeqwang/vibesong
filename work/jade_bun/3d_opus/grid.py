"""Grid over knot parameters on a wrapped base; scores silhouette error vs v5 (area + centroid) per view. usage: grid.py BASE.npz OUT.json"""
import sys, json, itertools; sys.path.insert(0,'.'); from lib3d import *
import knot
from scipy import ndimage
base=dict(np.load(sys.argv[1])); g=GLB(CORE); BV,BF=load_mesh(g,'Body'); BF=BF[BV[BF][:,:,1].min(1)>1.25]
def hairmask(im, chin):
    lum = im.astype(float) @ [0.11, 0.59, 0.3]; m = ndimage.binary_opening(lum < 70, iterations=3); m[chin:] = False
    lab, k = ndimage.label(m); s = ndimage.sum(m, lab, range(1, k + 1)); return lab == (np.argmax(s) + 1)
def prot(m,shell,H,chin):
    pr=m&~shell; lab,n=ndimage.label(pr)
    if not n: return 0,0,0
    s=ndimage.sum(pr,lab,range(1,n+1)); big=lab==(np.argmax(s)+1); yy,xx=np.nonzero(big); return big.sum()/H/H,(chin-yy.mean())/H,xx.mean()
pre={}
for v in VIEWS[:-1]:
    c=cams.cam(v); k=c.res/c.S*c.s; L=LM[v]; H=L['chin']-L['top']
    head=raster([(BV,BF,1)],v)>0; shell=cv2.dilate(head.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(.033*k)+1,)*2))>0
    m5=ndimage.binary_fill_holes(ndimage.binary_closing(hairmask(cv2.imread(f'{V5}/{v}.png'),L['chin']),iterations=4))
    pre[v]=(shell,H,L['chin'],prot(m5,shell,H,L['chin']))
grid=dict(cy=[1.55,1.57,1.59],cz=[-.08,-.095],tilt=[20,35,50],R=[.056,.064],dome=[.06,.075],squash=[1.0,1.2])
res=[]
for vals in itertools.product(*grid.values()):
    p=dict(knot.P); p.update(dict(zip(grid,vals))); p.update(wrap=0,drop_old=0,inner=.12,turns=2.3)
    h,_=knot.build(base,p); sc=0; per={}
    for v,(shell,H,chin,p5) in pre.items():
        lab=raster([(BV,BF,1),(h['V'],h['F'],2)],v); m3=lab==2; m3[chin:]=False; p3=prot(m3,shell,H,chin)
        e=abs(p3[0]-p5[0])+.25*abs(p3[1]-p5[1])+.25*abs(p3[2]-p5[2])/H
        if v=='head_front': e*=1.5
        sc+=e; per[v]=[round(float(x),3) for x in p3]
    res.append(dict(p={k:p[k] for k in grid},score=round(sc,4),per=per)); print(res[-1]['p'],res[-1]['score'],flush=True)
res.sort(key=lambda r:r['score']); json.dump(res,open(sys.argv[2],'w'),indent=1)
