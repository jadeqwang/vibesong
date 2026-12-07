# Dress the candidate glb: append shirt, jeans (MPFB male_casualsuit03, CC0) and shoes (punkduck tennis shoes, CC BY 3.0)
# as skinned meshes on the Body's skin; existing JSON entries and binary bytes are kept (garm/xmc_glbappend.py).
# Skin weights: each garment vertex takes the glb Body weights at its anchor point on the Body surface.
# usage: xmc_dress.py BODY.glb SUIT_FIT.npz SHOES.npz OUT.glb
import sys, numpy as np, trimesh
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/garm')
from xmc_glb import GLB
import xmc_glbappend as ga
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
BODY, SUIT, SHOES, OUT = sys.argv[1:5]
g = GLB(BODY); pr = g.J['meshes'][0]['primitives'][0]
Pg = g.get(pr['attributes']['POSITION']).astype(float); G = np.stack([Pg[:, 0], -Pg[:, 2], Pg[:, 1]], 1)
GF = g.get(pr['indices']).reshape(-1, 3); GJ = g.get(pr['attributes']['JOINTS_0']).astype(int); GW = g.get(pr['attributes']['WEIGHTS_0']).astype(float)
if GW.max() > 1.5: GW /= 255.0 if GW.max() < 256 else 65535.0
NJ = GJ.max() + 1
gb = trimesh.Trimesh(G, GF, process=False)
def dense(vi):
    Wd = np.zeros((len(vi), NJ)); 
    for k in range(4): np.add.at(Wd, (np.arange(len(vi)), GJ[vi, k]), GW[vi, k])
    return Wd
def weights_at(tri, bc):
    Wd = sum(dense(GF[tri, c]) * bc[:, c:c + 1] for c in range(3))
    J = np.argsort(-Wd, 1)[:, :4]; W = np.take_along_axis(Wd, J, 1); W /= W.sum(1, keepdims=True); return J, W
def build(name, X, SF, SUV, J4, W4, mat):
    # split vertices by (vertex, uv) corner, triangulate quads/ngons
    key = {}; V = []; UV = []; JJ = []; WW = []; F = []
    for f, u in zip(SF, SUV):
        ids = []
        for vi, uu in zip(f, u):
            k = (int(vi), round(float(uu[0]), 6), round(float(uu[1]), 6))
            if k not in key: key[k] = len(V); V.append(X[vi]); UV.append((uu[0], 1 - uu[1])); JJ.append(J4[vi]); WW.append(W4[vi])
            ids.append(key[k])
        for t in range(1, len(ids) - 1): F.append((ids[0], ids[t], ids[t + 1]))
    V = np.array(V); F = np.array(F)
    N = trimesh.Trimesh(V, F, process=False).vertex_normals
    gv = lambda A: np.stack([A[:, 0], A[:, 2], -A[:, 1]], 1)       # Blender -> glTF
    return dict(name=name, V=gv(V), N=gv(N), F=F, UV=np.array(UV), J=np.array(JJ), W=np.array(WW), material=mat)
S = np.load(SUIT, allow_pickle=True); X = S['X']; lab = S['lab']; SF = [list(map(int, f)) for f in S['SF']]; SUV = [np.array(u, float) for u in S['SUV']]
assert (S['gfaces'] == GF).all(), 'suit anchors were made on another body'
J4, W4 = weights_at(S['t_an'], S['bca'])
# final clearance (after the shirt fit moved vertices): smoothed outward push so no Body point is within CLEAR of the cloth
from scipy.sparse import csr_matrix
def clear_push(X, faces, CLEAR=0.005, its=5):
    e = np.array([(a, b) for f in faces for a, b in zip(f, f[1:] + f[:1])]); n = len(X)
    A = csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)); A = ((A + A.T) > 0).astype(float); deg = np.maximum(A.sum(1).A1, 1)[:, None]
    X = X.copy(); hist = []
    for it in range(its):
        cp, d, t = trimesh.proximity.closest_point(gb, X); sd = np.sign(((X - cp) * gb.face_normals[t]).sum(1)) * d
        need = np.where(sd > -0.012, np.clip(CLEAR - sd, 0, None), 0)   # deeper = mis-signed (crotch / armpit neighbours), leave
        hist.append((int((need > 0).sum()), round(float(need.max() * 1000), 1)))
        if need.max() < 5e-4: break
        Dv = need[:, None] * gb.face_normals[t]
        for k in range(3): Dv = np.where(need[:, None] > 0, Dv, 0.6 * (A @ Dv) / deg)
        X += Dv
    return X, hist
X, hist = clear_push(X, SF); print('CLEAR shirt+jeans (n, max mm) per iteration', hist)
# weights from the Body point under each FINAL cloth vertex (nearest triangle whose normal agrees with the cloth normal);
# the transfer anchors came from fit_body space and put shoulder-blade / armpit cloth on arm weights -> poke-through in A-pose
if 'wmode=anchor' not in sys.argv:
    from scipy.spatial import cKDTree
    T3 = np.array([(f[0], f[k], f[k + 1]) for f in SF for k in range(1, len(f) - 1)])
    cn = trimesh.Trimesh(X, T3, process=False).vertex_normals
    kd = cKDTree(gb.triangles_center); dd, ii = kd.query(X, k=24); tri = np.empty(len(X), int)
    for r in range(len(X)):
        ok = (gb.face_normals[ii[r]] @ cn[r]) > 0.3
        tri[r] = ii[r][np.argmax(ok)] if ok.any() else ii[r][0]
    cpw = trimesh.triangles.closest_point(gb.triangles[tri], X); bcw = np.clip(trimesh.triangles.points_to_barycentric(gb.triangles[tri], cpw), 0, 1)
    J4, W4 = weights_at(tri, bcw / bcw.sum(1, keepdims=True))
shirt = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)]))
gar = []
for gid, nm in ((shirt, 'MaxShirt'), (1 - shirt, 'MaxJeans')):
    fs = [i for i, f in enumerate(SF) if lab[f[0]] == gid]
    gar.append(build(nm, X, [SF[i] for i in fs], [SUV[i] for i in fs], J4, W4, dict(tex=0, pbrMetallicRoughness=dict(metallicFactor=0.0, roughnessFactor=0.9), doubleSided=True)))
H = np.load(SHOES, allow_pickle=True); XS = H['X']; HF = [list(map(int, f)) for f in H['SF']]; HUV = [np.array(u, float) for u in H['SUV']]
cp, d, t = trimesh.proximity.closest_point(gb, XS); bc = trimesh.triangles.points_to_barycentric(gb.triangles[t], cp)
J5, W5 = weights_at(t, np.clip(bc, 0, 1) / np.clip(bc, 0, 1).sum(1, keepdims=True))
gar.append(build('MaxShoes', XS, HF, HUV, J5, W5, dict(tex=1, pbrMetallicRoughness=dict(metallicFactor=0.0, roughnessFactor=0.8), doubleSided=True)))
ims = [('max_suit', open(f'{D}/garm/tex/xmc_suit_diffuse.png', 'rb').read()), ('max_shoes', open(f'{D}/garm/tex/xmc_shoes_diffuse.png', 'rb').read())]
ga.append(BODY, OUT, gar, images=ims)
print('DRESS', [(x['name'], len(x['V']), len(x['F'])) for x in gar], '->', OUT)
