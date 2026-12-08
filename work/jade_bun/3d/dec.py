"""Blender: hair npz (V, F, per-corner UV via FT/VT) -> mesh with UVs -> light Laplacian smooth -> decimate to TARGET faces -> GLB (seams split by the exporter).
usage: blender -b -P dec.py -- IN.npz OUT.glb TARGET"""
import bpy, bmesh, sys, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; d = np.load(a[0]); target = int(a[2])
bpy.ops.wm.read_factory_settings(use_empty=True)
V = d['V']; F = d['F']; UV = d['VT'][d['FT']]   # (nf, 3, 2)
me = bpy.data.meshes.new('hair'); me.from_pydata([(x, -z, y) for x, y, z in V], [], F.tolist())   # glTF -> Blender axes
uvl = me.uv_layers.new(name='UVMap'); uvl.data.foreach_set('uv', UV.reshape(-1).astype(np.float32))
me.validate(); ob = bpy.data.objects.new('hair', me); bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
ratio = min(1.0, target / len(F)); md = ob.modifiers.new('dec', 'DECIMATE'); md.ratio = ratio; md.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier='dec')
for p in me.polygons: p.use_smooth = True
print('faces', len(F), '->', len(me.polygons))
bpy.ops.export_scene.gltf(filepath=a[1], export_format='GLB', use_selection=True, export_apply=True, export_normals=True, export_texcoords=True, export_materials='NONE')
