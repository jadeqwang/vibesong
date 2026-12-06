# r6/s/chinball.py (copy of tools/fc_fair.py, r6 skin fork): chin-only RADIAL smoothing about a centre inside the chin (cx0,cy0,cz0 Blender), r(dir) Gaussian-averaged over
#  directions (sig deg) among chin-box verts, displacement radial, capped fmax, same offset into every key; then the fc_fair normal step. Original header:
# blender -b build/TAG.blend -P tools/fc_fair.py -- TAG [k=v ...] : r5 fc (FACET5) silhouette de-faceting of the Body AFTER add_xkeys + jawsub, before export_base.
#  Zones (Blender coords, z up, -y forward): 'mid' = profile nose/philtrum/lip midline band (|x| < mw, z0m < z < z1m, -y > yfm);
#  'chin' = chin bottom band (|x| < cw, z0c < z < z1c, -y > yfc). Vertices touching the mouth bag / nostril pocket / eye bag (r13d MH_Inner/MH_EyeBag,
#  grown 'ring' rings) are fixed. Taubin low-pass (lam/mu, 'it' iterations), displacement along the (smoothed) vertex normal only, weight feathered to 0
#  at the zone border, capped at fmax (m). The same offset goes into EVERY shape key (key deltas unchanged). Custom normals in the zone: stored normal
#  blended (nmix) with Laplacian-smoothed geometric normals (nit passes) -> no shading facets. Saves the blend and re-exports TAG.glb (like jawsub).
import bpy, sys, numpy as np
from mathutils import Vector
W = '/home/jade/Documents/vibesong/work/max_r1'; a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]
Q = dict(mid=1, mw=0.016, z0m=1.400, z1m=1.478, yfm=0.085, chin=0, cw=0.045, z0c=1.350, z1c=1.393, yfc=0.03, ring=1, it=20, lam=0.5, mu=-0.53,
         fmax=0.0015, feather=0.4, nmix=1.0, nit=4, nonly=0, dbg=0, pmix=1.0, nmaxdeg=35.0, sig=12.0, cx0=0.0, cy0=-0.055, cz0=1.405)
PROF = next((x.split('=', 1)[1] for x in a[1:] if x.startswith('prof=')), None)   # frozen profile-fit offsets from tools/fc_prof.py (glTF coords, old verts)
Q.update({k: float(v) for k, v in (x.split('=') for x in a[1:] if '=' in x and not x.startswith('prof='))})
body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices); kbs = me.shape_keys.key_blocks
def get(coll, attr, k, dt=np.float64):
    x = np.zeros(len(coll) * k, dt); coll.foreach_get(attr, x); return x.reshape(-1, k) if k > 1 else x
co = get(me.vertices, 'co', 3); keys0 = [get(kb.data, 'co', 3) for kb in kbs]; assert np.abs(keys0[0] - co).max() < 1e-6
e2 = get(me.edges, 'vertices', 2, np.int32); deg = np.zeros(n); np.add.at(deg, e2.reshape(-1), 1)
lv = get(me.loops, 'vertex_index', 1, np.int32); ln = get(me.corner_normals, 'vector', 3)
nc = np.zeros((n, 3)); np.add.at(nc, lv, ln); nc /= np.maximum(np.linalg.norm(nc, axis=1, keepdims=True), 1e-9)
d0 = np.load(f'{W}/build/r13d_base.npz', allow_pickle=True); mats = list(d0['Body/mats']); n0 = len(d0['Body/V'])
bad = np.zeros(n, bool); t0 = d0['Body/tri']; ti = np.isin(d0['Body/tri_mat'], [mats.index(m) for m in ('MH_Inner', 'MH_EyeBag') if m in mats]); bad[t0[ti].reshape(-1)] = True
def grow(f):
    g = f.copy(); g[e2[f[e2[:, 1]], 0]] = True; g[e2[f[e2[:, 0]], 1]] = True; return g
for _ in range(int(Q['ring'])): bad = grow(bad)
def boxw(cx, z0, z1, yf):   # 1 inside, feathered to 0 over 'feather' of the box size at the borders
    x = np.abs(co[:, 0]) / cx; zz = (co[:, 2] - z0) / (z1 - z0); f = Q['feather']
    wx = np.clip((1 - x) / f, 0, 1); wz = np.clip(np.minimum(zz, 1 - zz) / (f / 2), 0, 1); wy = np.clip((-co[:, 1] - yf) / 0.01, 0, 1)
    return wx * wz * wy
wt = np.zeros(n)
if Q['mid']: wt = np.maximum(wt, boxw(Q['mw'], Q['z0m'], Q['z1m'], Q['yfm']))
if Q['chin']: wt = np.maximum(wt, boxw(Q['cw'], Q['z0c'], Q['z1c'], Q['yfc']))
wt[bad] = 0; zone = wt > 0
def lap(Y):
    acc = np.zeros_like(Y); np.add.at(acc, e2[:, 0], Y[e2[:, 1]]); np.add.at(acc, e2[:, 1], Y[e2[:, 0]]); return acc / np.maximum(deg, 1)[:, None] - Y
