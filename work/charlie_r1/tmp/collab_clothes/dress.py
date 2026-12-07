"""Dress Charlie: fitted garments (garments_<tag>.npz) -> clearance push, skin weights from Body, append to the pinned glb (xcc).
usage: dress.py GARMENTS.npz SPEC.json SRC.glb OUT.glb
SPEC: {"layers": [[garment_name, material_name, clearance_m], ...] (inner -> outer), "materials": {name: gltf material dict}}"""
import sys, json, numpy as np
from scipy.spatial import cKDTree
import glbpose as g, glbappend

G = np.load(sys.argv[1]); spec = json.load(open(sys.argv[2])); src, dst = sys.argv[3], sys.argv[4]


def vnormals(V, F):
    n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]])
    N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    return N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


D = g.load(src, meshes=['Body'])
BV, BF, BJ, BW = [], [], [], []; o = 0
for p in D['meshes']['Body']:
    BV.append(p['V']); BF.append(p['F']+o); BJ.append(p['J']); BW.append(p['W']); o += len(p['V'])
BV = np.vstack(BV); BF = np.vstack(BF); BJ = np.vstack(BJ); BW = np.vstack(BW)
# weld split verts for normals
_, inv = np.unique(np.round(BV, 6), axis=0, return_inverse=True); inv = inv.ravel()
Vu = np.zeros((inv.max()+1, 3)); Vu[inv] = BV
BN = vnormals(Vu, inv[BF])[inv]
NJ = len(D['jnames'])
dense = np.zeros((len(BV), NJ)); np.add.at(dense, (np.repeat(np.arange(len(BV)), 4), BJ.ravel()), BW.ravel())
btree = cKDTree(BV)

under = [(BV, BN, btree)]
garments = []; report = {}
for name, mat, clear in spec['layers']:
    V = G[name+'/V'].copy(); F = G[name+'/F']
    moved = 0
    for it in range(6):
        N = vnormals(V, F)
        for (UV_, UN, UT) in under:
            d, i = UT.query(V, k=1)
            s = np.einsum('ij,ij->i', V-UV_[i], UN[i])
            need = clear - s
            m = (need > 0) & (d < 0.03)
            V[m] += need[m, None]*UN[i[m]]
            moved = max(moved, int(m.sum())) if it == 0 else moved
        # light Laplacian relax of pushed areas would go here; keep geometry otherwise
    N = vnormals(V, F)
    # weights: IDW over 6 nearest body verts
    if name+'/Wdense' in G.files:     # MakeHuman-style: weights through the mhclo binding (correct leg for inner-thigh verts)
        Wd = G[name+'/Wdense'].astype(np.float64)
    else:
        d, i = btree.query(V, k=6)
        w = 1/np.maximum(d, 1e-4)**2; w /= w.sum(1, keepdims=True)
        Wd = np.einsum('nk,nkj->nj', w, dense[i])
    top = np.argsort(-Wd, 1)[:, :4]; tw = np.take_along_axis(Wd, top, 1); tw /= tw.sum(1, keepdims=True)
    # per-corner UVs -> split verts
    FT = G[name+'/FT'] if name+'/FT' in G.files else None
    VT = G[name+'/VT'] if name+'/VT' in G.files else None
    if VT is not None and FT is not None and (FT >= 0).all():
        pairs = np.stack([F.ravel(), FT.ravel()], 1)
        up, pinv = np.unique(pairs, axis=0, return_inverse=True); pinv = pinv.ravel()
        vi, ti = up[:, 0], up[:, 1]
        gm = dict(name=name, V=V[vi], N=N[vi], F=pinv.reshape(-1, 3), UV=np.c_[VT[ti, 0], 1-VT[ti, 1]], J=top[vi], W=tw[vi])
    else:
        gm = dict(name=name, V=V, N=N, F=F, UV=None, J=top, W=tw)
    gm['material'] = spec['materials'][mat]
    garments.append(gm)
    report[name] = dict(verts=len(V), pushed_verts_first_pass=moved, clearance=clear)
    under.append((V, N, cKDTree(V)))
imgs = []
for nm, path in spec.get('images', []):
    imgs.append((nm, open(path, 'rb').read()))
glbappend.append(src, dst, garments, imgs)
print(json.dumps(report))
