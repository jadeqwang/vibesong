# which bag polys are visible from the front (ray to camera along -y misses the outer skin) at given shape weights
import bpy, sys, json, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
TAG=sys.argv[sys.argv.index('--')+1]; W='/home/jade/Documents/vibesong/work/max_r1'
me=bpy.data.objects['Body'].data; n=len(me.vertices); kbs=me.shape_keys.key_blocks
z=np.load(f'{W}/build/mo_inner.npz'); ip=set(int(x) for x in z['polys'])
shots={s['name']:s for s in json.load(open(f'{W}/build/{TAG}_expr_shots.json'))}
ipol=set(int(x) for x in z['polys'])
shared=set(v for p in me.polygons if p.index not in ipol for v in p.vertices)
for nm in ['neutral','head_front_smile','head_front_sing']:
    w=shots[nm]['shapes'] if nm in shots else {}
    b=np.zeros(n*3); kbs[0].data.foreach_get('co',b); P=b.reshape(-1,3).copy()
    for k,v in w.items():
        if k in kbs: c=np.zeros(n*3); kbs[k].data.foreach_get('co',c); P+=v*(c.reshape(-1,3)-b.reshape(-1,3))
    outer=[list(p.vertices) for p in me.polygons if p.index not in ip]
    bvh=BVHTree.FromPolygons([Vector(x) for x in P], outer)
    vis=[]
    for pi in sorted(ip):
        p=me.polygons[pi]; c=P[list(p.vertices)].mean(0)
        hit=bvh.ray_cast(Vector(c)+Vector((0,-1e-4,0)), Vector((0,-1,0)))
        if hit[0] is None and abs(c[0])<0.03 and c[2]>1.38: vis.append(pi)
    vv=sorted(set(v for pi in vis for v in me.polygons[pi].vertices))
    print('MOVIS',nm,'visible bag polys',len(vis),'verts',len(vv),'rim',sum(v in shared for v in vv))
    if nm=='neutral': print('MOVISP',vis[:60]); 
    for pi in vis[:8]:
        p=me.polygons[pi]; print('MOVP',pi,[(v, v in shared, P[v].round(4).tolist()) for v in p.vertices])
