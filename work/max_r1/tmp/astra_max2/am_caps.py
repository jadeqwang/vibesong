"""Cap width at the armhole, from the visible sleeve panels at a fixed drawing row."""
from am_standing import *
from ab3b_project import project
from ab_build import GLB,primitive
from ab_rest import rotations
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def capmask(g,v,reg):
 X,uv,F=project(g,v,'MaxShirt',reg);pr=primitive(g,'MaxShirt')
 A=F.ravel();B=F[:,[1,2,0]].ravel();_,L=connected_components(coo_matrix((np.ones(len(A)),(A,B)),shape=(len(X),len(X))),directed=False)
 sleeve=np.zeros(len(X),bool)
 for k in np.unique(L):
  sel=L==k
  if np.max(abs(X[sel,0]))>.29 and np.max(X[sel,1])>1.25:sleeve[sel]=1
 # Painter's order on the skinned triangles resolves the back sleeve in profile.
 from ab_measure import HERE
 cam=json.load(open(HERE/'audit/ab2/body_cam.json'))[list(VIEWS).index(v)]
 # Depth through a third projection component, using the same pose and rest globals.
 from ab_build import node_globals
 parent,rot,_=rotations(g,cam['pose']);wg=node_globals(g.J);rest=np.stack([wg[j][:3,3] for j in g.J['skins'][0]['joints']]);posed=rest.copy()
 for j,ip in enumerate(parent):
  if ip>=0:posed[j]=posed[ip]+rot[ip]@(rest[j]-rest[ip])
 a=pr['attributes'];j=g.get(a['JOINTS_0']);w=g.get(a['WEIGHTS_0'])
 P=((np.einsum('nvij,nvj->nvi',rot[j],X[:,None]-rest[j])+posed[j])*w[:,:,None]).sum(1)
 depth=P@(np.array(cam['pos'])-cam['target'])
 img=np.zeros(art.shape[:2],np.uint8)
 for f in F[np.argsort(depth[F].mean(1))]:cv2.fillConvexPoly(img,np.rint(uv[f]*16).astype('int32'),int(sleeve[f[0]]),shift=4)
 return img
