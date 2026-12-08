"""Build a thin upper lid inside each open socket. The rim is depth-tested against the original face."""
from pathlib import Path
from PIL import Image
from scipy.interpolate import PchipInterpolator
import numpy as np
def patches(S):
 # Upper canthus-to-canthus border on the native 640 x 360 diagnostic eye camera,
 # and the relaxed free edge. Slight overlap lets the face hide the join.
 curves=[('RightEye',[264,271,282,295,308,320,330,340,346],
          [190,181,176,175,176,179,184,191,204],[193,192,192,192,192,193,195,199,205],.054),
         ('LeftEye',[423,431,442,453,464,474,482],
          [210,198,188,181,177,176,178],[210,203,197,193,188,183,178],.090)]
 native=np.asarray(Image.open('audit/ag14eyes/eye_-16_0.png').convert('RGB'))
 q,x=S.r.fk(S.pose);res=[]
 for side,grid,top,edge,dep in curves:
  nx,ny=48,9;u=np.linspace(0,1,nx);xx=grid[0]+np.ptp(grid)*u
  roof=PchipInterpolator(grid,top)(xx)-3.;lower=PchipInterpolator(grid,edge)(xx);geom=[];indices=[]
  # Sample skin immediately above the crease. Leave a dark lash at the free edge.
  w,h=256,64;su=np.linspace(0,1,w);sx=grid[0]+np.ptp(grid)*su
  sy=PchipInterpolator(grid,top)(sx)
  skin=np.stack([np.median(native[max(0,int(yy)-9):int(yy)-4,int(xc)-1:int(xc)+2],axis=(0,1)) for xc,yy in zip(sx,sy)])
  t=np.linspace(0,1,h)[:,None,None];fade=np.sin(np.pi*su)[None,:,None]**.46
  soft=(.04+.20*t**1.7)*fade
  ink=np.clip((t-.72)/.25,0,1)**1.7*fade*.9
  rgb=(skin[None]*(1-soft))*(1-ink)+np.array([61,40,31])*ink
  im=Image.fromarray(np.uint8(np.clip(rgb,0,255)))
  U,V=np.meshgrid(u,np.linspace(0,1,ny));griduv=np.c_[U.ravel(),V.ravel()]
  # Sink both ends under the canthi. A small curved cross-section lets the
  # upper lid clear the corneal apex and tuck back at its lash edge.
  rim=S.hit(np.c_[xx,roof-3])['Body'][0];rim=np.clip(rim,dep-.012,dep+.009)+.001
  for j in range(ny):
   f=j/(ny-1);ys=roof+(lower-roof)*f
   start,d=S.rays(np.c_[xx,ys]);ds=(1-f)*rim+f*(dep+.00016*(xx-xx.mean()))-.0009*np.sin(f*np.pi)*np.sin(u*np.pi)
   geom.extend(start+d*ds[:,None])
   if j:
    for k in range(nx-1):
     a=(j-1)*nx+k;indices.extend([[a,a+nx,a+1],[a+1,a+nx,a+nx+1]])
  P=q['Head'].inv().apply(np.array(geom)-x['Head'])+S.r.pos['Head']
  n=np.tile(q['Head'].inv().apply(-d[0]),(len(P),1));J=np.zeros((len(P),4),int);J[:,0]=S.r.bi['Head'];W=np.zeros_like(J,float);W[:,0]=1.
  res.append((side,P,n,griduv,np.array(indices),J,W,im))
 return res
