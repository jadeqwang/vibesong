import bpy, numpy as np
lo = bpy.data.objects['Lash']; n = len(lo.data.vertices); kbs = lo.data.shape_keys.key_blocks; b0 = np.zeros(n * 3); kbs[0].data.foreach_get('co', b0); b0 = b0.reshape(-1, 3)
isC = np.linalg.norm(b0 - np.array([0.0, 0.0, 1.50]), axis=1) < 0.01; kb = kbs['x_blink']; c = np.zeros(n * 3); kb.data.foreach_get('co', c); c = c.reshape(-1, 3); c[isC, 1] -= 0.003; kb.data.foreach_set('co', c.reshape(-1))
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath='/home/jade/Documents/vibesong/work/jade_r15/log/test.glb', export_format='GLB', use_selection=True, export_yup=True, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False)
