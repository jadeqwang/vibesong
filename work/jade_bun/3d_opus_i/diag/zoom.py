import sys,json; sys.path.insert(0,'.'); from lib3d import *
hp=sys.argv[1]; out=sys.argv[2]; views=sys.argv[3].split(',')
h=np.load(hp); g=GLB(CORE); BV,BF=load_mesh(g,'Body'); BF=BF[BV[BF][:,:,1].min(1)>1.25]
pal=[(200,60,200),(60,160,60),(60,200,200),(60,200,60),(60,60,220),(220,80,60),(200,160,60)]
part=np.zeros(len(h['V']),int); s=0
for i,(n,e) in enumerate(json.load(open(hp.replace('.npz','_parts.json')))): part[s:e]=i; s=e
fc=np.array([pal[i] for i in part[h['F'][:,0]]],float)
dark=np.tile([45,42,40.],(len(h['F']),1))
t=[]
for v in views:
    for col in (fc,dark):
        im=raster_col([(BV,BF,np.tile([150,175,215.],(len(BF),1))),(h['V'],h['F'],col)],v)
        t.append(cv2.resize(im[60:780,150:1000],(500,424)))
    a=cv2.imread(f'{V5}/{v}.png'); t.append(cv2.resize(a[60:780,150:1000],(500,424)))
cv2.imwrite(out,np.vstack([np.hstack(t[i:i+3]) for i in range(0,len(t),3)]))
