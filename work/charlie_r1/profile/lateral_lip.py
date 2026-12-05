"""Fair the profile of the closed lip and philtrum while preserving frontal lip height and width."""
from probe import *
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator
base=np.load(root/'build/a67_base.npz');P=base['Body/V']
targets=[];existing=[]
# Work at the actual profile cameras, using subpixel sampling along the median sagittal plane.
H=np.linspace(1.392,1.473,490);Z=np.linspace(.074,.165,360)
Y,zz=np.meshgrid(H,Z,indexing='ij');plane=np.c_[np.zeros(Y.size),Y.ravel(),zz.ravel()]
for shot in shots[3:5]:
    refline,modelline,_,_,im=samples(shot,P)
    projected=project(shot,plane).reshape(*Y.shape,3)
    ys=projected[:,:,1].ravel()
    for lines,results in [(refline,targets),(modelline,existing)]:
        edge=np.interp(ys,np.arange(1024),gaussian_filter1d(lines[:,0].astype(float),1)).reshape(Y.shape)
        depth=Z[np.argmin(abs(projected[:,:,0]-edge),axis=1)]
        results.append(depth)
refz=np.mean(targets,0);oldz=np.mean(existing,0)
# The silhouette is the envelope of the central lip. Broader central vertices should sit a little inside it.
def ramp(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def correction(P):
    x,y,z=P.T
    rz=np.interp(y,H,refz)
    oz=np.interp(y,H,oldz)
    radial=(abs(x)/.025)**1.8*.008
    depth=z+radial
    source=ramp((depth-oz+.014)/.012)
    area=(1-ramp((abs(x)-.009)/.024))*ramp((y-1.395)/.008)*(1-ramp((y-1.447)/.009))
    dz=(rz-oz)*.88
    # Remove the small high-amplitude spikes beyond the new contact contour.
    dz-=np.maximum(0,depth+dz-rz-.0005)*.9
    return area*source*np.clip(dz,-.009,.008)
D=np.zeros_like(P);D[:,2]=correction(P);np.save(root/'profile/lip_profile.npy',D)
L=base['CharlieLipRims/V'];dl=np.zeros_like(L);dl[:,2]=correction(L);np.save(root/'profile/rim_shift.npy',dl)
for i in range(0,len(H),40):print(round(H[i],3),round((refz[i]-oldz[i])*1000,1))
# Save direct A/B scores of the nose-to-chin outline in a second distinct crop.
for shot in shots[3:5]:
    for tag,pp in [('o510',P),('trial',P+D)]:
        r,m,*_=samples(shot,pp);sl=slice(485,595)
        print(shot['name'],tag,np.abs(r[sl,0]-m[sl,0]).mean())
