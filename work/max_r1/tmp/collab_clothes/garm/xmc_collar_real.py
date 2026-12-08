# Real turned-down point collar for Max's shirt (method B: collar band + leaf pattern pieces, sewn, folded, cloth-settled).
#   1. NECKLINE = boundary of the non-collar shirt faces, from the back centre round to where the front opening drops
#      steeply (the placket/front opening are not touched); symmetrised (left half averaged with the mirrored right half)
#      and resampled to 2*cols+1 columns.
#   2. COLLAR BAND (stand) sewn on the neckline: its bottom row runs `overlap` below the neckline on the outside of the
#      shirt (covers the seam), rises band_h at the back / band_hf at the front ends, top edge band_gap off the neck.
#      Radially and unsigned-distance cleared of body (body_clr) and shirt (shirt_clr).
#   3. ROLL LINE: a small rounded fold row over the band top; the leaf's neck edge is sewn just outside it.
#   4. LEAF (fall) pattern: width leaf_w round the back, widening (smoothstep from point_c0 along the half collar) into
#      the collar points of length point_len; each point's tip is set point_spread out sideways (+-x, spread collar).
#      Folded over at the roll line and DRAPED: every leaf column is marched down from the roll like stiff interfaced cloth
#      (leaves at drape_deg from vertical, each step the smallest angle >= previous - droop_deg that keeps it outside
#      band / shirt / body + clearances), so it falls over the band and lies on the shoulders and chest.
#      Then SETTLED with Blender cloth (CPU, scene scaled x sim_scale because cloth collisions are unstable at mm scale):
#      roll row pinned, gravity, stiff bending (bend), collisions with the shirt (and the band if band_col=1).
#      Settled leaf is symmetrised, Taubin-smoothed (post_smooth, removes collision jitter) and clearance-checked again.
#      (Blender 4.5 cloth ignored rest_shape_key in tests, so the rest shape is the draped leaf, not a flat piece.)
#   5. UVs: own patch in the free top-right corner of the 2048 suit texture (x 1688-2040, y 12-380: no other island there):
#      u = |3D arc along each row from the back centre|, v = 3D distance down each column (band bottom -> band top -> fold ->
#      leaf outer edge); same convention as xmc_crisp collarUV, so xmc_tex paints vertical stripes across the collar and
#      its collar_edge shade at the leaf's outer edge.
# usage: python xmc_collar_real.py IN.npz OUT.npz [k=v ...]       (work/max_r1/.venv python: numpy, scipy, trimesh, rtree)
#   body=PATH (T-pose glb, default build/xmn10T.glb)  blender=PATH  keep=1 (keep the sim temp dir under tmp_collar/)
#   POINT SHAPE:  point_len (m, 0.075) length of each collar point (roll line -> tip, along the leaf)
#                 point_spread (m, 0.045) sideways (+-x) set-out of each tip over the point's length: bigger = wider spread
#                 point_c0 (0.55) where along the half collar (0 back centre .. 1 front end) the leaf starts widening into the point
#                 drape_deg (20) how far out from vertical the leaf leaves the roll line (bigger = collar stands off the neck more)
#   xmc106: side_w (m, 0=off) narrower leaf where the point starts; ramp_lin=1 straight outer edge to the tip; roll_drop (m) leaf
#           root lowered at the back so a few mm of band shows above the leaf; min_deg leaf angle floor round the back (flare)
#   leaf_w (0.042) leaf width round the back; band_h (0.030) / band_hf (0.022) band height back / front; band_gap (0.008)
#   body_clr (0.004) shirt_clr (0.0018) band_clr (0.0015); bend (20) cloth bending; frames (30); frames=1 skips the settle
# The script runs itself inside Blender for the settle (blender -b --offline-mode --factory-startup --python THIS -- SIM_IN SIM_OUT).
import sys, os
try:
    import bpy
    IN_BLENDER = True
except ImportError:
    IN_BLENDER = False

