# ear25.py -- TAG DISP.npz [saveas=path] [noexport=1] : r23 ear: apply the frozen library-ear displacement (tools/earlib25_fit.py) to Body: vertices matched BY POSITION
# (skips loudly, changing nothing, if fewer than 99 % match), same offset on the basis and every shape key. After lobe25, before sock24 / normsmooth24. Re-exports the glb with sock24's options.
import bpy, sys, numpy as np
from mathutils import kdtree
a = sys.argv[sys.argv.index('--') + 1:]; T = a[0]; Q = dict(x.split('=') for x in a[2:] if '=' in x); W = '/home/jade/Documents/vibesong/work/jade_r15'
d = np.load(a[1]); src, disp = d['src'], d['disp']; me = bpy.data.objects['Body'].data; n = len(me.vertices)
if me.get('ear25'): print('EAR25 already applied: nothing done'); sys.exit(0)
co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); kd = kdtree.KDTree(n)
for i in range(n): kd.insert(co[i], i)
kd.balance(); r = [kd.find(p) for p in src]; j = np.array([x[1] for x in r]); dd = np.array([x[2] for x in r]); ok = dd < 2e-5
if ok.mean() < 0.99: print(f'EAR25 SKIPPED {T}: only {ok.mean() * 100:.1f} % of {len(src)} verts match by position (geometry upstream moved): NOTHING DONE'); sys.exit(0)
off = np.zeros((n, 3)); off[j[ok]] = disp[ok]
kbs = me.shape_keys.key_blocks if me.shape_keys else []
for kb in kbs:
    k = np.zeros(n * 3); kb.data.foreach_get('co', k); kb.data.foreach_set('co', (k.reshape(-1, 3) + off).reshape(-1))
me.vertices.foreach_set('co', (co + off).reshape(-1)); me.update(); me['ear25'] = 1
print(f'EAR25 {T} moved {int((np.linalg.norm(off, axis=1) > 1e-6).sum())} verts, matched {ok.mean() * 100:.1f} %, max mm {np.linalg.norm(off, axis=1).max() * 1e3:.2f}, keys {len(kbs)}')
if Q.get('saveas'): bpy.ops.wm.save_as_mainfile(filepath=Q['saveas'], copy=True); sys.exit(0)
bpy.ops.wm.save_mainfile()
if not Q.get('noexport'):
    for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
    bpy.ops.export_scene.gltf(filepath=f'{W}/build/{T}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO', **({'export_vertex_color': 'ACTIVE', 'export_all_vertex_colors': False} if 'o24' in me.color_attributes else {}))
    print('EAR25 exported', T)
