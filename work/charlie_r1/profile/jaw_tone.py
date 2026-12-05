"""Low-frequency albedo correction on the real skin UVs, protecting texels exposed in primary views."""
from probe import *
from scipy import ndimage
import struct
tag=sys.argv[1]
base=np.load(root/f'build/{tag}_base.npz')
V=base['Body/V'];t=base['Body/tri'];tm=base['Body/tri_mat'];uv=base['Body/loop_uv'][base['Body/tri_loop']]
# Read the texture that actually ships, including the accepted grain.
buf=(root/f'build/{tag}.glb').read_bytes();js=struct.unpack_from('<I',buf,12)[0];doc=json.loads(buf[20:20+js])
mat=next(m for m in doc['materials'] if m['name']=='JadeSkinPaint')
ti=mat['pbrMetallicRoughness']['baseColorTexture']['index'];im=doc['images'][doc['textures'][ti]['source']]
view=doc['bufferViews'][im['bufferView']];off=28+js+view.get('byteOffset',0)
tex=cv2.imdecode(np.frombuffer(buf[off:off+view['byteLength']],np.uint8),cv2.IMREAD_COLOR)
# A 1024 gain field ensures high-frequency grain and fine albedo survive.
N=1024;den=np.zeros((N,N),np.float32);num=np.zeros((N,N,3),np.float32)
def clamp(x):return np.clip(x,0,1)
for s in shots[:5]:
    name=s['name'];q=project(s,V);dep,ix,w=render(q,t)
    dep_other=np.full(dep.shape,-np.inf)
    for ob in ['CharlieCurls','CharlieCap','Eyes','Lash']:
        # Lash cards include transparent bounds and sit above the ROI.
        if ob=='Lash':continue
        od,*_=render(project(s,base[ob+'/V']),base[ob+'/tri']);dep_other=np.maximum(dep_other,od)
    y,x=np.where((ix>=0)&(dep>=dep_other)&(tm[ix]==0))
    j=ix[y,x];bc=np.c_[1-w[y,x].sum(1),w[y,x]]
    pos=(V[t[j]]*bc[:,:,None]).sum(1)
    ax,height,z=abs(pos[:,0]),pos[:,1],pos[:,2]
    # Side of mandible, submental zone and neck transition. Exclude lip and ear.
    wt=clamp((1.442-height)/.014)*clamp((height-1.308)/.019)*clamp((z+.027)/.022)
    wt*=clamp((1.422+(.10-z)*.25-height)/.015)
    # Keep the reference and the rendered surface at least five pixels inside a skin area.
    rf=cv2.imread(str(ref/(name+'.png')));col=cv2.imread(str(root/f'metric/out/{tag}/{name}.png'))
    def warm(im):
        b,g,r=im.astype(np.int16).transpose(2,0,1)
        return cv2.erode(((r-b>27)&(r-g>14)&(r>98)).astype('uint8'),np.ones((9,9),'uint8'))>0
    wt*=warm(rf)[y,x]&warm(col)[y,x]
    take=wt>.01;pts=(uv[j[take]]*bc[take,:,None]).sum(1);i=np.clip((pts[:,0]*N).astype(int),0,N-1);k=np.clip(((1-pts[:,1])*N).astype(int),0,N-1)
    ratio=2.15*np.log((rf[y[take],x[take]].astype(float)+3)/(col[y[take],x[take]].astype(float)+3))
    if 'profile' not in name:wt*=3.5
    np.add.at(den,(k,i),wt[take]);np.add.at(num,(k,i),np.clip(ratio,-.60,.60)*wt[take,None])
blur=lambda a:cv2.GaussianBlur(a,(0,0),2.1)
gain=blur(num)/np.maximum(.12,blur(den))[:,:,None]*clamp(blur(den)/.55)[:,:,None]
gain=cv2.resize(np.clip(gain,-.32,.32),tex.shape[1::-1],interpolation=cv2.INTER_LINEAR)
tex=np.clip(np.rint((tex.astype('float32')+3)*np.exp(gain*.82/2.15)-3),0,255).astype('uint8')
cv2.imwrite(str(root/'profile/jaw_skin.png'),tex)
print('corrected texels:',int((np.max(abs(gain),2)>.008).sum()))