# ----------------------------------------------------------------------------------------------- Blender stage
def blender_stage(sim_in, sim_out):
    import numpy as np
    D = dict(np.load(sim_in)); k_ = float(D['scale'])          # cloth sim is unstable at mm scale: run it scaled up by k_
    for nm in ('shirt_V', 'band_V', 'body_V', 'leaf_placed'): D[nm] = D[nm] * k_
    for nm in ('shirt_th', 'band_th', 'body_th'): D[nm] = D[nm] * k_
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = int(D['frames'])
    def mk(name, V, F):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(int(i) for i in f) for f in F]); me.update()
        ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob
    for nm, th in (('shirt', float(D['shirt_th'])), ('band', float(D['band_th']))):
        ob = mk(nm, D[nm + '_V'], D[nm + '_F'])
        if not int(D['use_col']) or (nm == 'band' and not int(D['band_col'])): continue
        ob.modifiers.new('col', 'COLLISION')
        ob.collision.thickness_outer = th; ob.collision.thickness_inner = 0.002; ob.collision.cloth_friction = 5.0; ob.collision.damping = 0.5
    leaf = mk('leaf', D['leaf_placed'], D['leaf_F'])   # rest = the draped leaf (Blender 4.5 ignored rest_shape_key in tests)
    vg = leaf.vertex_groups.new(name='pin')
    for i, w in enumerate(D['leaf_pin']):
        if w > 0: vg.add([i], float(w), 'REPLACE')
    md = leaf.modifiers.new('cloth', 'CLOTH'); cs = md.settings
    cs.quality = 12; cs.mass = float(D['mass']); cs.air_damping = 3.0
    cs.tension_stiffness = 60; cs.compression_stiffness = 60; cs.shear_stiffness = 30; cs.bending_stiffness = float(D['bend'])
    cs.tension_damping = 5; cs.compression_damping = 5; cs.shear_damping = 5; cs.bending_damping = 1.0
    cs.vertex_group_mass = 'pin'; cs.pin_stiffness = 5.0
    cc = md.collision_settings; cc.use_collision = True; cc.distance_min = float(D['shirt_th']); cc.collision_quality = 5; cc.use_self_collision = False
    md.point_cache.frame_start = 1; md.point_cache.frame_end = int(D['frames'])
    res = {}
    for f in range(1, int(D['frames']) + 1):
        sc.frame_set(f)
        if f in (1, int(D['frames']) // 2, int(D['frames'])):
            dg = bpy.context.evaluated_depsgraph_get(); ev = leaf.evaluated_get(dg); me = ev.to_mesh()
            res['f%d' % f] = np.array([v.co[:] for v in me.vertices]) / k_; ev.to_mesh_clear()
    res['final'] = res['f%d' % int(D['frames'])]
    np.savez(sim_out, **res)

if IN_BLENDER:
    a = sys.argv[sys.argv.index('--') + 1:]
    blender_stage(a[0], a[1])
    sys.exit(0)

# ----------------------------------------------------------------------------------------------- numpy stage
import numpy as np, trimesh, subprocess, tempfile, json, shutil
from collections import Counter, defaultdict
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'torso/tools'))
from xmc_glb import GLB

IN, OUT = sys.argv[1:3]
P = dict(body=os.path.join(ROOT, 'build/xmn10T.glb'), blender='/home/jade/opt/blender-4.5.17-linux-x64/blender',
         cols=24, band_rows=5, leaf_rows=10, overlap=0.004, band_h=0.030, band_hf=0.022, band_gap=0.008,
         leaf_w=0.042, point_len=0.075, point_spread=0.045, point_c0=0.55, drape_deg=20, droop_deg=1.0, drape_steps=30, drape_smooth=3, use_col=1, band_col=1,
         body_clr=0.004, shirt_clr=0.0018, band_clr=0.0015, bend=20.0, post_smooth=6, mass=0.05, frames=30, sim_scale=10.0, keep=0)
for kv in sys.argv[3:]:
    k, v = kv.split('=', 1); P[k] = v if k in ('body', 'blender', 'body_npz') else float(v)
info = {}

# ---- load
S = dict(np.load(IN, allow_pickle=True)); X = S['X'].astype(float); lab = S['lab']; nX0 = len(X)
SF = [list(map(int, f)) for f in S['SF']]; SUV = [np.array(u, float) for u in S['SUV']]
shirt = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)]))
oldC = set(int(i) for i in S['collarF'])
keepf = [i for i in range(len(SF)) if i not in oldC]
if 'body_npz' in P:   # xmm merge: combined bare body (z-up G, GF) from merge/xmm_extract.py (Astra ah10n: Body + MaxBody + MaxNeckTop)
    _B = np.load(P['body_npz']); G = _B['G'].astype(float); GF = _B['GF'].astype(np.int64)
else:
    g = GLB(P['body']); pr = g.J['meshes'][0]['primitives'][0]; Pg = g.get(pr['attributes']['POSITION']).astype(float)
    G = np.stack([Pg[:, 0], -Pg[:, 2], Pg[:, 1]], 1); GF = g.get(pr['indices']).reshape(-1, 3).astype(np.int64)
bm = trimesh.Trimesh(G, GF, process=False)

# ---- 1. neckline
ec = Counter()
for i in keepf:
    f = SF[i]
    if lab[f[0]] != shirt: continue
    for a, b in zip(f, f[1:] + f[:1]): ec[(min(a, b), max(a, b))] += 1
adj = defaultdict(list)
for (a, b), c in ec.items():
    if c == 1: adj[a].append(b); adj[b].append(a)
cand = [v for v in adj if X[v, 2] > 1.2 and abs(X[v, 0]) < 0.12]
cb = max(cand, key=lambda v: X[v, 1] + 5 * X[v, 2])          # back-centre-ish top boundary vertex
def walk(start, nxt):
    L = [start, nxt]
    while True:
        nb = [w for w in adj[L[-1]] if w != L[-2]]
        if not nb: break
        p0, p1 = X[L[-1]], X[nb[0]]; dxy = np.hypot(*(p1 - p0)[:2]); dz = p1[2] - p0[2]
        if dz < -P.get('neck_steep', 1.0) * dxy or len(L) > 200: break               # the front opening drops steeply: neckline ends here
        if p1[2] < P.get('neck_zmin', -9): break     # xmm merge: Astra's V opens at the neck side -> follow the V edge down to neck_zmin
        L.append(nb[0])
    return L
