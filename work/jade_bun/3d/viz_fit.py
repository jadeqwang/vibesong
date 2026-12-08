"""Preview: Jade Body (flat skin) + hair npz (dark, shaded) [+ pencils npz] in all 7 views beside v5."""
import sys; sys.path.insert(0,'.'); from lib3d import *
hair=sys.argv[1]; out=sys.argv[2]; extra=sys.argv[3:]
g=GLB(CORE); BV,BF=load_mesh(g,'Body'); EV,EF=load_mesh(g,'Eyes')
keep=BV[BF][:,:,1].min(1)>1.25; BF=BF[keep]
h=np.load(hair); parts=[(BV,BF,np.tile([150,170,225],(len(BF),1)).astype(float)),(EV,EF,np.tile([60,60,60],(len(EF),1)).astype(float)),(h['V'],h['F'],np.tile([45,42,40],(len(h['F']),1)).astype(float))]
for e in extra:
    p=np.load(e); parts.append((p['V'],p['F'],p['FC'].astype(float)))
rows=[]
for v in VIEWS:
    a=cv2.imread(f'{V5}/{v}.png'); b=raster_col(parts,v)
    rows.append(np.hstack([cv2.resize(a,(410,512)),cv2.resize(b,(410,512))]))
blank=np.zeros_like(rows[0]); rows.append(blank)
cv2.imwrite(out,np.vstack([np.hstack(rows[i:i+2]) for i in range(0,8,2)]))
