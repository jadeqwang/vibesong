# Transplant a clean MPFB male body onto Max below the neck, by vertex index (glb Body[:13380] == MPFB base body order).
#  1. uniform scale so the male's neck ring (Max verts at z 1.36-1.40) has Max's height
#  2. pose it into Max's rest (T-pose skeleton) with per-joint rigid Procrustes (each joint's dominant vertices), blended
#     by Max's own skin weights -> clean male SHAPE in Max's rest pose
#  3. blend into the original over z [z0, z1] (Max coords; nothing at or above z1 moves); arms/hands untouched (weights)
#  4. normals rotated like xmc_torso2; bbox must not grow (Godot quantisation); UVs/weights/morphs untouched
# usage: xmc_transplant.py IN.glb MALE.npz OUT.glb [z0=1.12 z1=1.235]
import sys, json, numpy as np, trimesh
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); from xmc_glb import GLB
IN, MALE, OUT = sys.argv[1:4]; P = dict(z0=1.12, z1=1.235, base='')
for kv in sys.argv[4:]:
    k, v = kv.split('='); P[k] = v if k == 'base' else float(v)
g = GLB(IN); pr = g.J['meshes'][0]['primitives'][0]; assert g.J['meshes'][0]['name'] == 'Body'
pa, na = pr['attributes']['POSITION'], pr['attributes']['NORMAL']
Pg = g.get(pa).astype(float); Ng = g.get(na).astype(float); idx = g.get(pr['indices']).reshape(-1, 3)
V = np.stack([Pg[:, 0], -Pg[:, 2], Pg[:, 1]], 1); gN = np.stack([Ng[:, 0], -Ng[:, 2], Ng[:, 1]], 1)
NB = 13380; M = np.load(MALE)['V'].astype(float); assert len(M) == NB
# glb vertex order is NOT the MakeHuman order (glTF export splits/reorders): map every glb vertex to the Blender base vertex
# (build/<pin>_base.npz Body/V, glTF coords; its first 13380 verts are in MPFB base order) by exact position
from scipy.spatial import cKDTree
BASE = P.get('base') or IN.replace('.glb', '_base.npz')
Bv = np.load(BASE)['Body/V'].astype(float); dmap, imap = cKDTree(Bv).query(Pg)
inb = (imap < NB) & (dmap < 5e-4)
Vb = np.stack([Bv[:NB, 0], -Bv[:NB, 2], Bv[:NB, 1]], 1)
Jg = g.get(pr['attributes']['JOINTS_0']).astype(int); Wg = g.get(pr['attributes']['WEIGHTS_0']).astype(float)
first = np.full(NB, -1); first[imap[inb][::-1]] = np.flatnonzero(inb)[::-1]
assert (first >= 0)[Bv[:NB, 1] < 1.30].all(), 'base map failed below the neck'   # unmapped = head/neck verts edited after the base (z >= 1.33)
miss = first < 0; first[miss] = 0
J = Jg[first]; W = Wg[first]; W[miss] = 0
if W.max() > 1.5: W /= 255.0
jn = [g.J['nodes'][j]['name'] for j in g.J['skins'][0]['joints']]
neck = (Vb[:, 2] > 1.36) & (Vb[:, 2] < 1.40) & (np.abs(Vb[:, 0]) < 0.08)
s = np.median(Vb[neck, 2]) / np.median(M[neck, 2]); M = M * s
dom = J[np.arange(NB), np.argmax(W, 1)]
T = {}
def procrustes(A, B):
    ma, mb = A.mean(0), B.mean(0); U, S_, Vt = np.linalg.svd((B - mb).T @ (A - ma)); d = np.sign(np.linalg.det(U @ Vt))
    R = U @ np.diag([1, 1, d]) @ Vt; return R, mb - R @ ma
for j in np.unique(dom):
    m = dom == j
    if m.sum() >= 30: T[j] = procrustes(M[m], Vb[m])
