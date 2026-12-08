# ROM poke-through check (CPU, linear blend skinning in rest space with the rig's dense weights): poses the body and each skinned
# garment and counts garment verts that end up inside the posed body (signed distance < -1 mm, within 4 cm of the skin), vs rest.
# usage: rom.py RIG.npz RIGBODY.json BODY.npz name=G.npz ... [out=json]
import sys, os, json, numpy as np, trimesh
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot
RIG, RB, BODY = sys.argv[1:4]; R = np.load(RIG); rb = json.load(open(RB)); B = np.load(BODY)
names = [str(n) for n in R['names']]; par = [str(p) for p in R['parents']]; H = R['heads'] * rb['scale'] + np.array(rb['shift'])
gar = {}; OUTJ = None; XFER = 0; HIDE = 0
for a in sys.argv[4:]:
    k, v = a.split('=')
    if k == 'out': OUTJ = v
    elif k == 'xfer': XFER = int(v)
    elif k == 'hide': HIDE = int(v)
    else: gar[k] = np.load(v)
BV = np.r_[B['V'], B['NT_V']]; BF = np.r_[B['F'], B['NT_F'] + len(B['V'])]
_, nn = cKDTree(B['Ms']).query(BV); BW = R['W'][nn].astype(float)
POSES = {
 'rest': {},
 'arms_abduct70': {'LeftArm': ('y', -70), 'RightArm': ('y', 70)},
 'arms_forward80': {'LeftArm': ('x', -80), 'RightArm': ('x', -80)},
 'elbows90': {'LeftForeArm': ('x', -90), 'RightForeArm': ('x', -90)},
 'mic_hold': {'RightArm': ('x', -50), 'RightForeArm': ('x', -110)},
 'step': {'LeftUpLeg': ('x', -45), 'LeftLeg': ('x', 60), 'RightUpLeg': ('x', 20)},
 'crouch': {'LeftUpLeg': ('x', -70), 'RightUpLeg': ('x', -70), 'LeftLeg': ('x', 90), 'RightLeg': ('x', 90)},
 'twist25': {'Spine1': ('z', 25)},
 'lean_side15': {'Spine': ('y', 15)},
}
def mats(pose):
    G = [None] * len(names)
    def g(i):
        if G[i] is not None: return G[i]
        L = np.eye(4)
        if names[i] in pose:
            ax, deg = pose[names[i]]; Rm = Rot.from_euler(ax, deg, degrees=True).as_matrix()
            L[:3, :3] = Rm; L[:3, 3] = H[i] - Rm @ H[i]
        p = par[i]; G[i] = (g(names.index(p)) @ L) if p and p in names else L; return G[i]
    return np.array([g(i) for i in range(len(names))])
def skin(V, W, M):
    W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); A = np.einsum('vj,jab->vab', W, M)
    return np.einsum('vab,vb->va', A[:, :3, :3], V) + A[:, :3, 3]
def xfer(V):
    """body-surface weight transfer: closest point on the rest body, barycentric blend of its dense rig weights"""
    tm = trimesh.Trimesh(BV, BF, process=False); cp, d, tid = trimesh.proximity.closest_point(tm, V)
    bc = trimesh.triangles.points_to_barycentric(BV[BF[tid]], cp); return np.einsum('vk,vkj->vj', np.clip(bc, 0, 1), BW[BF[tid]])
if XFER:
    gar = {k: dict(V=G['V'], F=G['F'], W=xfer(G['V'])) for k, G in gar.items()}
KEEP = np.ones(len(BF), bool)
if HIDE:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cover
    KEEP = ~cover.covered_faces(BV, BF, [(G['V'], G['F'].astype(int)) for G in gar.values()]); print('visible body faces', int(KEEP.sum()), 'of', len(BF))
res = {}
for pn, pose in POSES.items():
    M = mats(pose); bv = skin(BV, BW, M); tm = trimesh.Trimesh(bv, BF[KEEP], process=False); res[pn] = {}
    for gn, G in gar.items():
        gv = skin(G['V'], G['W'].astype(float), M); cp, d, tid = trimesh.proximity.closest_point(tm, gv)
        sd = ((gv - cp) * tm.face_normals[tid]).sum(1); bad = (sd < -0.001) & (d < 0.04)
        res[pn][gn] = dict(inside=int(bad.sum()), pct=round(100 * float(bad.mean()), 2), worst_mm=round(float(-sd[bad].min() * 1000) if bad.any() else 0, 1))
    print(pn, json.dumps(res[pn]), flush=True)
if OUTJ: json.dump(res, open(OUTJ, 'w'), indent=1)
