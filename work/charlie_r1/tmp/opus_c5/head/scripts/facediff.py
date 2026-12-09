"""facediff.py NEW BASE OUT.jpg : for each portrait, crop around changed-in-face pixels (red) on BASE | NEW."""
import sys,glob,os,json,cv2,numpy as np
sys.argv=sys.argv;N,B,out=sys.argv[1:4]
sys.path.insert(0,'/home/jade/Documents/vibesong/work/charlie_r1/tmp/opus_c3/scripts')
from scipy.ndimage import binary_fill_holes
def face(img):
    lab=cv2.cvtColor(img,cv2.COLOR_BGR2LAB).astype(int);skin=(lab[...,1]-128>9)&(lab[...,0]>90)&(lab[...,2]-128>12)
    skin=cv2.morphologyEx(skin.astype('uint8'),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lb,st,_=cv2.connectedComponentsWithStats(skin);k=1+np.argmax(st[1:,4])
    return binary_fill_holes(cv2.morphologyEx((lb==k).astype('uint8'),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))>0)
col={k:v['collar_row'] for k,v in json.load(open(f'metric/out/{B}/pixproof.json')).items()}
tiles=[]
for f in sorted(glob.glob(f'metric/out/{B}/head_*.png'))+[f'metric/out/{B}/zz_neutral_blink.png']:
    v=os.path.basename(f)[:-4];a=cv2.imread(f);b=cv2.imread(f'metric/out/{N}/{v}.png')
    d=np.abs(a.astype(int)-b.astype(int)).max(2)>0;fm=face(a)|face(b);fm[col.get(v,col['head_front_blink']):]=0;m=d&fm
    if not m.any():continue
    ys,xs=np.nonzero(m);cy,cx=int(np.median(ys)),int(np.median(xs));y0=max(0,cy-100);x0=max(0,cx-100)
    ta=a[y0:y0+200,x0:x0+200].copy();tb=b[y0:y0+200,x0:x0+200].copy();tb[m[y0:y0+200,x0:x0+200]]=(0,0,255)
    t=np.hstack([ta,tb]);cv2.putText(t,f'{v} {m.sum()} spread y{ys.min()}-{ys.max()} x{xs.min()}-{xs.max()}',(4,14),0,.4,(0,0,0),1);tiles.append(t)
    print(v,m.sum(),'y',ys.min(),ys.max(),'x',xs.min(),xs.max())
rows=[np.hstack(tiles[i:i+3]+[np.zeros_like(tiles[0])]*(3-len(tiles[i:i+3]))) for i in range(0,len(tiles),3)]
cv2.imwrite(out,np.vstack(rows))