nbs = adj[cb]; A1 = walk(cb, nbs[0]); A2 = walk(cb, nbs[1])
if X[A1[-1], 0] < X[A2[-1], 0]: A1, A2 = A2, A1                # A1 runs to Max's left (+x)
loop = A2[::-1] + A1[1:]                                        # right front end .. back .. left front end
Pn = X[loop]
info['neckline_verts'] = len(loop); info['neck_front_ends'] = [Pn[0].round(4).tolist(), Pn[-1].round(4).tolist()]
# split at x = 0 crossing, symmetrise halves
def resample(Q, n):
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, Q[:, k]) for k in range(3)], 1), s[-1]
j = np.flatnonzero(np.diff(np.sign(Pn[:, 0])) != 0)[0]
w_ = Pn[j, 0] / (Pn[j, 0] - Pn[j + 1, 0]); C0 = Pn[j] + w_ * (Pn[j + 1] - Pn[j])
Lh = np.vstack([C0, Pn[j + 1:]]); Rh = np.vstack([C0, Pn[:j + 1][::-1]])
if Lh[-1, 0] < 0: Lh, Rh = Rh, Lh
M = int(P['cols']); hl, lenL = resample(Lh, M + 1); hr, lenR = resample(Rh, M + 1)
half = 0.5 * (hl + hr * [-1, 1, 1]); half[0, 0] = 0.0
info['neck_halflen_LR_mm'] = [round(lenL * 1000, 1), round(lenR * 1000, 1)]
Ncur = np.vstack([(half * [-1, 1, 1])[::-1], half[1:]])         # K = 2M+1 columns, -x .. back centre .. +x
K = len(Ncur); cpar = np.linspace(-1, 1, K)                       # -1 right front end, 0 back centre, +1 left front end
neck = (G[:, 2] > 1.355) & (G[:, 2] < 1.375) & (np.abs(G[:, 0]) < 0.07) & (np.abs(G[:, 1]) < 0.06)
ncx, ncy = 0.0, float(G[neck, 1].mean())

# body neck radius at angle/height (max radius of body verts in a thin slab, near the neck)
def body_r(phi, z):
    out = np.zeros(len(phi))
    for k in range(len(phi)):
        m = (np.abs(G[:, 2] - z[k]) < 0.006)
        q = G[m] - [ncx, ncy, 0]; r = np.hypot(q[:, 0], q[:, 1]); a = np.arctan2(q[:, 1], q[:, 0])
        d = np.abs((a - phi[k] + np.pi) % (2 * np.pi) - np.pi); s = (d < np.radians(12)) & (r < 0.09)
        out[k] = r[s].max() if s.any() else 0.04
    return out

# ---- 2. band
up = np.array([0, 0, 1.0])
phiN = np.arctan2(Ncur[:, 1] - ncy, Ncur[:, 0] - ncx)
rN = np.hypot(Ncur[:, 0] - ncx, Ncur[:, 1] - ncy)
fr = np.abs(cpar) ** 2
hb = P['band_h'] + (P['band_hf'] - P['band_h']) * fr
zT = Ncur[:, 2] + hb
rT = np.minimum(body_r(phiN, zT) + P['band_gap'], rN + 0.006); rT = 0.5 * (rT + rT[::-1])   # symmetric
T = np.stack([ncx + rT * np.cos(phiN), ncy + rT * np.sin(phiN), zT], 1)
dirB = (T - Ncur) / np.linalg.norm(T - Ncur, axis=1, keepdims=True)
Bext = Ncur - P['overlap'] * dirB
nb = int(P['band_rows'])
band_rows = [Bext] + [Ncur + (T - Ncur) * t for t in np.linspace(0, 1, nb)]
oT = np.stack([np.cos(phiN), np.sin(phiN), 0 * phiN], 1)          # horizontal outward at each column
Fold = T + up * 0.0016 + oT * 0.0014
R = T + oT * 0.0032 - up * 0.0004                                 # roll line: leaf neck edge, just outside the band top
info['band_top_z_back'] = round(float(T[M, 2]), 4); info['band_lean_back_mm'] = round(float((rN - rT)[M] * 1000), 1)

# clearance helpers (signed distances: + outside)
shF = np.array([f for i in keepf for f in ([SF[i]] if len(SF[i]) == 3 else [[SF[i][0], SF[i][k], SF[i][k + 1]] for k in range(1, len(SF[i]) - 1)])
                if lab[SF[i][0]] == shirt and X[SF[i]].mean(0)[2] > 1.0])
shm = trimesh.Trimesh(X, shF, process=False)
_, _, tb = trimesh.proximity.closest_point(bm, shm.triangles_center)
shN = shm.face_normals.copy(); flipS = ((shm.triangles_center - trimesh.proximity.closest_point(bm, shm.triangles_center)[0]) * shN).sum(1) < 0
shN[flipS] *= -1; shF[flipS] = shF[flipS][:, ::-1]; shm = trimesh.Trimesh(X, shF, process=False)   # consistent outward winding (Blender collision side)
def sdist(mesh, nrm, Q):
    cp, d, ti = trimesh.proximity.closest_point(mesh, Q); n = nrm[ti]; v = Q - cp
    sgn = np.where((v * n).sum(1) >= 0, 1.0, -1.0); along = np.abs((v * n).sum(1)) / np.maximum(d, 1e-9)
    return sgn * d, n, along
