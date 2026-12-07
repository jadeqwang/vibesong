# Male torso candidate v2: reshape the FRONT half of the pinned Body's torso (z 0.88-1.24 only; nothing at or above z 1.24 moves)
# so the midline front profile follows a slim young-male target (flat pecs ~3 cm proud of the belly, no undercut)
# instead of the inherited bust-like chest (17 cm forward of the neck line, 6 cm undercut). Per-height depth scale about the
# torso's mid-plane, smoothed in z; normals rotated with the local surface change; bbox kept (Godot quantisation).
# usage: xmc_torso2.py IN.glb OUT.glb [chest=-0.150] [belly=-0.125] [top=1.24]
import sys, json, numpy as np, trimesh
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from xmc_glb import GLB
a = sys.argv[1:]; IN, OUT = a[0], a[1]; P = dict(chest=-0.150, belly=-0.125, top=1.24, bot=0.88, xw=0.06, prot=0)
for kv in a[2:]: k, v = kv.split('='); P[k] = float(v)
g = GLB(IN); pr = g.J['meshes'][0]['primitives'][0]; assert g.J['meshes'][0]['name'] == 'Body'
pa, na = pr['attributes']['POSITION'], pr['attributes']['NORMAL']
Pg = g.get(pa).astype(float); Ng = g.get(na).astype(float); idx = g.get(pr['indices']).reshape(-1, 3)
V = np.stack([Pg[:, 0], -Pg[:, 2], Pg[:, 1]], 1); gN = np.stack([Ng[:, 0], -Ng[:, 2], Ng[:, 1]], 1)
zs = np.arange(P['bot'] - 0.02, P['top'] + 0.03, 0.01)
torso = (np.abs(V[:, 0]) < 0.20)
PROT = P['prot'] > 0   # prot=1: profile = most protruding point over |x|<.08 (pecs), not the mean
MESH = trimesh.Trimesh(V, idx, process=False)
XS = (-0.08, -0.06, -0.04, -0.02, 0.02, 0.04, 0.06, 0.08) if PROT else (-0.05, -0.03, 0.03, 0.05)   # xmc3/xmc4 used the latter
def prof(z):
    fr, bk = [], []
    for x in XS:
        o = np.array([[x, -1.0, z], [x, 1.0, z]]); d = np.array([[0, 1.0, 0], [0, -1.0, 0]])
        loc, ri, _ = MESH.ray.intersects_location(o, d, multiple_hits=True)
        tor = np.abs(loc[:, 1]) < 0.3
        f_ = loc[(ri == 0) & tor, 1]; b_ = loc[(ri == 1) & tor, 1]
        if len(f_): fr.append(f_.min())
        if len(b_): bk.append(b_.max())
    fr = [min(fr)] if PROT else fr
    return np.mean(fr), np.mean(bk)
F, Bk = np.array([prof(z) for z in zs]).T
# target front profile (Blender y; more negative = further forward)
tz = [P['bot'], 0.95, 1.00, 1.05, 1.10, 1.15, 1.20, P['top']]
f_at = lambda z: np.interp(z, zs, F)
tv = [f_at(P['bot']), P['belly'] + 0.005, P['belly'], P['belly'] - 0.008, P['chest'] + 0.004, P['chest'], (P['chest'] + f_at(P['top'])) / 2, f_at(P['top'])]
T = np.interp(zs, tz, tv)
Yc = Bk - 0.5 * (Bk - F)                                         # mid-plane between back and front
K = (T - Yc) / (F - Yc)
K = np.convolve(np.pad(K, 2, mode='edge'), np.ones(5) / 5, 'valid')
K[zs >= P['top']] = 1; K[zs <= P['bot']] = 1
k = np.interp(V[:, 2], zs, K); yc = np.interp(V[:, 2], zs, Yc)
sel = torso & (V[:, 2] > P['bot']) & (V[:, 2] < P['top']) & (V[:, 1] < yc)
# fade toward the sides (arms/armpits untouched): full at |x|<0.10, zero at 0.19
wx = np.clip((0.19 - np.abs(V[:, 0])) / 0.09, 0, 1); wx = wx * wx * (3 - 2 * wx)
kk = 1 + (k - 1) * wx
NV = V.copy(); NV[sel, 1] = yc[sel] + (V[sel, 1] - yc[sel]) * kk[sel]
disp = NV - V; moved = np.linalg.norm(disp, axis=1) > 1e-7
def vn(X): return trimesh.Trimesh(X, idx, process=False).vertex_normals
n0, n1 = vn(V), vn(NV)
def rotate(v, a_, b_):
    ax = np.cross(a_, b_); s = np.linalg.norm(ax, axis=1, keepdims=True); c = (a_ * b_).sum(1, keepdims=True)
    kx = np.where(s > 1e-9, ax / np.maximum(s, 1e-12), 0)
    return v * c + np.cross(kx, v) * s + kx * (kx * v).sum(1, keepdims=True) * (1 - c)
newN = gN.copy(); newN[moved] = rotate(gN[moved], n0[moved], n1[moved]); newN /= np.linalg.norm(newN, axis=1, keepdims=True)
Pn = np.stack([NV[:, 0], NV[:, 2], -NV[:, 1]], 1).astype('<f4'); Nn = np.stack([newN[:, 0], newN[:, 2], -newN[:, 1]], 1).astype('<f4')
Pn[~moved] = Pg[~moved].astype('<f4'); Nn[~moved] = Ng[~moved].astype('<f4')
print('K', np.round(K,2), 'F', np.round(F,3)); print(Pn.min(0)-Pg.min(0), Pn.max(0)-Pg.max(0))
assert (Pn.min(0) >= Pg.min(0).astype('<f4')).all() and (Pn.max(0) <= Pg.max(0).astype('<f4')).all(), 'bbox grew'
mn, mx = g.J['accessors'][pa]['min'], g.J['accessors'][pa]['max']
g.put(pa, Pn); g.J['accessors'][pa]['min'], g.J['accessors'][pa]['max'] = mn, mx; g.put(na, Nn); g.save(OUT)
rep = dict(params=P, moved=int(moved.sum()), max_disp=float(np.linalg.norm(disp, axis=1).max()), zmax_moved=float(V[moved, 2].max()),
           profile=[dict(z=round(z, 3), front=round(f, 4), target=round(t, 4), k=round(kq, 3)) for z, f, t, kq in zip(zs, F, T, K)])
json.dump(rep, open(OUT.replace('.glb', '_torso.json'), 'w'), indent=0)
print('TORSO2', OUT, 'moved', rep['moved'], 'max disp %.4f' % rep['max_disp'], 'top moved z %.3f' % rep['zmax_moved'])
