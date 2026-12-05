# blender -b build/TAG.blend -P tools/templenorm27.py -- TAG [k=v ...] : r24 temple fork. CUSTOM-NORMAL diffusion on the temple beside the outer eye corner (no vertex moves:
# silhouette / IoU / texture / shape keys untouched). Run right AFTER normsmooth24.py (reads the stored custom normals), BEFORE export_base.py. Saves the blend, re-exports the glb. Gate W27_NORM=1.
# Why (tmp/r27_temple/clay.jpg): the lid membrane / orbital rim meets the temple with a hard shading crease running down from the outer canthus (both sides, stronger on the character's left).
# Zone (model frame; eye centres from build/TAG_fit.npz): lateral distance from the eye centre x0..x1 (soft), height dy0..dy1 around the eye centre, in front of the ear.
# k=v: x0=0.019 x1=0.024 xo1=0.050 dy0=-0.040 dy1=0.030 it=30 lam=0.6
import bpy, sys, numpy as np
from mathutils import Vector
W = '/home/jade/Documents/vibesong/work/jade_r15'; a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]; Q = dict(x.split('=') for x in a[1:] if '=' in x); f = lambda k, d: float(Q.get(k, d))
body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices)
if me.get('templenorm27') and not Q.get('force'): print('TEMPLENORM27 already applied: nothing done'); sys.exit(0)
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
ear = ear > 0.5
def nbsum(x):
    s = np.zeros_like(x); np.add.at(s, ed[:, 0], x[ed[:, 1]]); np.add.at(s, ed[:, 1], x[ed[:, 0]]); return s
deg = np.maximum(nbsum(np.ones(n)), 1)
def diffuse(nn, w, it, lam):
    for _ in range(int(it)):
        m = nbsum(nn) / deg[:, None]; nn = nn + (lam * w)[:, None] * (m - nn); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
    return nn
nn = nc.copy(); log = []
ec = np.load(f'{W}/build/{TAG}_fit.npz')['ec']; wt = np.zeros(n)
for i in (0, 1):
    s_ = 1.0 if ec[i][0] > 0 else -1.0; xo = s_ * (X - ec[i][0]); dy = Y - ec[i][1]
    w = sstep(f('x0', 0.019), f('x1', 0.024), xo) * sstep(f('xo1', 0.050) + 0.010, f('xo1', 0.050), xo) * sstep(f('dy0', -0.040), f('dy0', -0.040) + 0.010, dy) * sstep(f('dy1', 0.030) + 0.010, f('dy1', 0.030), dy) * sstep(-0.01, 0.0, Z) * ~ear
    wt = np.maximum(wt, w)
nn = diffuse(nn, wt, f('it', 30), f('lam', 0.6)); log.append(f'temple verts {int((wt > 0.01).sum())}')
ang = np.degrees(np.arccos(np.clip((nn * nc).sum(1), -1, 1)))
me.normals_split_custom_set_from_vertices([Vector(x) for x in nn]); me.update(); me['templenorm27'] = 1
print(f'TEMPLENORM27 {TAG} ' + ' | '.join(log) + f' | normals turned deg p50 {np.median(ang[ang > 0.01]):.1f} max {ang.max():.1f}')
bpy.ops.wm.save_mainfile()
for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO', **({'export_vertex_color': 'ACTIVE', 'export_all_vertex_colors': False} if 'o24' in me.color_attributes else {}))   # r23 lead: keep sock24's lip mask as the only COLOR_0 (merge clash q2/q3: this export dropped the option and the open-pose lip tone was lost)
print('TEMPLENORM27 exported', TAG)