bN = None
def sdist_shirt(Q):
    # layered-garment sign: a point is outside the shirt if it is farther from the body than its closest shirt point
    cp, d, ti = trimesh.proximity.closest_point(shm, Q); n = shN[ti]
    _, dbq, _ = trimesh.proximity.closest_point(bm, Q); _, dbc, _ = trimesh.proximity.closest_point(bm, cp)
    sgn = np.where(dbq >= dbc, 1.0, -1.0); v = Q - cp; along = np.abs((v * n).sum(1)) / np.maximum(d, 1e-9)
    return sgn * d, n, along
def sdist_body(Q):
    # the Body is not watertight and has inward-wound flaps round the neck, so face normals can't sign the distance:
    # inside/outside by ray parity along the horizontal outward direction from the neck axis
    cp, d, ti = trimesh.proximity.closest_point(bm, Q)
    r = (Q - [ncx, ncy, 0]) * [1, 1, 0]; r /= np.linalg.norm(r, axis=1, keepdims=True) + 1e-12
    _, ri, _ = bm.ray.intersects_location(Q, r); inside = np.bincount(ri, minlength=len(Q)) % 2 == 1
    v = Q - cp; n = np.where((d > 1e-6)[:, None], v / np.maximum(d, 1e-9)[:, None], r)
    n = np.where(inside[:, None], -n, n)
    return np.where(inside, -d, d), n, np.ones(len(Q))
def make_rho_need(mesh, clr):
    def f(Q):
        O = Q.copy(); O[:, 0] = ncx; O[:, 1] = ncy; d = (Q - O); rq = np.linalg.norm(d, axis=1); d /= rq[:, None] + 1e-12
        loc, ri, ti = mesh.ray.intersects_location(O, d, multiple_hits=True)
        rh = np.linalg.norm(loc - O[ri], axis=1); ok = rh < rq[ri] + 0.03
        need = np.zeros(len(Q)); np.maximum.at(need, ri[ok], rh[ok] + clr[ti[ok]] + 0.0003)
        return need, rq
    return f
_bF = GF[G[GF].mean(1)[:, 2] > 1.1]
rho_need_bs = make_rho_need(trimesh.Trimesh(np.vstack([G, X]), np.vstack([_bF, shF + len(G)]), process=False),
                            np.concatenate([np.full(len(_bF), P['body_clr']), np.full(len(shF), P['shirt_clr'])]))
for _ in range(3):   # band rows (incl. the overlap row): radially clear of body (body_clr) and shirt (shirt_clr), symmetric
    BR = np.array(band_rows); need, rq = rho_need_bs(BR.reshape(-1, 3)); dr = np.maximum(need - rq, 0).reshape(len(BR), K)
    dr = np.maximum(dr, dr[:, ::-1]); o = (BR - [ncx, ncy, 0]) * [1, 1, 0]; o /= np.linalg.norm(o, axis=2, keepdims=True) + 1e-12
    BR = BR + dr[..., None] * o; band_rows = list(BR)
    if dr.max() == 0: break
BR = np.array(band_rows); o = (BR - [ncx, ncy, 0]) * [1, 1, 0]; o /= np.linalg.norm(o, axis=2, keepdims=True) + 1e-12
mvb = np.zeros(BR.shape[:2])
for step in range(1, 21):              # unsigned body distance >= body_clr everywhere (radial steps of 0.5 mm)
    _, db, _ = trimesh.proximity.closest_point(bm, (BR + mvb[..., None] * o).reshape(-1, 3)); bad = (db < P['body_clr'] + 0.0002).reshape(mvb.shape)
    if not bad.any(): break
    mvb[bad] += 0.0005; mvb = np.maximum(mvb, mvb[:, ::-1])
band_rows = list(BR + mvb[..., None] * o)
if P.get('band_smooth', 0) > 0:
    # xmc106: the per-column clearance pushes left 1-3 mm steps along the band rows (= notched collar top edge in renders);
    # smooth each band row along the collar (ends fixed), then re-clear outward with a smooth tent (as row0_smooth)
    for ri in range(1, len(band_rows)):
        q = band_rows[ri].copy()
        for _ in range(int(P['band_smooth'])): q[1:-1] = 0.5 * q[1:-1] + 0.25 * (q[:-2] + q[2:])
        oq = (q - [ncx, ncy, 0]) * [1, 1, 0]; oq /= np.linalg.norm(oq, axis=1, keepdims=True) + 1e-12
        for _ in range(3):
            need, rq = rho_need_bs(q); dr = np.maximum(need - rq, 0)
            _, dbq, _ = trimesh.proximity.closest_point(bm, q); dr = np.maximum(dr, np.where(dbq < P['body_clr'] + 0.0002, P['body_clr'] + 0.0003 - dbq, 0))
            dr = np.maximum(dr, dr[::-1])
            for _ in range(int(P.get('band_spread', 20))): dr[1:-1] = np.maximum(dr[1:-1], 0.5 * dr[1:-1] + 0.25 * (dr[:-2] + dr[2:]))
            if dr.max() == 0: break
            q = q + dr[:, None] * oq
        band_rows[ri] = q
