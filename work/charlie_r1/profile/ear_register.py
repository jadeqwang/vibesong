"""Fit ear root, helix, concha and lobe against the two frozen camera pairs, with a continuous cheek attachment."""
from probe import *
from scipy.spatial.distance import cdist
D=np.zeros_like(v)
# Three-quarter coordinates of helix root, posterior rim, concha, lower lobe plus their desired displacements.
# Separate profile offsets: positive along anterior Godot Z is forward.
for sign,shot,src,target,posterior in [
 (1,shots[1],[[710,385],[732,422],[680,444],[680,499]],[[704,385],[727,424],[658,453],[654,507]],[-.017,-.023,-.018,-.012]),
 (-1,shots[2],[[330,381],[312,424],[357,442],[363,491]],[[331,382],[311,425],[376,447],[391,507]],[-.021,-.024,-.020,-.014])]:
    pp=project(shot,v);E=(d['Body/w_ears']>.1)&(v[:,0]*sign>0)
    src=np.array(src);target=np.array(target);anchors=v[np.flatnonzero(E)[cKDTree(pp[E,:2]).query(src)[1]]]
    J=(project(shot,np.eye(3))-project(shot,np.zeros((3,3))))[:,:2]
    dz=np.array(posterior);move=np.c_[((target-src-dz[:,None]*J[2])@np.linalg.inv(J[:2]))*.85,dz]
    # Interpolated deformations reach the skull and cheek behind the pinna, avoiding a detached flap.
    B=np.exp(-.5*cdist(v/[.020,.019,.022],anchors/[.020,.019,.022],'sqeuclidean'))
    K=np.exp(-.5*cdist(anchors/[.020,.019,.022],anchors/[.020,.019,.022],'sqeuclidean'))
    C=np.linalg.solve(K+.35*np.eye(len(K)),move)
    D+=B@C
D+=np.load(root/'profile/ear_inner.npy')*.65
np.save(root/'profile/ear_register.npy',D)
print('ear RMS/max mm',np.linalg.norm(D[d['Body/w_ears']>.1],axis=1).mean()*1e3,np.linalg.norm(D,axis=1).max()*1e3)
