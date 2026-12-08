"""Head-tag proof: per portrait, pixels that differ between metric/out/NEW and metric/out/BASE, split into
face (inside the filled skin region of BASE and NEW: skin + eyes/brows/nose/mouth holes) vs elsewhere (cap/hair/background).
usage: oc_faceproof.py NEW BASE  -> metric/out/NEW/faceproof.json + view/NEW_faceproof.jpg"""
import sys,glob,os,json,cv2,numpy as np
from scipy.ndimage import binary_fill_holes
N,B=sys.argv[1:3];res={};tiles=[]
col={k:v['collar_row'] for k,v in json.load(open(f'metric/out/{B}/pixproof.json')).items()}
def face(img):
    lab=cv2.cvtColor(img,cv2.COLOR_BGR2LAB).astype(int);skin=(lab[...,1]-128>9)&(lab[...,0]>90)&(lab[...,2]-128>12)
    skin=cv2.morphologyEx(skin.astype('uint8'),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lb,st,_=cv2.connectedComponentsWithStats(skin);k=1+np.argmax(st[1:,4])
    return binary_fill_holes(cv2.morphologyEx((lb==k).astype('uint8'),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))>0)
for f in sorted(glob.glob(f'metric/out/{B}/head_*.png'))+sorted(glob.glob(f'metric/out/{B}/zz_neutral_blink.png')):
    v=os.path.basename(f)[:-4];a=cv2.imread(f);b=cv2.imread(f'metric/out/{N}/{v}.png')
    if b is None:continue
    d=np.abs(a.astype(int)-b.astype(int)).max(2)>0;fm=face(a)|face(b);cr=col.get(v,col.get('head_front_blink'));fm[cr:]=False;d_above=d.copy();d_above[cr:]=False
    res[v]=dict(collar_row=cr,changed_above_collar=int(d_above.sum()),changed_total=int(d.sum()),changed_in_face=int((d&fm).sum()),face_px=int(fm.sum()))
    t=a.copy();t[fm]=(t[fm]*.6+np.array([0,90,0])*.4).astype('uint8');t[d]=(0,0,255);tiles.append(cv2.resize(t,(256,256)))
json.dump(res,open(f'metric/out/{N}/faceproof.json','w'),indent=1)
rows=[np.hstack(tiles[i:i+7]+[np.zeros_like(tiles[0])]*(7-len(tiles[i:i+7]))) for i in range(0,len(tiles),7)]
cv2.imwrite(f'view/{N}_faceproof.jpg',np.vstack(rows))
print('FACEPROOF',N,'vs',B,'changed above collar',sum(r['changed_above_collar'] for r in res.values()),'in face',sum(r['changed_in_face'] for r in res.values()),res)
