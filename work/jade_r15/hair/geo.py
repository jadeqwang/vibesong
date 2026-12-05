# Blender-side helpers
import bpy, bmesh, numpy as np, heapq
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
H='/home/jade/Documents/vibesong/work/jade_r15/hair'
P=np.load(H+'/ref_pre.npz'); VIEWS=[str(v) for v in P['views']]
def cam(v):
    a=P[v+'_cam']; return dict(t=a[0:3],r=a[3:6],u=a[6:9],d=a[9:12],S=a[12])
def b2g(v): return np.stack([v[:,0],v[:,2],-v[:,1]],1)
def proj(c,vb,res=1024):
    g=b2g(vb)-c['t']; return np.stack([res/2+g@c['r']/c['S']*res, res/2-g@c['u']/c['S']*res],1)
def camdir(c): d=c['d']; return np.array([d[0],-d[2],d[1]])
def mask_at(m,px):
    ix=np.round(px[:,0]).astype(int); iy=np.round(px[:,1]).astype(int); ok=(ix>=0)&(ix<1024)&(iy>=0)&(iy<1024)
    return np.where(ok,m[np.clip(iy,0,1023),np.clip(ix,0,1023)],False),ok
def mesh_np(o):
    me=o.data; me.calc_loop_triangles(); v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',v)
    t=np.zeros(len(me.loop_triangles)*3,dtype=np.int32); me.loop_triangles.foreach_get('vertices',t); return v.reshape(-1,3),t.reshape(-1,3)
def bvh(v,t): return BVHTree.FromPolygons([Vector(x) for x in v],[tuple(int(i) for i in x) for x in t])
def tri_normals(v,t):
    n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def edges_of(t):
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); u,c=np.unique(e,axis=0,return_counts=True); return u,c
def adjacency(n,E):
    adj=[[] for _ in range(n)]
    for a,b in E: adj[a].append(b); adj[b].append(a)
    return adj
def dijkstra(v,adj,src,maxd=0.2):
    dist=np.full(len(v),1e9); near=np.full(len(v),-1,dtype=np.int64); h=[]
    for s in src: dist[s]=0; near[s]=s; h.append((0.0,int(s)))
    heapq.heapify(h)
    while h:
        d,a=heapq.heappop(h)
        if d>dist[a] or d>maxd: continue
        for b in adj[a]:
            nd=d+float(np.linalg.norm(v[a]-v[b]))
            if nd<dist[b]: dist[b]=nd; near[b]=near[a]; heapq.heappush(h,(nd,b))
    return dist,near
def sstep(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lap_smooth(val,adj,it,lock=None,k=0.5):
    val=val.copy(); nb=[np.array(a,dtype=np.int64) for a in adj]
    for _ in range(it):
        new=val.copy()
        for i,a in enumerate(nb):
            if len(a) and (lock is None or not lock[i]): new[i]=val[i]*(1-k)+val[a].mean(0)*k
        val=new
    return val
