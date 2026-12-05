# blender -b build/TAG.blend -P tools/add_xkeys.py -- TAG : add fitted expression targets (build/TAG_xkeys.npz) as shape keys x_* on Body; Teeth/Tongue get the same-named key
# from their own unit keys (jaw drop for the open-mouth targets). Saves the blend and re-exports build/TAG.glb.
import bpy, sys, json, numpy as np
W = '/home/jade/Documents/vibesong/work/charlie_r1'; TAG = sys.argv[sys.argv.index('--') + 1]
z = np.load(f'{W}/build/{TAG}_xkeys.npz'); src = json.loads(str(z['src']))
def B(g): g = np.asarray(g, np.float64).reshape(-1, 3); return np.stack([g[:, 0], -g[:, 2], g[:, 1]], 1)
body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices); basis = np.zeros(n * 3); me.shape_keys.key_blocks[0].data.foreach_get('co', basis)
for xn in src:
    kb = me.shape_keys.key_blocks.get(xn) or body.shape_key_add(name=xn, from_mix=False)
    kb.data.foreach_set('co', (basis.reshape(-1, 3) + B(z[xn])).reshape(-1)); kb.value = 0
    for on in ('Teeth', 'Tongue'):
        o = bpy.data.objects.get(on)
        if o is None or o.data.shape_keys is None: continue
        kbs = o.data.shape_keys.key_blocks; m = len(o.data.vertices); b0 = np.zeros(m * 3); kbs[0].data.foreach_get('co', b0); acc = b0.copy()
        for k, w in src[xn].items():
            if k in kbs:
                c = np.zeros(m * 3); kbs[k].data.foreach_get('co', c); acc += w * (c - b0)
        nk = kbs.get(xn) or o.shape_key_add(name=xn, from_mix=False); nk.data.foreach_set('co', acc); nk.value = 0
import os
lo = bpy.data.objects.get('Lash'); lp = f'{W}/build/{TAG}_lash.npz'
if lo and os.path.exists(lp):
    lz = np.load(lp); fi = lz['fi']; fw = lz['fw']; m = len(lo.data.vertices); l0 = np.zeros(m * 3); lo.data.shape_keys.key_blocks[0].data.foreach_get('co', l0)
    for xn in src:
        dl = (B(z[xn])[fi] * fw[:, :, None]).sum(1); fol = lz['follow'][:, None] if 'follow' in lz else 1.0; dl = dl * fol + ((np.array([0.0, 0.008, 0.0]) * fol + (B(lz['xb']) if 'xb' in lz else 0.0)) if xn == 'x_blink' else 0.0); nk = lo.data.shape_keys.key_blocks.get(xn) or lo.shape_key_add(name=xn, from_mix=False); nk.data.foreach_set('co', (l0.reshape(-1, 3) + dl).reshape(-1)); nk.value = 0
bpy.ops.wm.save_mainfile()
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
print('XKEYS', TAG, list(src))
