"""Two continuous lip ribbons. Upper and lower weights are sampled separately outside the contact fold."""
from probe import *
from scipy.ndimage import gaussian_filter1d,maximum_filter
s=shots[0];P=project(s,v);body=d['Body/tri'];dep,idx,b=render(P,body)
im=cv2.imread(str(ref/'head_front.png'));g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(float)
xs=np.arange(462,566,2)
ys=gaussian_filter1d(np.argmin(g[550:565,xs],axis=0).astype(float)+550,1.45)
# Invert the raster camera for projected placement.
zero=project(s,np.zeros((1,3)))[0];J=project(s,np.eye(3))-zero
verts=[];inds=[];bc=[];uv=[];faces=[]
pix_depth=maximum_filter(dep,size=5)
for side in (-1,1):
    start=len(verts)
    for col,(x,y) in enumerate(zip(xs,ys)):
        taper=.45+.55*np.sin(np.pi*col/(len(xs)-1))**.55
        offset=(np.array([-3.8,-1.7,.1]) if side==-1 else np.array([.1,1.5,3.1]))*taper
        # Both layers ride their own rim for every MakeHuman key.
        sy=int(round(y+side*3.2));anchor=idx[sy,x];w=b[sy,x];local=np.r_[1-w.sum(),w]
        for row,dy in enumerate(offset):
            Y=y+dy
            z=pix_depth[int(round(Y)),x]+.00048
            verts.append((np.array([x+.5,Y+.5,z])-zero)@np.linalg.inv(J))
            uv.append(((x-450+.5)/128,1-(Y-538+.5)/48))
            inds.append(body[anchor]);bc.append(local)
        if col:
            a=start+3*(col-1)
            # Front normal points towards increasing Godot z.
            for j in range(2):faces.append([a+j,a+j+1,a+j+4,a+j+3])
verts=np.array(verts);inds=np.array(inds);bc=np.array(bc)
keys=d['Body/keys'];D=((keys[:,inds]-keys[:1,inds])*bc[None,:,:,None]).sum(2)
for name,mm in [('x_sing',7),('x_smile',4),('u_mouth-open',7)]:
    D[list(d['Body/key_names']).index(name),:,2]-=mm*.001
# SH de-light for each column and row interpolated from mesh normals for this camera.
shade=np.array(json.load(open(root/'build/o510_look.json'))['paint']['sh'])
vn=np.zeros_like(verts)
for f in faces:
    n=np.cross(verts[f[1]]-verts[f[0]],verts[f[3]]-verts[f[0]])
    vn[f]+=n
vn/=np.maximum(np.linalg.norm(vn,axis=1)[:,None],1e-12)
N=vn@(J*np.array([s['ortho']/1024,-s['ortho']/1024,1]))
a,b,c=N.T
light=np.c_[np.ones(len(N)),b,c,a,a*b,b*c,3*c*c-1,a*c,a*a-b*b]@shade
tex=im[538:586,450:578].astype(float)/255
Y,X=np.indices(tex.shape[:2]);xy=np.c_[(np.array(uv)[:,0]*128-.5),(1-np.array(uv)[:,1])*48-.5]
from scipy.interpolate import griddata
L=griddata(xy,light[:,::-1],(X,Y),method='nearest')
lin=np.where(tex<=.04045,tex/12.92,((tex+.055)/1.055)**2.4)/np.clip(L,.6,1.65)
srgb=np.where(lin<=.0031308,12.92*lin,1.055*lin**(1/2.4)-.055)
cv2.imwrite(str(root/'profile/seam.png'),np.uint8(np.clip(srgb*255+.5,0,255)))
np.savez(root/'profile/seam.npz',v=verts,delta=D,indices=inds,weights=bc,uv=uv,faces=faces,names=d['Body/key_names'])
