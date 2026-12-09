import sys,json; sys.path.insert(0,'.'); from lib3d import *
hp=sys.argv[1]; out=sys.argv[2]; pj=hp.replace('.npz','_parts.json')
h=np.load(hp); g=GLB(CORE); BV,BF=load_mesh(g,'Body'); BF=BF[BV[BF][:,:,1].min(1)>1.25]
pal=[(200,60,200),(60,160,60),(60,200,200),(60,200,60),(60,60,220),(220,80,60),(200,160,60),(120,120,120)]
part=np.zeros(len(h['V']),int); s=0
for i,(n,e) in enumerate(json.load(open(pj))): part[s:e]=i; s=e
fc=np.array([pal[i] for i in part[h['F'][:,0]]],float)
views=sys.argv[3].split(',') if len(sys.argv)>3 else ['head_profile_l','head_profile_r','head_q34_l','head_front','head_back']
tiles=[]
for v in views:
    im=raster_col([(BV,BF,np.tile([150,180,230.],(len(BF),1))),(h['V'],h['F'],fc)],v)
    tiles.append(cv2.resize(im[100:900,112:912],(400,400)))
cv2.imwrite(out,np.hstack(tiles))
