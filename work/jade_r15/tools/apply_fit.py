# blender -b ../jade_r13_mh/build/jade_r13d.blend -P tools/apply_fit.py -- TAG : apply the fit to the rigged r13d character and export build/TAG.glb + build/TAG.blend
#  Body: fitted rest shape (same displacement added to every shape key), new UVs (one texture for the whole body mesh), fitted smooth normals as custom normals.
#  mouth bag / eye bag / teeth / tongue / hair follow the skin by k-nearest displacement transfer. Eyes: fitted centre/scale, own texture, eye bones moved to the eye centres.
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
W = '/home/jade/Documents/vibesong/work/jade_r15'; a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]
z = np.load(f'{W}/build/{TAG}_apply.npz')
def B(g): g = np.asarray(g, np.float64).reshape(-1, 3); return np.stack([g[:, 0], -g[:, 2], g[:, 1]], 1)   # Godot -> Blender
body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices)
V0 = B(z['V0']); V1 = B(z['Vb']); d = V1 - V0; skinv = z['skinv']
basis = np.zeros(n * 3); me.shape_keys.key_blocks[0].data.foreach_get('co', basis); basis = basis.reshape(-1, 3)
assert np.abs(basis - V0).max() < 1e-5
# displacement field sampler from the skin vertices (inverse-distance over k nearest)
src = np.nonzero(skinv)[0]; kd = KDTree(len(src))
for i, j in enumerate(src): kd.insert(Vector(V0[j]), i)
kd.balance()
def field(P, k=8, fade0=None, fade1=None):
    out = np.zeros_like(P)
    for i, p in enumerate(P):
        r = kd.find_n(Vector(p), k); w = np.array([1.0 / (x[2] + 1e-4) for x in r]); w /= w.sum()
        dd = (d[src[[x[1] for x in r]]] * w[:, None]).sum(0)
        if fade0 is not None:
            t = np.clip((r[0][2] - fade0) / (fade1 - fade0), 0, 1); dd *= 1 - t * t * (3 - 2 * t)
        out[i] = dd
    return out
# mouth bag / eye bag positions come from the fit (followers), nothing to do here
for kb in me.shape_keys.key_blocks:
    co = np.zeros(n * 3); kb.data.foreach_get('co', co); co = co.reshape(-1, 3) + d; kb.data.foreach_set('co', co.reshape(-1))
