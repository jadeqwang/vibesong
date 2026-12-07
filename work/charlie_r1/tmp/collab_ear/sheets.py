"""tmp/collab_ear/sheets.py ORBDIR OUTDIR [ORBDIR_B] : labelled contact sheets of the dense ear orbit (COLLAB ears).
ear2x_<S>_<pitch>_<n>.jpg = 4x2 grid of e_ ear-root crops at 384 px (= 2x whole-head scale); head_<S>_<pitch>_<n>.jpg = 4x2 of o_ 640 views at 384.
With ORBDIR_B each cell = A|B pair (attributed, for self-check)."""
import sys,os,cv2,numpy as np
A=sys.argv[1]; out=sys.argv[2]; B=sys.argv[3] if len(sys.argv)>3 else None; os.makedirs(out,exist_ok=True)
def cell(n,s=384):
    ims=[]
    for d in ([A,B] if B else [A]):
        p=f'{d}/{n}.png'
        if not os.path.exists(p): return None
        ims.append(cv2.resize(cv2.imread(p),(s,s),interpolation=cv2.INTER_AREA))
    im=np.hstack(ims); cv2.putText(im,n,(5,16),0,.5,(0,0,255),1,cv2.LINE_AA); return im
def grid(names,fn,cols=4):
    cs=[c for c in map(cell,names) if c is not None]
    if not cs: return
    cols=cols if not B else 2
    for k in range(0,len(cs),cols*2):
        ch=cs[k:k+cols*2]; rows=[]
        for r in range(0,len(ch),cols):
            row=ch[r:r+cols]; row+= [np.full_like(cs[0],213)]*(cols-len(row)); rows.append(np.hstack(row))
        cv2.imwrite(f'{out}/{fn}_{k//(cols*2)}.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,93])
for S in 'RL':
    for k,nm in (('e','ear2x'),('o','head')):
        grid([f'{k}_{S}{y:03d}_pp0' for y in list(range(10,111,5))+[130,150]],f'{nm}_{S}_pp0')
        for p in ('pm15','pp15'): grid([f'{k}_{S}{y:03d}_{p}' for y in range(10,111,10)],f'{nm}_{S}_{p}')
        grid([f'{k}_{e}_{S}{y:03d}' for e in ('smile','sing') for y in (45,75)],f'{nm}_{S}_expr')
print(sorted(os.listdir(out)))