# overlap row: lay it on the shirt (shirt_clr off its surface, outward), keeping body_clr; symmetric
cp0, _, ti0 = trimesh.proximity.closest_point(shm, band_rows[0]); r0 = cp0 + (P['shirt_clr'] + 0.0002) * shN[ti0]
rm = r0[::-1] * [-1, 1, 1]; rad = lambda q: np.hypot(q[:, 0] - ncx, q[:, 1] - ncy)
r0 = np.where((rad(r0) >= rad(rm))[:, None], r0, rm); r0[M, 0] = 0.0          # symmetric: each pair keeps the outer one (shirt is ~2 mm asymmetric)
o0 = (r0 - [ncx, ncy, 0]) * [1, 1, 0]; o0 /= np.linalg.norm(o0, axis=1, keepdims=True) + 1e-12
if P.get('row0_smooth', 0) > 0:
    # xmc104: the closest-point lay-on jumps at the shoulder seam (overlap row kinks out ~7 mm at the back corners = the
    # 'back-corner flick'); smooth along the row (ends fixed), then radially re-clear of shirt+body (outward pushes only)
    for _ in range(int(P['row0_smooth'])): r0[1:-1] = 0.5 * r0[1:-1] + 0.25 * (r0[:-2] + r0[2:])
    need, rq = rho_need_bs(r0); dr = np.maximum(need - rq, 0); dr = np.maximum(dr, dr[::-1])
    for _ in range(int(P.get('row0_spread', 0))): dr[1:-1] = np.maximum(dr[1:-1], 0.5 * dr[1:-1] + 0.25 * (dr[:-2] + dr[2:]))   # widen the push into a smooth tent
    r0 = r0 + dr[:, None] * o0; info['row0_reclear_mm'] = round(float(dr.max() * 1000), 2)
for step in range(20):
    _, db0, _ = trimesh.proximity.closest_point(bm, r0); bad = db0 < P['body_clr'] + 0.0002; bad = bad | bad[::-1]
    if not bad.any(): break
    r0[bad] += 0.0005 * o0[bad]
band_rows[0] = r0
T = band_rows[-1]; Fold = T + up * 0.0016 + oT * 0.0014; R = T + oT * 0.0032 - up * (0.0004 + P.get('roll_drop', 0) * (1 - fr))[:, None]   # roll_drop: leaf root sits lower at the back -> a few mm of band read above the leaf
bandV = np.vstack(band_rows + [Fold])
# ---- 4. leaf pattern: width leaf_w round the back growing (smoothstep from point_c0) to point_len at the front edge
nl = int(P['leaf_rows']); tt = np.linspace(0, 1, nl + 1)
sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
_ramp = (lambda x: np.clip(x, 0, 1)) if P.get('ramp_lin', 0) > 0 else sm
gpt = _ramp((np.abs(cpar) - P['point_c0']) / (1 - P['point_c0']))
if P.get('side_w', 0) > 0:
    # xmc106 classic narrow point: leaf_w at the back easing to a narrower side_w where the point starts (point_c0), then a
    # straight (ramp_lin=1) outer edge out to the tip of length point_len
    w_side = P['leaf_w'] + (P['side_w'] - P['leaf_w']) * sm(np.abs(cpar) / P['point_c0'])
    wl = np.where(np.abs(cpar) <= P['point_c0'], w_side, P['side_w'] + (P['point_len'] - P['side_w']) * gpt)
else:
    wl = P['leaf_w'] + (P['point_len'] - P['leaf_w']) * gpt
# tangent of the roll line toward the front end of each half
tg = np.gradient(R, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); tg *= np.sign(cpar + 1e-9)[:, None]
def mk_grid(nr, kk):
    return np.array([[r_ * kk + k, r_ * kk + k + 1, (r_ + 1) * kk + k + 1, (r_ + 1) * kk + k] for r_ in range(nr - 1) for k in range(kk - 1)])
bandF = mk_grid(len(band_rows) + 1, K)
_bc = bandV[bandF].mean(1); _bn = np.cross(bandV[bandF[:, 1]] - bandV[bandF[:, 0]], bandV[bandF[:, 2]] - bandV[bandF[:, 0]])
_fl = (_bn * ((_bc - [ncx, ncy, 0]) * [1, 1, 0])).sum(1) < 0; bandF[_fl] = bandF[_fl][:, ::-1]
bandm = trimesh.Trimesh(bandV, np.vstack([bandF[:, :3], bandF[:, [0, 2, 3]]]), process=False)
bandN = np.zeros((len(bandm.faces), 3)); cen = bandm.triangles_center
bandN = bandm.face_normals * np.sign(((cen - [ncx, ncy, 0]) * [1, 1, 0] * bandm.face_normals).sum(1))[:, None]
# SUPPORT = body + shirt + band. The clearance test is radial (from the neck axis, horizontal), so it needs no face normals
# (the Body has inward-wound flaps, the shirt is an open layered mesh): rho_s(Q) = outermost support hit + that layer's clearance
_bt = np.vstack([bandF[:, :3], bandF[:, [0, 2, 3]]])
supV = np.vstack([G, X, bandV]); supF = np.vstack([_bF, shF + len(G), _bt + len(G) + len(X)])
supC = np.concatenate([np.full(len(_bF), P['body_clr']), np.full(len(shF), P['shirt_clr']), np.full(len(_bt), P['band_clr'])])
rho_need = make_rho_need(trimesh.Trimesh(supV, supF, process=False), supC)
shband = trimesh.Trimesh(np.vstack([X, bandV]), np.vstack([shF, _bt + len(X)]), process=False)
def ok_pts(Q):
    # accepted leaf point: radially outside the support (+clearances), NOT under the shirt (an upward or up-outward ray from
    # it meets no shirt/band within 4 cm: catches the near-horizontal shoulder tops a radial ray misses), and at least
    # shirt_clr / body_clr from the shirt / body surfaces (unsigned)
    need, rq = rho_need(Q); ok = rq >= need
    o = (Q - [ncx, ncy, 0]) * [1, 1, 0]; o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-12
    for dv in (np.tile(up, (len(Q), 1)), (o + up) / np.sqrt(2)):
        loc, ri, _ = shband.ray.intersects_location(Q + 1e-5 * dv, dv, multiple_hits=False)
        loc = np.asarray(loc).reshape(-1, 3); hit = np.zeros(len(Q), bool)
        if len(ri): hit[ri[np.linalg.norm(loc - Q[ri], axis=1) < 0.04]] = True
        ok &= ~hit
    idx = np.flatnonzero(ok)
    if len(idx):
        _, ds, _ = trimesh.proximity.closest_point(shm, Q[idx]); _, db, _ = trimesh.proximity.closest_point(bm, Q[idx])
        ok[idx] = (ds >= P['shirt_clr']) & (db >= P['body_clr'])
    return ok
