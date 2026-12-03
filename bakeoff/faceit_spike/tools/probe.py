import bpy, bmesh, json
from mathutils import Vector as V
h = bpy.data.objects['Head']; mw = h.matrix_world
bm = bmesh.new(); bm.from_mesh(h.data); bm.edges.ensure_lookup_table()
bd = [e for e in bm.edges if e.is_boundary]
# loops
from collections import defaultdict
adj = defaultdict(list)
for e in bd: a,b = e.verts; adj[a.index].append(b.index); adj[b.index].append(a.index)
seen=set(); loops=[]
for s in adj:
    if s in seen: continue
    st=[s]; comp=[]
    while st:
        x=st.pop()
        if x in seen: continue
        seen.add(x); comp.append(x); st+=adj[x]
    loops.append(comp)
bm.verts.ensure_lookup_table()
for l in loops:
    ps=[mw@bm.verts[i].co for i in l]; c=sum(ps,V())/len(ps)
    print('LOOP', len(l), tuple(round(x,4) for x in c), 'x', round(min(p.x for p in ps),4), round(max(p.x for p in ps),4), 'z', round(min(p.z for p in ps),4), round(max(p.z for p in ps),4))
mid=[(mw@v.co) for v in bm.verts if abs((mw@v.co).x)<1e-4]
mid.sort(key=lambda p:p.z)
for p in mid:
    if p.y<0: print('MID', round(p.z,4), round(p.y,4))
for n in ['Human.high-poly','Human.teeth_base','Human.tongue01']:
    o=bpy.data.objects[n]; ps=[o.matrix_world@v.co for v in o.data.vertices]
    print(n, [round(min(p[i] for p in ps),4) for i in range(3)], [round(max(p[i] for p in ps),4) for i in range(3)])