# torso-chain joints get ONE shared transform from all spine/hips verts (keeps the male torso shape intact, no shear)
torso_j = [j for j in T if jn[j] in ('Hips', 'Spine', 'Spine1', 'Spine2')]
mt = np.isin(dom, torso_j)
if mt.any():
    Rt = procrustes(M[mt], Vb[mt])
    for j in torso_j: T[j] = Rt
NV = np.zeros((NB, 3)); ws = np.zeros(NB)
for k in range(4):
    jj = J[:, k]; ok = np.array([j in T for j in jj]); w = W[:, k] * ok
    if not ok.any(): continue
    Rs = np.array([T[j][0] if j in T else np.eye(3) for j in jj]); ts = np.array([T[j][1] if j in T else np.zeros(3) for j in jj])
    NV += w[:, None] * (np.einsum('nij,nj->ni', Rs, M) + ts); ws += w
NV = NV / np.maximum(ws, 1e-9)[:, None]
armj = [j for j, n in enumerate(jn) if any(t in n for t in ('Arm', 'Hand', 'Shoulder', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky'))]
armw = np.array([W[i][np.isin(J[i], armj)].sum() for i in range(NB)])
z = Vb[:, 2]; b = np.clip((P['z1'] - z) / (P['z1'] - P['z0']), 0, 1); b = b * b * (3 - 2 * b)
b = b * np.clip(1 - armw / 0.5, 0, 1) * (ws > 0.5)
Db = b[:, None] * (NV - Vb)                                   # per base vertex displacement (Blender frame)
NVf = V.copy(); NVf[inb] = V[inb] + Db[imap[inb]]
moved = np.zeros(len(V), bool); moved[inb] = b[imap[inb]] > 0
assert (V[moved, 2].max() < P['z1'] + 1e-6), 'moved above z1'
def vn(X): return trimesh.Trimesh(X, idx, process=False).vertex_normals
n0, n1 = vn(V), vn(NVf)
def rotate(v, a_, b_):
    ax = np.cross(a_, b_); s_ = np.linalg.norm(ax, axis=1, keepdims=True); c = (a_ * b_).sum(1, keepdims=True)
    kx = np.where(s_ > 1e-9, ax / np.maximum(s_, 1e-12), 0)
    return v * c + np.cross(kx, v) * s_ + kx * (kx * v).sum(1, keepdims=True) * (1 - c)
newN = gN.copy(); newN[moved] = rotate(gN[moved], n0[moved], n1[moved]); newN /= np.linalg.norm(newN, axis=1, keepdims=True)
Pn = np.stack([NVf[:, 0], NVf[:, 2], -NVf[:, 1]], 1).astype('<f4'); Nn = np.stack([newN[:, 0], newN[:, 2], -newN[:, 1]], 1).astype('<f4')
Pn[~moved] = Pg[~moved].astype('<f4'); Nn[~moved] = Ng[~moved].astype('<f4')
lo, hi = Pg.min(0).astype('<f4'), Pg.max(0).astype('<f4')
grew = (Pn.min(0) < lo) | (Pn.max(0) > hi)
if grew.any(): Pn = np.clip(Pn, lo, hi)                  # never grow the quantisation box
mn, mx = g.J['accessors'][pa]['min'], g.J['accessors'][pa]['max']
g.put(pa, Pn); g.J['accessors'][pa]['min'], g.J['accessors'][pa]['max'] = mn, mx; g.put(na, Nn); g.save(OUT)
rep = dict(params=P, scale=float(s), mapped=int(inb.sum()), map_missing_base=int(miss.sum()), moved=int(moved.sum()), max_disp=float(np.linalg.norm(NVf - V, axis=1).max()), zmax_moved=float(V[moved, 2].max()),
           bbox_clipped=grew.tolist(), joints_fitted=sorted(jn[j] for j in T))
json.dump(rep, open(OUT.replace('.glb', '_transplant.json'), 'w'), indent=1); print('TRANSPLANT', rep)