# DRAPE: each leaf column is marched down from the roll line like stiff interfaced cloth: it leaves the roll at drape_deg
# out from vertical, then each step takes the smallest angle (>= previous - droop) that keeps it outside the support,
# so it falls over the band and lies on the shirt. Arc length = the pattern width; the points also step sideways (+-x).
nst = int(P['drape_steps']); hstep = wl / nst
if P.get('front_aim', 0) > 0:
    # xmm merge: Astra's V opens at the neck side, so the collar ends sit at the side of the neck and a radial leaf would run out
    # over the shoulder; turn the march direction of the points toward the front (-y) so they fall down the chest
    _fa = (P['front_aim'] * gpt)[:, None]; oT = (1 - _fa) * oT + _fa * np.array([0, -1.0, 0]); oT /= np.linalg.norm(oT, axis=1, keepdims=True)
xs_ = np.sign(cpar)[:, None] * np.array([1.0, 0, 0]); lat = (gpt * P['point_spread'] / wl)[:, None] * xs_
angs = np.radians(np.arange(0, 91, 2.0))
pos = R.copy(); th = np.full(K, np.radians(P['drape_deg'])); path = [pos.copy()]
for st in range(nst):
    lo = np.maximum(th - np.radians(P['droop_deg']), np.radians(P.get('min_deg', 0)) * (1 - gpt))   # min_deg: stiff leaf keeps flaring off the back (shadow under its edge)
    A = lo[None, :] + angs[:, None]                                     # (na, K) candidate angles
    Dd = np.sin(A)[..., None] * oT[None] - np.cos(A)[..., None] * up + lat[None]
    Dd /= np.linalg.norm(Dd, axis=2, keepdims=True)
    C = pos[None] + hstep[None, :, None] * Dd
    okc = ok_pts(C.reshape(-1, 3)).reshape(len(angs), K)
    # xmm: fallback when no candidate clears (Astra's V edge: the opening has no support below) = keep descending at the
    # lowest candidate (j=0) instead of flying out horizontal (j=last); radial_clear fixes any remaining clearance afterwards
    j = np.where(okc.any(0), okc.argmax(0), 0 if P.get('fallback_low', 0) > 0 else len(angs) - 1)
    pos = C[j, np.arange(K)]; th = A[j, np.arange(K)]; path.append(pos.copy())
path = np.array(path)
ii = np.round(tt * nst).astype(int); placed = path[ii]
for it_ in range(int(P['drape_smooth'])):                          # light smoothing across columns, ends kept
    placed[1:, 1:-1] = 0.5 * placed[1:, 1:-1] + 0.25 * (placed[1:, :-2] + placed[1:, 2:])
placed = 0.5 * (placed + placed[:, ::-1] * [-1, 1, 1]); placed[:, M, 0] = 0.0; placed[0] = R
def radial_clear(L):     # move failing leaf points up-and-out (1 mm steps) until accepted; mirrored pairs take the bigger move
    L = L.copy(); o = (L[1:] - [ncx, ncy, 0]) * [1, 1, 0]; o /= np.linalg.norm(o, axis=2, keepdims=True) + 1e-12
    dv = (o + up) / np.sqrt(2); mv = np.zeros(L[1:].shape[:2])
    bad = ~ok_pts(L[1:].reshape(-1, 3)).reshape(-1, K)
    for step in range(1, 26):
        if not bad.any(): break
        mv[bad] = step * 0.001; Q = L[1:] + mv[..., None] * dv
        bad = bad & ~ok_pts(Q.reshape(-1, 3)).reshape(-1, K)
    mv = np.maximum(mv, mv[:, ::-1]); L[1:] += mv[..., None] * dv; return L, float(mv.max())
placed, _mx = radial_clear(placed)
info['drape_deg'] = P['drape_deg']

