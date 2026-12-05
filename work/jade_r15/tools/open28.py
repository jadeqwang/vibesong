# blender -b build/TAG.blend -P tools/open28.py -- TAG MASK.npz [k=v ...] : r25 mouth (env M28 in the build; unset = u5A, the step is not run). Run AFTER tools/open26.py / open27.py
# (needs sock24's 'o24' colour attribute), BEFORE pjtone26 apply / normsmooth24 / export_base. Saves the blend, re-exports the glb.
# Open-mouth CORNERS: the closed-mouth commissure texels (dark, brown) stretch into a band round the corners and down both sides of the opening in x_sing / x_surprised, where the
# drawings show plain lit lip / skin. Two halves: (1) look-only, paint_skin o28_* : the rim grid island's corner columns take a drawn ring gradient while open (no mesh data);
# (2) THIS TOOL: the frozen per-vertex mask MASK.npz (tmp/r28_mouth/cornerfit.py: log gain drawn / render at the projected vertices, rings Z, A + skin within 16 mm of a corner,
# in units of the look's o24_lip gain) is ADDED to the upper-lip pose-tone mask (RED of 'o24' = 1 - m), so the same pose-driven o24_lip gain lifts the skin just outside the island.
# Position-matched (basis), so any build with the same head works. k=v: amt=1.0 (mask multiplier).  Closed poses never read the attribute (o24_lipopen = 0).
import bpy, sys, numpy as np
W = '/home/jade/Documents/vibesong/work/jade_r15'; a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]; Q = dict(x.split('=') for x in a[2:] if '=' in x); Z = np.load(a[1] if a[1].startswith('/') else f'{W}/{a[1]}')
def get(coll, attr, k, dt=np.float64):
    x = np.zeros(len(coll) * k, dt); coll.foreach_get(attr, x); return x.reshape(-1, k) if k > 1 else x
me = bpy.data.objects['Body'].data; n = len(me.vertices); P0 = get(me.shape_keys.key_blocks[0].data, 'co', 3); zb = Z['basis'].astype(np.float64); zm = Z['mask'].astype(np.float64); src = np.where(zm > 0.003)[0]; m = np.zeros(n)
if len(zb) == n and np.abs(zb - P0).max() < 1e-5: m = zm.copy(); how = 'index'
else:
    from mathutils import kdtree
    kd = kdtree.KDTree(n); [kd.insert(p, i) for i, p in enumerate(P0)]; kd.balance(); miss = 0
    for i in src:
        co, j, dist = kd.find(zb[i])
        if dist < 2e-4: m[j] = max(m[j], zm[i])
        else: miss += 1
    how = f'position ({miss} unmatched)'
ca = me.color_attributes['o24']; C = get(ca.data, 'color', 4, np.float32); assert len(C) == n
C[:, 0] = np.clip(C[:, 0] - float(Q.get('amt', 1.0)) * m, 0.0, 1.0); ca.data.foreach_set('color', C.reshape(-1)); me.update()
print('OPEN28 corner pose-tone mask added: verts', int((m > 0.05).sum()), 'max', round(float(m.max()), 2), 'match', how)
bpy.ops.wm.save_mainfile()
for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO', export_vertex_color='ACTIVE', export_all_vertex_colors=False)
print('OPEN28', TAG, 'done')
