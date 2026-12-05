# blender -b build/mosel.blend (= n9 right after apply_fit) -P r5/mo/mo_lipsel_bl.py : freeze the Body polys that only show when the mouth opens (inner lip roll):
# visible (front-facing, unoccluded centroid ray) from front / +-27 deg yaw in sing or q34_sing, never visible in neutral or smile -> build/mo_lipin.npz
import bpy, json, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
W='/home/jade/Documents/vibesong/work/max_r1'
me=bpy.data.objects['Body'].data; n=len(me.vertices); kbs=me.shape_keys.key_blocks
z=np.load(f'{W}/build/mo_inner.npz'); ip=set(int(x) for x in z['polys'])
shots={s['name']:s for s in json.load(open(f'{W}/build/mosel_expr_shots.json'))}
b=np.zeros(n*3); kbs[0].data.foreach_get('co',b); b=b.reshape(-1,3)
polys=[list(p.vertices) for p in me.polygons]
cand=[p.index for p in me.polygons if p.index not in ip and abs(b[p.vertices[0],0])<0.035 and 1.39<b[p.vertices[0],2]<1.43 and b[p.vertices[0],1]<-0.06]
def visible(w):
    P=b.copy()
    for k,v in w.items():
        if k in kbs: c=np.zeros(n*3); kbs[k].data.foreach_get('co',c); P+=v*(c.reshape(-1,3)-b)
    bvh=BVHTree.FromPolygons([Vector(x) for x in P], polys); out=set()
    for th in (-27,0,27):
        d=Vector((np.sin(np.radians(th)),-np.cos(np.radians(th)),0.0))
        for pi in cand:
            vs=polys[pi]; c=Vector(P[vs].mean(0)); nr=Vector(np.cross(P[vs[1]]-P[vs[0]],P[vs[2]]-P[vs[0]]))
            if nr.dot(d)<=0: continue
            h=bvh.ray_cast(c+d*2e-5,d)
            if h[0] is None or (h[2]==pi): out.add(pi)
    return out
closed=set()
for nm in ['neutral','head_front_smile','head_q34_smile','head_front_blink']: closed|=visible(shots[nm]['shapes'] if nm in shots else {})
opened=set()
for nm in ['head_front_sing','head_q34_sing']: opened|=visible(shots[nm]['shapes'])
for nm in ['u_mouth-open']: opened|=visible({nm:0.8})
sel=sorted(opened-closed)
loops=[[li for li in me.polygons[p].loop_indices] for p in sel]; vv=[list(me.polygons[p].vertices) for p in sel]
L=max(len(x) for x in loops); la=np.full((len(sel),L),-1); va=np.full((len(sel),L),-1)
for i,(l,v) in enumerate(zip(loops,vv)): la[i,:len(l)]=l; va[i,:len(v)]=v
# depth of each selected vertex behind the closed-mouth lip contact (basis): for a shading ramp
np.savez(f'{W}/build/mo_lipin.npz', polys=np.array(sel), loops=la, verts=va, ybasis=b[:,1], zbasis=b[:,2], npoly=len(me.polygons))
print('MOSEL cand',len(cand),'closed vis',len(closed),'open vis',len(opened),'inner-lip polys',len(sel))
