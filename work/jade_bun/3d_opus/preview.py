"""Fast CPU preview: hair (by region, flow-shaded) + head + pencils in given v5 cameras, next to the v5 painting.
usage: preview.py HAIR.npz OUT.jpg [PENCILS_prev.npz] [views...]"""
import sys; sys.path.insert(0,'.')
from lib3d import *
hp,out=sys.argv[1:3]; pp=sys.argv[3] if len(sys.argv)>3 and sys.argv[3].endswith('.npz') else None
views=[a for a in sys.argv[3:] if a.startswith('head_')] or VIEWS
h=np.load(hp); g=GLB(CORE); BV,BF=load_mesh(g,'Body'); BF=BF[BV[BF][:,:,1].min(1)>1.25]
cols={1:(70,70,80),2:(60,90,140),3:(120,80,60),4:(40,130,60),5:(150,60,150)}
r=h['region'][h['F'][:,0]]; FC=np.array([cols.get(int(x),(90,90,90)) for x in r],float)
parts=[(BV,BF,np.tile([150,170,215.],(len(BF),1))),(h['V'],h['F'],FC)]
if pp: P=np.load(pp); parts.append((P['V'],P['F'],P['FC'].astype(float)))
rows=[]
for v in views:
    a=raster_col(parts,v); b=cv2.imread(f'{V5}/{v}.png'); rows.append(np.hstack([b[100:820],a[100:820]]))
im=np.vstack([np.hstack(rows[i:i+2]) if i+1<len(rows) else np.hstack([rows[i],np.full_like(rows[i],255)]) for i in range(0,len(rows),2)])
cv2.imwrite(out,cv2.resize(im,None,fx=.35,fy=.35))
