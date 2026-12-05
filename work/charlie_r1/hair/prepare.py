"""Build registered cap and curl shells from Charlie's approved generated sculpts."""
from pathlib import Path
import json
import numpy as np
from scipy import sparse,ndimage
from scipy.sparse.csgraph import connected_components
from PIL import Image
import trimesh, cv2
W=Path(__file__).resolve().parent
D=W.parent/'d'
K=.00043
U0=513.5
V0=408.
Z0=1.4788
ref=W.parents[2]/'assets/concepts/charlie_turn_r1'

def rodin():
    s=trimesh.load(D/'gen/rodin2_mv5/model_mesh.glb',process=False)
    geo=next(iter(s.geometry.values()))
    v=geo.vertices[:,[0,2,1]].copy();v[:,1]*=-1
    vc=(v.min(0)+v.max(0))/2; scale=1.368; grid=int(scale*768)
    v=(v-vc)*(grid*K/(v.max(0)-v.min(0)).max()/1.05)
    v[:,0]+=(512-2-U0)*K;v[:,2]+=Z0-(512+22-V0)*K
    im=np.asarray(geo.visual.material.emissiveTexture.convert('RGB'))
    uv=geo.visual.uv.copy()
    pix=im[np.clip(((1-uv[:,1])*len(im)).astype(int),0,len(im)-1),np.clip((uv[:,0]*im.shape[1]).astype(int),0,im.shape[1]-1)]
    return v,geo.faces,uv[geo.faces],pix/255,im

def get_g(name):
    z=np.load(D/f'{name}.npz')
    return z['v'],z['tri'],z['tuv'],z['col'],np.asarray(Image.open(D/f'{name}_tex.png').convert('RGB'))

def adjacency(v,t):
    _,uu=np.unique(np.round(v,5),axis=0,return_inverse=True);uq=uu[t]
    e=np.concatenate((uq[:,[0,1]],uq[:,[1,2]],uq[:,[2,0]]))
    adj=sparse.csr_matrix((np.ones(len(e),dtype=bool),e.T),shape=(uu.max()+1,)*2);adj=adj+adj.T
    return uu,adj

def connected(inc, uu,adj, take=1):
    counts=np.bincount(uu)
    votes=np.bincount(uu,weights=inc.astype(float))
    ok=np.flatnonzero(votes/counts>=.5)
    _,labels=connected_components(adj[ok][:,ok],directed=False)
    sizes=np.bincount(labels)
    keep=np.argsort(sizes)[-take:]; x=np.zeros(len(counts),bool);x[ok]=np.isin(labels,keep)
    return x[uu]

def component(v,t,c,part):
    x,y,z=v.T;r,g,b=(c*255).T
    uu,adj=adjacency(v,t)
    if part=='cap':
        # The underside is dark brown. Find the seam from beige vertices at each angle,
        # then follow its connected surface, including the overhanging bill.
        ang=np.arctan2(x,-(y-.015)); n=160
        bin=((ang/(2*np.pi)+.5)*n).astype(int)%n
        candidate=(z>1.485)&(r>97)&(r-g<55)&(b>45)
        # Prevent the forehead at the centre of the aperture seeding the underside.
        base=np.interp(np.cos(ang),[-1,0,.6,1],[1.495,1.50,1.516,1.544])
        candidate &= z>base
        lower=np.array([np.quantile(z[(bin==i)&candidate],.025) if np.any((bin==i)&candidate) else np.nan for i in range(n)])
        k=np.flatnonzero(np.isfinite(lower));lower=np.interp(np.arange(n),k,lower[k],period=n)
        lower=ndimage.median_filter(lower,7,mode='wrap')
        inc=(z>lower[bin]-.0035)
    else:
        inc=(r<91)&(z>1.389)&(r-b<45)
        # Eyelash/lid, eyebrows, ear recesses and the neck never seed the hair component.
        inc &= ~((np.abs(x)<.061)&(y<-.038)&(z<1.501))
        if part=='fringe':
            # Avoid picking up the dark recess directly under the fabric fold.
            maxz=np.interp(np.cos(np.arctan2(x,-(y-.015))),[-1,0,.65,1],[1.532,1.55,1.568,1.58]);inc&=z<maxz
    inc=connected(inc,uu,adj)
    # Fill tiny holes from the colour texture then make a stable one-ring boundary.
    ids=np.flatnonzero(~np.bincount(uu,weights=inc.astype(float)).astype(bool))
    _,lbl=connected_components(adj[ids][:,ids],directed=False)
    counts=np.bincount(lbl);fill=np.zeros(adj.shape[0],bool);fill[ids]=counts[lbl]<60
    inc|=fill[uu]
    return inc[t].sum(1)>=2

def extract(part,src):
    v,t,uv,c,im=src;faces=component(v,t,c,part)
    idx,remap=np.unique(t[faces],return_inverse=True); p=v[idx].copy(); tri=remap.reshape(-1,3)
    print(part,len(p),len(tri),'raw',p.min(0),p.max(0))
    if part=='cap':
        # Match the slight tilt and height of the illustrated newsboy.
        p[:,0]=p[:,0]*1.005+.001
        # Rodin is already in the front skin-fit frame. Measured top and lower rim.
        p[:,2]=1.529+(p[:,2]-1.529)*.99
    elif part=='fringe':
        p[:,0]=.965*p[:,0]-.001
        # Nape and side curls on the drawing hang a little further below the ears.
        ang=np.arctan2(p[:,0],-(p[:,1]-.015))
        low=np.clip((1.49-p[:,2])/.065,0,1);p[:,2]-=.008*low
        # Keep the thicker cap model from pushing the temples outside the smaller bill.
        p[:,0]*=1-.048*np.clip((p[:,2]-1.51)/.043,0,1)
    else:
        # Register the single-view skull in depth using bridge/chin surface against the capped G.
        # Front pixels (eye, jaw and ears) are otherwise in the same character frame.
        p[:,1]+=.009
    # Compact UV bounding boxes then resize the source atlas. Only colour belonging to this
    # garment is sampled on export. Diffuse maps stay external to the scripts and packed in blend.
    uv=uv[faces].copy();lo=uv.reshape(-1,2).min(0);hi=uv.reshape(-1,2).max(0)
    w,h=im.shape[1],im.shape[0];bbox=np.clip(np.r_[np.floor([lo[0]*w,(1-hi[1])*h])-2,np.ceil([hi[0]*w,(1-lo[1])*h])+2],0,[w,h,w,h]).astype(int)
    l,u,r,b=bbox; tex=Image.fromarray(im[u:b,l:r]);uv[:,:,0]=(uv[:,:,0]*w-l)/(r-l);uv[:,:,1]=1-((1-uv[:,:,1])*h-u)/(b-u)
    if part=='cap':
        # Preserve the Rodin cloth grain; shift its peach tint to the reference's camel beige.
        im1=np.asarray(tex).astype(np.float32)
        gray=im1@np.array([.30,.59,.11],np.float32)
        vals=np.clip((gray-170)*.84+169,10,230)
        tex=Image.fromarray(np.clip(vals[:,:,None]*[1.18,.994,.81],0,255).astype('uint8'))
    tex.thumbnail((2048,2048),Image.Resampling.LANCZOS);tex.save(W/f'{part}.jpg',quality=94)
    np.savez_compressed(W/f'{part}.npz',v=p,tri=tri,uv=uv)
if __name__=='__main__':
    extract('cap',rodin()); extract('fringe',get_g('g_h')); extract('crown',get_g('g_nocap_h'))
