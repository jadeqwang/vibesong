# blender -b build/TAG.blend -P tools/lobe25.py -- TAG FILE.npz [tol=0.0001] : r23 skin2: apply a FROZEN lobe-web displacement (tmp/r25_skin/lobefit.py out=FILE: pos, d in the model frame,
# y up z forward) to the Body mesh: vertices are matched by POSITION (not index), the same offset goes to every shape key (keys stay deltas). No topology / uv / normal change.
# Run after jawsub / lipsub23 and BEFORE sock24 / normsmooth24 / export_base. Skips loudly (no change) when any stored position has no vertex within tol (geometry upstream changed: re-fit).
# Saves the blend and re-exports the glb with the same options as sock24 (COLOR_0 = 'o24' only when it exists).
import bpy, sys, numpy as np
W = '/home/jade/Documents/vibesong/work/jade_r15'; a = sys.argv[sys.argv.index('--') + 1:]; TAG, FILE = a[0], a[1]; Q = dict(x.split('=') for x in a[2:] if '=' in x); tol = float(Q.get('tol', 1e-4))
body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices)
import os; MK = 'lobe25_' + os.path.basename(FILE).replace('.', '_')   # one marker per displacement file (lobe file, jaw file): each applies once
if me.get(MK): print('LOBE25 already applied: nothing done', MK); sys.exit(0)
D = np.load(FILE, allow_pickle=True); pos, d = D['pos'], D['d']
co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); M = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1)   # Blender -> model frame
idx = np.array([np.linalg.norm(M - p, axis=1).argmin() for p in pos]); err = np.linalg.norm(M[idx] - pos, axis=1)
if err.max() > tol or len(set(idx.tolist())) != len(idx): print(f'LOBE25 {TAG} SKIPPED: stored positions do not match this mesh (max err mm {err.max() * 1e3:.3f}, unique {len(set(idx.tolist()))}/{len(idx)}): re-run tmp/r25_skin/lobefit.py'); sys.exit(0)
db = np.stack([d[:, 0], -d[:, 2], d[:, 1]], 1)   # model -> Blender
kbs = me.shape_keys.key_blocks if me.shape_keys else []
for kb in kbs:
    k = np.zeros(n * 3); kb.data.foreach_get('co', k); k = k.reshape(-1, 3); k[idx] += db; kb.data.foreach_set('co', k.reshape(-1))
co[idx] += db; me.vertices.foreach_set('co', co.reshape(-1)); me.update(); me[MK] = 1
print(f'LOBE25 {TAG} moved {len(idx)} verts, max mm {np.linalg.norm(d, axis=1).max() * 1e3:.2f}, keys {len(kbs)}, match err mm {err.max() * 1e3:.4f}')
bpy.ops.wm.save_mainfile()
for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO', **({'export_vertex_color': 'ACTIVE', 'export_all_vertex_colors': False} if 'o24' in me.color_attributes else {}))
print('LOBE25 exported', TAG)
