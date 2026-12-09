"""CPU preview: v5 | 3D flat-shaded hair (region 4 tinted) for 4 views -> OUT.jpg. usage: pv.py HAIR.npz OUT.jpg [PENCILS.npz]"""
import sys; sys.path.insert(0,'.'); from lib3d import *
h=np.load(sys.argv[1]); g=GLB(CORE); BV,BF=load_mesh(g,'Body'); BF=BF[BV[BF][:,:,1].min(1)>1.25]
reg=h['region'][h['F'][:,0]]; col=np.where((reg==4)[:,None],[[70,60,90]],[[60,60,60]]).astype(float)
parts=[(BV,BF,np.tile([[150,170,220]],(len(BF),1)).astype(float)),(h['V'],h['F'],col)]
if len(sys.argv)>3:
    Pn=np.load(sys.argv[3])
    for k in Pn.files:
        if k.endswith('/V'):
            b=k[:-2]; parts.append((Pn[k].astype(float),Pn[b+'/F'],np.tile(np.array(Pn[b+'/rgba'][:3])[::-1]*255,(len(Pn[b+'/F']),1))))
rows=[]
for v in ['head_front','head_profile_l','head_profile_r','head_back','head_q34_l']:
    a=cv2.imread(f'{V5}/{v}.png'); b=raster_col(parts,v)
    rows.append(np.hstack([a,b])[100:1000:2,::2])
cv2.imwrite(sys.argv[2],np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85])
