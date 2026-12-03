import bpy
def mk(vs):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06); o=bpy.context.object
    o.data.remesh_voxel_size=vs; bpy.ops.object.voxel_remesh(); return o
o=mk(0.003)
m=o.modifiers.new('d','DECIMATE'); m.ratio=0.3; bpy.ops.object.modifier_apply(modifier='d')
print("DEC",len(o.data.polygons), bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=500))
o=mk(0.003)
m=o.modifiers.new('d','DECIMATE'); m.decimate_type='DISSOLVE'; m.angle_limit=0.02; bpy.ops.object.modifier_apply(modifier='d')
print("DISS",len(o.data.polygons), bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=500))
o=mk(0.003)
import bmesh
bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
print("TRI",len(o.data.polygons), bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=500))
o=mk(0.003); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.mesh.tris_convert_to_quads(); bpy.ops.object.mode_set(mode='OBJECT')
print("T2Q",len(o.data.polygons), bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=500))