def fold_stats(C):
    me.vertices.foreach_set('co', C.reshape(-1)); me.update(); fnn = get(me.polygon_normals, 'vector', 3)
    le = get(me.loops, 'edge_index', 1, np.int32); pl = get(me.polygons, 'loop_total', 1, np.int32); lp = np.repeat(np.arange(len(pl)), pl)
    o = np.argsort(le, kind='stable'); les = le[o]; lps = lp[o]; two = np.nonzero(les[:-1] == les[1:])[0]
    ang = np.degrees(np.arccos(np.clip((fnn[lps[two]] * fnn[lps[two + 1]]).sum(1), -1, 1))); ez = zone[e2[les[two]]].all(1)
    if not ez.any(): return 'empty zone'
    return 'zone edges %d dihedral p50 %.1f p95 %.1f max %.1f n>30 %d' % (ez.sum(), np.median(ang[ez]), np.percentile(ang[ez], 95), ang[ez].max(), (ang[ez] > 30).sum())
log = [('zone verts', int(zone.sum()), 'full', int((wt > 0.99).sum())), ('before', fold_stats(co))]
d = np.zeros((n, 3))
if not Q['nonly'] and zone.any():
    c0 = np.array([Q['cx0'], Q['cy0'], Q['cz0']]); R = co - c0; r = np.linalg.norm(R, axis=1); U = R / r[:, None]
    zi = np.nonzero(zone | (boxw(Q['cw'] * 1.4, Q['z0c'] - .01, Q['z1c'] + .01, Q['yfc'] - .01) > 0))[0]   # neighbourhood incl. a margin ring
    cs = np.cos(np.radians(3 * Q['sig'])); X = co.copy(); zv = np.nonzero(zone)[0]
    for i in zv:
        dt = U[zi] @ U[i]; m = dt > cs; ang = np.degrees(np.arccos(np.clip(dt[m], -1, 1))); w = np.exp(-0.5 * (ang / Q['sig']) ** 2)
        X[i] = c0 + U[i] * ((w * r[zi][m]).sum() / w.sum())
    d = (X - co) * wt[:, None]; dl = np.linalg.norm(d, axis=1, keepdims=True); d *= np.minimum(1.0, Q['fmax'] / np.maximum(dl, 1e-12))
    dm = np.linalg.norm(d[zone], axis=1) * 1000; log.append(('move mm p50 %.2f p95 %.2f max %.2f signed mean %.3f' % (np.median(dm), np.percentile(dm, 95), dm.max(), (d * U).sum(1)[zone].mean() * 1000),))
if PROF:
    P_ = np.load(PROF); dg = P_['d']; dp = np.zeros((n, 3)); dp[P_['idx'], 0] = dg[:, 0]; dp[P_['idx'], 1] = -dg[:, 2]; dp[P_['idx'], 2] = dg[:, 1]   # glTF (x, y up, z fwd) -> Blender (x, -z, y)
    d = d + dp; pw = np.clip(np.linalg.norm(dp, axis=1) / 0.001, 0, 1); wt = np.maximum(wt, pw * Q['pmix']); zone = wt > 0
    log.append(('prof', PROF, 'verts', len(P_['idx']), 'max mm %.2f' % (np.abs(dg).max() * 1000)))
for kb, k0 in zip(kbs, keys0): kb.data.foreach_set('co', (k0 + d).reshape(-1))
C1 = co + d; log.append(('after', fold_stats(C1)))
# normals: zone verts get stored normal blended with smoothed fresh geometric normals
vn = get(me.vertex_normals, 'vector', 3); sn = vn.copy()
for _ in range(int(Q['nit'])): sn = sn + 0.5 * lap(sn); sn /= np.maximum(np.linalg.norm(sn, axis=1, keepdims=True), 1e-9)
m_ = (Q['nmix'] * wt * ~bad)[:, None]; nn = nc * (1 - m_) + sn * m_; nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
flip = (nn * nc).sum(1) < np.cos(np.radians(Q['nmaxdeg'])); nn[flip] = nc[flip]; log.append(('normals kept (>nmaxdeg)', int((flip & zone).sum())))
for p_ in me.polygons: p_.use_smooth = True
me.normals_split_custom_set_from_vertices([Vector(x) for x in nn]); me.update()
print(f'CHINBALL {TAG} {Q} {log} normal change in zone deg p50 %.1f max %.1f' % (np.median(np.degrees(np.arccos(np.clip((nn * nc).sum(1)[zone], -1, 1)))), np.degrees(np.arccos(np.clip((nn * nc).sum(1)[zone], -1, 1))).max()))
me['chinball'] = 1
if Q['dbg']: np.savez(f'{W}/build/{TAG}_fc_dbg.npz', co=C1, d=d, wt=wt)
bpy.ops.wm.save_mainfile()
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
print('CHINBALL exported', TAG)