# ---- 4b. cloth settle in Blender (CPU)
leafF = mk_grid(nl + 1, K)
pin = np.zeros((nl + 1, K)); pin[0] = 1.0
tmp = tempfile.mkdtemp(prefix='collar_', dir=os.path.join(ROOT, 'tmp_collar')) if os.path.isdir(os.path.join(ROOT, 'tmp_collar')) else tempfile.mkdtemp(prefix='collar_')
simin, simout = os.path.join(tmp, 'sim_in.npz'), os.path.join(tmp, 'sim_out.npz')
near = lambda V, F, zmin: F[V[F].mean(1)[:, 2] > zmin]
np.savez(simin, scale=P['sim_scale'], frames=int(P['frames']), bend=P['bend'], mass=P['mass'], use_col=P['use_col'], band_col=P['band_col'], body_th=P['body_clr'], shirt_th=P['shirt_clr'], band_th=P['band_clr'],
         body_V=G, body_F=near(G, GF, 1.05), shirt_V=X, shirt_F=shF, band_V=bandV, band_F=bandF,
         leaf_placed=placed.reshape(-1, 3), leaf_F=leafF, leaf_pin=pin.ravel())
cmd = [P['blender'], '-b', '--offline-mode', '--factory-startup', '--python', os.path.abspath(__file__), '--', simin, simout]
r = subprocess.run(cmd, capture_output=True, text=True)
if not os.path.exists(simout): print(r.stdout[-3000:], r.stderr[-3000:]); raise SystemExit('blender sim failed')
SO = np.load(simout); Lf = SO['final'].reshape(nl + 1, K, 3)
info['sim_move_mm'] = round(float(np.linalg.norm(Lf - placed, axis=2).max() * 1000), 1)
# ---- symmetrise (column k <-> K-1-k, x mirrored), then clearance push
Lf = 0.5 * (Lf + Lf[:, ::-1] * [-1, 1, 1]); Lf[:, M, 0] = 0.0
Lf[0] = R
for it_ in range(int(P['post_smooth'])):      # remove the settle's collision jitter (crisp interfaced collar): Taubin along both grid directions
    for lam in (0.5, -0.53):
        Lp = Lf.copy(); Lp[1:-1, 1:-1] = 0.5 * Lf[1:-1, 1:-1] + 0.125 * (Lf[:-2, 1:-1] + Lf[2:, 1:-1] + Lf[1:-1, :-2] + Lf[1:-1, 2:])
        Lp[-1, 1:-1] = 0.5 * Lf[-1, 1:-1] + 0.25 * (Lf[-1, :-2] + Lf[-1, 2:])
        Lf = Lf + lam * 2 * (Lp - Lf); Lf[0] = R
for it in range(3):
    Lf, mx = radial_clear(Lf)
    if mx == 0: break
info['clear_iters'] = it

# ---- assemble the collar grid: band rows, band top, fold, leaf rows (row 0 = roll line R)
rows = band_rows + [Fold] + [Lf[i] for i in range(nl + 1)]
V = np.array(rows); nR = len(rows)
# final clearance report (unsigned distances; 'under shirt' = the up / up-out ray test of ok_pts)
nbr = len(band_rows) + 1                                            # band rows + fold row
if P.get('lay_k', 0) > 0:
    # xmm merge: lay the leaf onto the shirt (Astra's V/shoulder shape left the points floating 2-4 cm off the chest): leaf points
    # farther than lay_d from the shirt move toward their closest shirt point (kept lay_d off it, on their own side), weighted
    # by lay_k * row ramp (0 at the roll .. 1 at the outer edge); symmetrised and lightly smoothed each pass
    nl_ = nR - nbr - 1; wr = (np.arange(1, nl_ + 1) / nl_)[:, None, None] ** P.get('lay_pow', 1.0) * P['lay_k']
    for _ in range(int(P.get('lay_its', 4))):
        Lf = V[nbr + 1:].reshape(-1, 3); cp_, d_, _ = trimesh.proximity.closest_point(shm, Lf)
        tgt = cp_ + (Lf - cp_) / np.maximum(d_, 1e-9)[:, None] * P.get('lay_d', 0.004)
        mv_ = np.where((d_ > P.get('lay_d', 0.004))[:, None], tgt - Lf, 0).reshape(nl_, K, 3)
        V[nbr + 1:] += wr * mv_
        V = 0.5 * (V + V[:, ::-1] * [-1, 1, 1]); V[:, M, 0] = 0.0
        for _s in range(2): V[nbr + 2:, 1:-1] = 0.5 * V[nbr + 2:, 1:-1] + 0.25 * (V[nbr + 2:, :-2] + V[nbr + 2:, 2:])
    for _ in range(3):      # final push: no leaf point closer than lay_d to the shirt (outward along point - closest point)
        Lf = V[nbr + 1:].reshape(-1, 3); cp_, d_, _ = trimesh.proximity.closest_point(shm, Lf)
        pu = np.where((d_ < P.get('lay_d', 0.004))[:, None], (Lf - cp_) / np.maximum(d_, 1e-9)[:, None] * (P.get('lay_d', 0.004) - d_)[:, None], 0)
        V[nbr + 1:] += pu.reshape(nl_, K, 3); V = 0.5 * (V + V[:, ::-1] * [-1, 1, 1]); V[:, M, 0] = 0.0
