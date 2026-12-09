"""Blind plates: A | Drawing | B, two readers with mirrored side assignment, one identical-pair control each.
usage: plates.py NAME BEFORE_FOLDER AFTER_FOLDER [scales: fig,torso,shoulder]  (standing basebody folders)"""
import sys,json,random,cv2,numpy as np
from pathlib import Path
from am_standing import registered,art
def views(folder):return {v:im for v,d,im,m,reg in registered(folder)}
def boxes(v,scale):
    cx={'front':230,'q34':582,'side':890,'back':1278}[v]
    if scale=='fig':return np.s_[30:975,cx-200:cx+200]
    if scale=='torso':return np.s_[180:430,cx-160:cx+160]
    if scale=='arms':return np.s_[400:630,cx-175:cx+175]
    if scale=='shoulder':
        return np.s_[215:335,cx-130:cx+130]
def label(img,t):
    img=img.copy();cv2.putText(img,t,(10,30),cv2.FONT_HERSHEY_SIMPLEX,0.9,(0,0,0),2,cv2.LINE_AA);return img
def pack(name,before,after,scales=('fig','torso')):
    A=views(before);B=views(after);rows=[]
    for sc in scales:
        for v in ('front','q34','side','back'):
            c=boxes(v,sc);rows.append((f'{v}/{sc}',A[v][c],art[c],B[v][c]))
    rows.insert(1,('repeat',rows[0][1],rows[0][2],rows[0][1]))
    rows.insert(len(rows)//2+1,('repeat',rows[len(rows)//2][3],rows[len(rows)//2][2],rows[len(rows)//2][3]))
    key={}
    for rid,swap in (('r1',False),('r2',True)):
        dest=Path('blind')/name/rid;dest.mkdir(parents=True,exist_ok=True);key[rid]={}
        for i,(v,a,r,b) in enumerate(rows):
            flip=swap^(i%2==0);L_,R_=(b,a) if flip else (a,b)
            h=r.shape[0];s=1 if h>600 else 2.4 if h<200 else 1.6
            tiles=[cv2.resize(t,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC) for t in (L_,r,R_)]
            gap=np.full((tiles[0].shape[0],16,3),255,np.uint8)
            img=np.hstack([label(tiles[0],'A'),gap,label(tiles[1],'Drawing'),gap,label(tiles[2],'B')])
            fn=f'plate_{i+1:02d}.png';cv2.imwrite(str(dest/fn),img)
            key[rid][fn]=dict(view=v,A='same' if v=='repeat' else ('new' if flip else 'before'),B='same' if v=='repeat' else ('before' if flip else 'new'))
    Path(f'audit/{name}_key.json').write_text(json.dumps(key,indent=1));print(len(rows),'plates per reader')
if __name__=='__main__':pack(sys.argv[1],sys.argv[2],sys.argv[3],tuple(sys.argv[4].split(',')) if len(sys.argv)>4 else ('fig','torso'))
