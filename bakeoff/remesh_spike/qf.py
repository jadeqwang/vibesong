import bpy, time, bmesh, sys
D="/home/jade/Documents/vibesong/bakeoff/remesh_spike/"
def load(p):
    bpy.ops.wm.obj_import(filepath=p,forward_axis='Y',up_axis='Z'); return bpy.context.selected_objects[0]
def save(o,p):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.wm.obj_export(filepath=p,export_selected_objects=True,export_materials=False,export_uv=False,export_normals=False,forward_axis='Y',up_axis='Z')
def fresh():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
log=open(D+"bl_log.txt","w")
def L(s): print(s); log.write(s+"\n"); log.flush()
# 1. QuadriFlow on the raw crop (open mesh)
for tgt in (3000,6000,10000):
    fresh(); o=load(D+"head_in.obj"); bpy.context.view_layer.objects.active=o; o.select_set(True)
    t=time.time()
    try:
        r=bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=tgt,use_mesh_symmetry=False,use_preserve_sharp=False,use_preserve_boundary=True,smooth_normals=False,seed=0)
        L(f"qf_raw_{tgt}: {r} {time.time()-t:.2f}s faces={len(o.data.polygons)}")
        save(o,D+f"qf_raw_{tgt}.obj")
    except Exception as e: L(f"qf_raw_{tgt}: FAIL {str(e).strip()[:200]}")
# 2. Voxel (with 2mm solidify) + Quadriflow
for tgt in (3000,6000,10000):
    fresh(); o=load(D+"head_in.obj"); bpy.context.view_layer.objects.active=o; o.select_set(True)
    t=time.time()
    m=o.modifiers.new('s','SOLIDIFY'); m.thickness=0.003; bpy.ops.object.modifier_apply(modifier='s')
    o.data.remesh_voxel_size=0.0012; bpy.ops.object.voxel_remesh()
    bm=bmesh.new(); bm.from_mesh(o.data)
    seen=set(); comps=[]
    for v in bm.verts:
        if v in seen: continue
        st=[v]; c=[]; seen.add(v)
        while st:
            a=st.pop(); c.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in seen: seen.add(b); st.append(b)
        comps.append(c)
    comps.sort(key=len,reverse=True)
    bmesh.ops.delete(bm,geom=[v for c in comps[1:] for v in c],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    nm=sum(1 for e in bm.edges if not e.is_manifold); L(f"  voxel comps={len(comps)} nonmanifold edges={nm} verts={sum(1 for v in bm.verts if not v.is_manifold)} neg_vol={bm.calc_volume(signed=True):.2e}")
    bm.to_mesh(o.data); bm.free(); o.data.update()
    bpy.context.view_layer.objects.active=o
    m=o.modifiers.new('d','DECIMATE'); m.ratio=0.12; bpy.ops.object.modifier_apply(modifier='d')
    L(f'  decimated faces={len(o.data.polygons)}')
    t1=time.time()-t
    try:
        r=bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=tgt,use_preserve_sharp=False,use_preserve_boundary=False,smooth_normals=False,seed=0)
        L(f"qf_vox_{tgt}: {r} voxel {t1:.2f}s total {time.time()-t:.2f}s faces={len(o.data.polygons)}")
        save(o,D+f"qf_vox_{tgt}.obj")
    except Exception as e: L(f"qf_vox_{tgt}: FAIL {str(e).strip()[:200]}")