me.vertices.foreach_set('co', (basis + d).reshape(-1)); me.update()
me.uv_layers[0].data.foreach_set('uv', z['buv'].reshape(-1).astype(np.float64))
img = bpy.data.images.load(f'{W}/build/{TAG}_tex_final.png'); img.pack()
def mat_with(name, image):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = image; nt.links.new(t.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.6
    return m
ms = mat_with('JadeSkinPaint', img)
me.materials.clear(); me.materials.append(ms)
for p in me.polygons: p.material_index = 0
nr = B(z['nrm']); me.update()
for i in np.nonzero(np.linalg.norm(nr, axis=1) < 0.5)[0]: nr[i] = me.vertices[i].normal   # bag-only vertices: Blender's own normal
me.normals_split_custom_set_from_vertices([Vector(x) for x in nr])
# followers
import os
KEEPLASH = 'lash' in a
HAIRBLEND = os.environ.get('HAIRBLEND', f'{W}/hair/hair.blend')   # r17: HAIRBLEND=/path/to/other/hair.blend tries another hair (same conventions: one object JadeHair)
if os.path.exists(HAIRBLEND) and 'oldhair' not in a:
    old = bpy.data.objects.get('JadeHair'); bpy.data.objects.remove(old)
    with bpy.data.libraries.load(HAIRBLEND) as (src_, dst_): dst_.objects = [n_ for n_ in src_.objects if n_ == 'JadeHair']
    for o in dst_.objects:
        bpy.context.scene.collection.objects.link(o); o.parent = bpy.data.objects['Armature']
        for md in o.modifiers:
            if md.type == 'ARMATURE': md.object = bpy.data.objects['Armature']
    HAIR_NEW = True
else: HAIR_NEW = False
for name, k, f0, f1 in (('Teeth', 8, None, None), ('Tongue', 8, None, None), ('LashLine', 4, None, None)) + ((() if HAIR_NEW else (('JadeHair', 12, 0.03, 0.12),))):
    o = bpy.data.objects.get(name)
    if o is None: continue
    m2 = o.data; c = np.zeros(len(m2.vertices) * 3); m2.vertices.foreach_get('co', c); c = c.reshape(-1, 3); dd = field(c, k, f0, f1)
    if name in ('Teeth', 'Tongue') and os.environ.get('OM20'): dd[:] = 0.0   # r20 openmouth: keep the r13d rest shape; tools/mouth20_bl.py places teeth + tongue against the lips (the follower field would drag them with the hidden mouth-sock vertices)
    elif name in ('Teeth', 'Tongue'):   # teeth must not poke through the closed lips: 3 mm back (Blender +y) and 12 % narrower about the midline
        dd[:, 1] += float(os.environ.get('TEETHBACK', 0.003)); dd[:, 0] += -0.12 * (c[:, 0] + dd[:, 0])
    if m2.shape_keys:
        for kb in m2.shape_keys.key_blocks:
            cc = np.zeros(len(c) * 3); kb.data.foreach_get('co', cc); kb.data.foreach_set('co', (cc.reshape(-1, 3) + dd).reshape(-1))
    m2.vertices.foreach_set('co', (c + dd).reshape(-1)); m2.update()
# eyes
eo = bpy.data.objects['Eyes']; em = eo.data; em.vertices.foreach_set('co', B(z['Ve']).reshape(-1)); em.update()
em.uv_layers[0].data.foreach_set('uv', z['euv'].reshape(-1).astype(np.float64))
eimg = bpy.data.images.load(f'{W}/build/{TAG}_etex_final.png'); eimg.pack(); em.materials.clear(); em.materials.append(mat_with('JadeEyePaint', eimg))
for p in em.polygons: p.use_smooth = True
# fitted lash cards (tools/lash.py): object "Lash", alpha-blended unlit texture, follows the lids through every Body shape key
lp = f'{W}/build/{TAG}_lash.npz'
if os.path.exists(lp):
    lz = np.load(lp); co = B(lz['V']); lm = bpy.data.meshes.new('Lash')
    lm.from_pydata([tuple(x) for x in co], [], [tuple(int(i) for i in t) for t in lz['tri']]); lm.update()
    uvl = lm.uv_layers.new(name='UVMap')
    for l in lm.loops: uvl.data[l.index].uv = [float(x) for x in lz['uv'][l.vertex_index]]
    if 'nrm' in lz:   # r17: per-card facing direction as custom normals; the shader fades each card by view angle (front cards vanish side-on, side-eye cards show only side-on)
        for p_ in lm.polygons: p_.use_smooth = True
        lm.normals_split_custom_set_from_vertices([tuple(float(x) for x in n_) for n_ in B(lz['nrm'])])
    lo = bpy.data.objects.new('Lash', lm); bpy.context.scene.collection.objects.link(lo)
    limg = bpy.data.images.load(f'{W}/build/{TAG}_lash.png'); limg.pack(); lmat = mat_with('JadeLashPaint', limg)
    nt = lmat.node_tree; nt.links.new(nt.nodes['Image Texture'].outputs['Alpha'], nt.nodes['Principled BSDF'].inputs['Alpha'])
    try: lmat.blend_method = 'BLEND'
    except Exception: pass
    try: lmat.surface_render_method = 'BLENDED'
    except Exception: pass
    lm.materials.append(lmat); arm_ = bpy.data.objects['Armature']; lo.parent = arm_
    # bind to the HEAD bone (the group of a forehead vertex), never to an eye bone: eye bones turn with the gaze and would swing the cards over the iris
    cb_ = np.zeros(n * 3); me.vertices.foreach_get('co', cb_); cb_ = cb_.reshape(-1, 3); vf = int(np.argmin(np.linalg.norm(cb_ - np.array([0.0, -0.09, 1.56]), axis=1)))
    gname = 'Head'   # the bone the lids are weighted to (the groups 'Right'/'Mid'/'body' on the Body are not bones: a mesh bound to them is exported unskinned and sits a few mm off the skinned head in Godot)
    vg = lo.vertex_groups.new(name=gname); vg.add(list(range(len(co))), 1.0, 'REPLACE'); md = lo.modifiers.new('Armature', 'ARMATURE'); md.object = arm_
    fi = lz['fi']; fw = lz['fw']; kbs = me.shape_keys.key_blocks; bb = np.zeros(n * 3); kbs[0].data.foreach_get('co', bb); bb = bb.reshape(-1, 3); lo.shape_key_add(name='Basis'); nk = 0
    for kb in kbs[1:]:
        cc = np.zeros(n * 3); kb.data.foreach_get('co', cc); dl = ((cc.reshape(-1, 3) - bb)[fi] * fw[:, :, None]).sum(1) * (lz['follow'][:, None] if 'follow' in lz else 1.0)
        if 'closure' in kb.name: dl = dl + np.array([0.0, 0.008, 0.0]) * (np.linalg.norm(dl, axis=1, keepdims=True) > 5e-4)   # closed eye: the open-eye card sinks 8 mm into the head (Blender +y = back); the lash line of the blink is in the skin texture
        if 'closure' in kb.name and 'xb' in lz:   # r18: the closed-eye cards also come out with the MakeHuman closure key of their own side (they were only on the fitted x_blink key)
            xb = lz['xb']; sel = (np.abs(xb).sum(1) > 0) & ((co[:, 0] > 0) == ('left' in kb.name)); dl = dl.copy(); dl[sel] += np.stack([xb[:, 0], -xb[:, 2], xb[:, 1]], 1)[sel]
        if np.abs(dl).max() > 2e-5: k2 = lo.shape_key_add(name=kb.name); k2.data.foreach_set('co', (co + dl).reshape(-1)); k2.value = 0; nk += 1
    print('LASH object', len(co), 'verts, group', gname, ', keys', nk)
lash = bpy.data.objects.get('LashLine')
if lash and not KEEPLASH: bpy.data.objects.remove(lash)
arm = bpy.data.objects['Armature']; bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
ec = B(z['ec'])
if os.environ.get('E21_PIV') and os.path.exists(os.environ['E21_PIV']): ec = B(np.load(os.environ['E21_PIV'])['piv']); print('APPLIED eye bones at the E21 sphere pivots')   # r21 eyes, off by default
for nm, c in (('LeftEye', ec[0]), ('RightEye', ec[1])):
    eb = arm.data.edit_bones[nm]; L = (eb.tail - eb.head).length; eb.head = Vector(c); eb.tail = Vector(c) + Vector((0, -L, 0))
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath=f'{W}/build/{TAG}.blend')
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
print('APPLIED', TAG, 'tris', sum(len(o.data.loop_triangles) if o.data.calc_loop_triangles() is None else 0 for o in bpy.data.objects if o.type == 'MESH'))
