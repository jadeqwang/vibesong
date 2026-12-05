# blender -b build/TAG.blend -P tools/normsmooth24.py -- TAG [k=v ...] : r23 skin. CUSTOM-NORMAL smoothing in two zones of the Body mesh; no vertex moves (silhouette / IoU / texture untouched).
# Run AFTER jawsub.py / lipsub23.py (it reads the stored custom normals), BEFORE export_base.py. Saves the blend and re-exports the glb. Gate in the build: S24_NORM=1.
# Why: (jaw) the chin front turns into the flat under-chin shelf within one edge: the fitted normals flip from forward to straight down = a hard shadow line under the chin and a lit
#   shelf beside it in 3/4; the drawings have a soft terminator. (earroot) the ear island meets the cheek with a normal step = a crease line along the ear root.
# How: per-vertex normals are diffused over the mesh edges (nn <- mix(nn, mean of neighbours, lam * w), renormalised) inside a soft zone weight w.
#   jaw zone (model frame, y up, z forward): y 1.35..1.40, z > 0.02, |x| < 0.075, no ear vertices; earroot zone: `erings` edge rings either side of the ears-group border.
# k=v: do=jaw,earroot jdown=1 jn0=-0.15 jn1=-0.5 jit=24 jlam=0.6 eit=10 elam=0.6 erings=3 jy1=1.390 jy0=1.380 (the zone must end below the lower lip: at 1.402 the mouth-bag normals leaked into the lip rim = a dark shard under the lip)
import bpy, sys, numpy as np
from mathutils import Vector
W = '/home/jade/Documents/vibesong/work/jade_r15'; a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]; Q = dict(x.split('=') for x in a[1:] if '=' in x); f = lambda k, d: float(Q.get(k, d))
DO = Q.get('do', 'jaw,earroot').split(',')
body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices)
if me.get('normsmooth24') and not Q.get('force'): print('NORMSMOOTH24 already applied: nothing done'); sys.exit(0)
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
if 'jaw' in DO:
    wj = sstep(f('jy1', 1.390), f('jy0', 1.380), Y) * sstep(1.345, 1.355, Y) * sstep(0.015, 0.03, Z) * sstep(0.08, 0.065, np.abs(X)) * ~ear
    if f('jdown', 1) > 0: wj = wj * sstep(f('jn0', -0.15), f('jn1', -0.5), nc[:, 2])   # only vertices whose stored normal faces DOWN take part: the chin front keeps its normals (smoothing both sides darkened the chin disc by 1-1.6 L), the shelf side gets the soft terminator
    nn = diffuse(nn, wj, f('jit', 24), f('jlam', 0.6)); log.append(f'jaw verts {int((wj > 0.01).sum())}')
if 'earroot' in DO:
    b = np.zeros(n); x = ear.astype(float); mixed = (nbsum(x) > 0) & (nbsum(1 - x) > 0); head = (Y > 1.36) & (Y < 1.56); b[mixed & head] = 1; R = int(f('erings', 3)); we = b.copy()
    for r in range(1, R + 1):
        b = np.maximum(b, (nbsum(b) > 0).astype(float)); we = np.maximum(we, b * (1 - r / (R + 1)))
    we *= head; nn = diffuse(nn, we, f('eit', 10), f('elam', 0.6)); log.append(f'earroot verts {int((we > 0.01).sum())}')
ang = np.degrees(np.arccos(np.clip((nn * nc).sum(1), -1, 1)))
me.normals_split_custom_set_from_vertices([Vector(x) for x in nn]); me.update(); me['normsmooth24'] = 1
print(f'NORMSMOOTH24 {TAG} ' + ' | '.join(log) + f' | normals turned deg p50 {np.median(ang[ang > 0.01]):.1f} max {ang.max():.1f}')
bpy.ops.wm.save_mainfile()
for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO', **({'export_vertex_color': 'ACTIVE', 'export_all_vertex_colors': False} if 'o24' in me.color_attributes else {}))   # r23 lead: keep sock24's lip mask as the only COLOR_0 (merge clash q2/q3: this export dropped the option and the open-pose lip tone was lost)
print('NORMSMOOTH24 exported', TAG)