_, dbody, _ = trimesh.proximity.closest_point(bm, V.reshape(-1, 3)); dbody = dbody.reshape(nR, K)
_, dsh, _ = trimesh.proximity.closest_point(shm, V.reshape(-1, 3)); dsh = dsh.reshape(nR, K)
info['min_body_mm'] = round(float(dbody.min() * 1000), 2)
info['shirt_mm_overlap_row'] = [round(float(dsh[0].min() * 1000), 2), round(float(dsh[0].max() * 1000), 2)]; info['shirt_mm_seam_row'] = round(float(dsh[1].min() * 1000), 2); info['min_shirt_mm_band_above_seam'] = round(float(dsh[2:nbr].min() * 1000), 2); info['min_shirt_mm_leaf'] = round(float(dsh[nbr + 1:].min() * 1000), 2)
info['leaf_pts_failing_clearance'] = int((~ok_pts(V[nbr + 1:].reshape(-1, 3))).sum())
info['tip_xyz'] = V[-1, -1].round(4).tolist(); info['sym_err_mm'] = round(float(np.abs(V - V[:, ::-1] * [-1, 1, 1]).max() * 1000), 3)
info['collar_top_z'] = round(float(V[:, :, 2].max()), 4)

base = len(X); Xn = np.concatenate([X, V.reshape(-1, 3)])
newF = mk_grid(nR, K) + base
for i, f in enumerate(newF):                                        # normals away from the neck axis
    p = Xn[f]; n = np.cross(p[1] - p[0], p[2] - p[0]); c3 = p.mean(0)
    if n @ np.array([c3[0] - ncx, c3[1] - ncy, 0]) < 0: newF[i] = f[::-1]
# ---- 5. UVs
uu = np.zeros((nR, K)); vv = np.zeros((nR, K))
for r_ in range(nR):                                                # u = arc along each row from the back centre (3D)
    s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(V[r_], axis=0), axis=1))]); uu[r_] = s_ - s_[M]
dv_ = np.concatenate([np.zeros((1, K)), np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=2), axis=0)])   # v = distance down each column
vv = dv_
uu = np.abs(uu)
NT = 2048; x0, y0 = 1688.0, 12.0; wmax, hmax = 2040 - x0, 380 - y0
ppm = min(1550.0, (wmax - 4) / uu.max(), (hmax - 4) / vv.max())
S['collarUV'] = np.array([x0, y0, ppm, uu.max() * ppm + 4, vv.max() * ppm + 4])
newUV = []
for f in newF:
    uv = []
    for vi in f:
        r_, k = divmod(int(vi) - base, K); uv.append(((x0 + uu[r_, k] * ppm) / NT, 1 - (y0 + vv[r_, k] * ppm) / NT))
    newUV.append(np.array(uv))
info['collarUV'] = S['collarUV'].round(1).tolist()

# ---- write
nnew = nR * K
oldshirt = np.array(sorted({v for i in keepf for v in SF[i] if lab[v] == shirt}))
_, nn = cKDTree(X[oldshirt]).query(V.reshape(-1, 3)); src = oldshirt[nn]
if P.get('same_side_src', 1) > 0:
    # xmc107: skin anchors from the nearest old shirt vertex ON THE SAME SIDE (x sign): at the front ends the nearest vertex was
    # on the other front panel (placket overlap) -> the band end followed the wrong side in pose (spike through the neck skin)
    VV = V.reshape(-1, 3)
    for sg in (1, -1):
        cand = oldshirt[(np.sign(X[oldshirt, 0]) == sg) & (X[oldshirt, 2] > 1.15)]; msk = (np.sign(VV[:, 0]) == sg) & (np.abs(VV[:, 0]) > 0.004)
        _, nn2 = cKDTree(X[cand]).query(VV[msk]); src[msk] = cand[nn2]
    info['src_side_changed'] = int((src != oldshirt[nn]).sum())
for key in list(S.keys()):
    if key in ('X', 'lab', 'SF', 'SUV', 'collarF', 'collarUV'): continue
    a_ = S[key]
    if isinstance(a_, np.ndarray) and a_.ndim >= 1 and a_.dtype != object and len(a_) == nX0:
        S[key] = np.concatenate([a_, V.reshape(-1, 3) if key == 'X0' else a_[src]])   # as xmc_cuff: X0 = new positions, the rest (t_an/bca skin anchors, sd, Xfb, folded) from the nearest old shirt vertex
SFo = [SF[i] for i in keepf] + [list(map(int, f)) for f in newF]; SUVo = [SUV[i] for i in keepf] + newUV
S['X'] = Xn; S['lab'] = np.concatenate([lab, np.full(nnew, shirt, lab.dtype)])
S['SF'] = np.array(SFo + [None], dtype=object)[:-1]; S['SUV'] = np.array(SUVo + [None], dtype=object)[:-1]
S['collarF'] = np.arange(len(keepf), len(SFo))
S['collar_grid'] = np.array([base, nR, K, nbr])      # xmc106: collar verts base.. as (nR rows x K cols); row nbr = leaf root (roll line R)
S['collar_real_params'] = json.dumps({k: v for k, v in P.items()}); S['collar_real_info'] = json.dumps(info)
np.savez(OUT, **S)
if not P['keep']: shutil.rmtree(tmp, ignore_errors=True)
print(json.dumps(info))
