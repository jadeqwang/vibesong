# CPU Blender: decimate "White Sneakers" by Trinh Nguyen (CC-BY-4.0, sketchfab 39e9539d89b943c0a7b149d71a61583d)
# blender -b --offline-mode --factory-startup -P garm/xmc_sk_decimate.py -- IN.gltf OUT.glb TRIS
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]; IN, OUT, TRIS = a[0], a[1], int(a[2])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=IN)
obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in obs: o.select_set(True)
bpy.context.view_layer.objects.active = obs[0]
if len(obs) > 1: bpy.ops.object.join()
o = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=1e-4); bpy.ops.object.mode_set(mode='OBJECT')
n0 = sum(len(p.vertices) - 2 for p in o.data.polygons)
m = o.modifiers.new('dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = min(1.0, TRIS / n0); m.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier='dec')
n1 = sum(len(p.vertices) - 2 for p in o.data.polygons)
for mat in list(bpy.data.materials): pass
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=False, export_image_format='NONE', export_materials='NONE')
print('SK_DECIMATE', n0, '->', n1)
