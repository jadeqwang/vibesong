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
