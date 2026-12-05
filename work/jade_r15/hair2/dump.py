# blender -b build/h4.blend -P dump.py : Body + JadeHair -> out/h4_dump.npz (Blender coords)
import bpy, numpy as np
H2='/home/jade/Documents/vibesong/work/jade_r15/hair2'
D={}
b=bpy.data.objects['Body']; me=b.data; me.calc_loop_triangles()
V=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',V); D['bV']=V.reshape(-1,3)
N=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('normal',N); D['bN']=N.reshape(-1,3)
t=np.zeros(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); D['bT']=t.reshape(-1,3)
print('BODY groups',[g.name for g in b.vertex_groups][:120])
print('BODY polys',len(me.polygons),'quads',sum(1 for p in me.polygons if len(p.vertices)==4))
D['bP']=np.array([list(p.vertices)+[-1]*(4-len(p.vertices)) for p in me.polygons],np.int32)
for gn in ['ears','head','Head']:
    g=b.vertex_groups.get(gn)
    if g:
        w=np.zeros(len(me.vertices),np.float32)
        for v in me.vertices:
            for ge in v.groups:
                if ge.group==g.index: w[v.index]=ge.weight
        D['bG_'+gn]=w
h=bpy.data.objects['JadeHair']; me=h.data; me.calc_loop_triangles()
V=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',V); D['hV']=V.reshape(-1,3)
print('HAIR polys',len(me.polygons),'tris',sum(1 for p in me.polygons if len(p.vertices)==3),'loops',len(me.loops))
D['hP']=np.array([list(p.vertices) for p in me.polygons],np.int32)
D['hPL']=np.array([list(p.loop_indices) for p in me.polygons],np.int32)
uv=np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); D['hUV']=uv.reshape(-1,2)
ln=np.zeros(len(me.loops)*3); me.corner_normals.foreach_get('vector',ln); D['hLN']=ln.reshape(-1,3)
c=np.zeros(len(me.vertices)*4); me.color_attributes['Flow'].data.foreach_get('color',c); D['hFlow']=c.reshape(-1,4)
W=np.zeros((len(me.vertices),len(h.vertex_groups)),np.float32)
for v in me.vertices:
    for ge in v.groups: W[v.index,ge.group]=ge.weight
D['hW']=W; D['hG']=np.array([g.name for g in h.vertex_groups])
print('smooth',sum(p.use_smooth for p in me.polygons), 'mat',me.materials[0].name, 'flow sample',D['hFlow'][:3])
np.savez(H2+'/out/h4_dump.npz',**D)
