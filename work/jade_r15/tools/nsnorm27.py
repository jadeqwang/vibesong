# blender -b build/TAG.blend -P tools/nsnorm27.py -- TAG [k=v ...] : r24 neck fork. CUSTOM-NORMAL diffusion on the NECK SIDE / behind the ear (no vertex moves: silhouette, IoU, texture untouched).
# Run AFTER normsmooth24.py (reads the stored corner normals), BEFORE export_base.py. Saves the blend, re-exports the glb. Gate in the build: K27_NSNORM=1.
# Why: the two vertical 'pale bands' under the ear in profile are not only paint: with the albedo cleaned (nside27 fill) two vertical lines stay in the lit render = the fitted mesh
#   keeps tendon-like ridges on the neck side (stale wrap relief under what used to be hair); the drawings show a smooth neck column. The normals are diffused over the mesh
#   edges inside a soft zone: below the ear bottom (+ behind the ear up to the ear top), behind z = ear centre + fwd, |x| > x0, ears excluded.
# k=v: it=30 lam=0.6 fwd=0.02 x0=0.012 ylow=1.27
import bpy, sys, numpy as np
from mathutils import Vector
W = '/home/jade/Documents/vibesong/work/jade_r15'; a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]; Q = dict(x.split('=') for x in a[1:] if '=' in x); f = lambda k, d: float(Q.get(k, d))
body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices)
if me.get('nsnorm27') and not Q.get('force'): print('NSNORM27 already applied: nothing done'); sys.exit(0)
def get(coll, attr, k, dt=np.float64):
    x = np.zeros(len(coll) * k, dt); coll.foreach_get(attr, x); return x.reshape(-1, k) if k > 1 else x
def sstep(a_, b_, x): t = np.clip((x - a_) / (b_ - a_), 0, 1); return t * t * (3 - 2 * t)
lv = get(me.loops, 'vertex_index', 1, np.int32); ln = get(me.corner_normals, 'vector', 3); nc = np.zeros((n, 3)); np.add.at(nc, lv, ln); nc /= np.maximum(np.linalg.norm(nc, axis=1, keepdims=True), 1e-9)
co = get(me.vertices, 'co', 3); X, Y, Z = co[:, 0], co[:, 2], -co[:, 1]   # Blender -> model frame (y up, z forward)
ed = get(me.edges, 'vertices', 2, np.int32)
gi = body.vertex_groups['ears'].index; ear = np.zeros(n)
for v in me.vertices:
    for g in v.groups:
        if g.group == gi: ear[v.index] = g.weight
ear = ear > 0.5; eb, et, ez = Y[ear].min(), Y[ear].max(), Z[ear].mean()
def nbsum(x):
    s = np.zeros_like(x); np.add.at(s, ed[:, 0], x[ed[:, 1]]); np.add.at(s, ed[:, 1], x[ed[:, 0]]); return s
deg = np.maximum(nbsum(np.ones(n)), 1)
fw = f('fwd', 0.02); neck = (1 - sstep(eb - 0.004, eb + 0.006, Y)) * sstep(f('ylow', 1.27), f('ylow', 1.27) + 0.02, Y) * (1 - sstep(ez + fw, ez + fw + 0.015, Z))
behind = (1 - sstep(ez - 0.024, ez - 0.012, Z)) * (1 - sstep(et - 0.005, et + 0.01, Y)) * sstep(f('ylow', 1.27), f('ylow', 1.27) + 0.02, Y)
w = np.clip(neck + behind, 0, 1) * sstep(f('x0', 0.012), f('x0', 0.012) + 0.012, np.abs(X)) * ~ear
nn = nc.copy()
for _ in range(int(f('it', 30))):
    m = nbsum(nn) / deg[:, None]; nn = nn + (f('lam', 0.6) * w)[:, None] * (m - nn); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
ang = np.degrees(np.arccos(np.clip((nn * nc).sum(1), -1, 1)))
me.normals_split_custom_set_from_vertices([Vector(x) for x in nn]); me.update(); me['nsnorm27'] = 1
print(f'NSNORM27 {TAG} zone verts {int((w > 0.01).sum())} ear y {eb:.3f}..{et:.3f} z {ez:.3f} | normals turned deg p50 {np.median(ang[ang > 0.01]):.1f} p95 {np.percentile(ang[ang > 0.01], 95):.1f} max {ang.max():.1f}')
if Q.get('retex'):   # clone loops only (a real build runs apply_fit after the texture steps): re-pack build/TAG_tex_final.png into the blend so later Blender steps export the edited texture
    for im in list(bpy.data.images):
        if im.name.split('.')[0].endswith('_tex_final') and 'etex' not in im.name:
            nm = im.name; new_ = bpy.data.images.load(f'{W}/build/{TAG}_tex_final.png'); new_.pack(); im.user_remap(new_); bpy.data.images.remove(im); new_.name = nm; print('NSNORM27 retex', nm)
bpy.ops.wm.save_mainfile()
for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO', **({'export_vertex_color': 'ACTIVE', 'export_all_vertex_colors': False} if 'o24' in me.color_attributes else {}))
print('NSNORM27 exported', TAG)
