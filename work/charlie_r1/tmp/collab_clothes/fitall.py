"""Fit candidate MHCLO garments onto Charlie (p29x1 Body) -> garments_<tag>.npz (Godot coords, metres). xcc."""
import sys, numpy as np, json
from scipy.spatial import cKDTree
import mhclo, glbpose as g
SP = '/tmp/claude-1000/s/981852437220/scratchpad/'
tag = sys.argv[1]; glb = sys.argv[2]
M = np.load('mpfb_base.npz'); C = np.load('ch14.npz')
toMH = lambda B: np.c_[B[:, 0], B[:, 2], -B[:, 1]]*10
mp = toMH(M['V']); ch14 = toMH(C['V'][:13380])
D = g.load(glb, meshes=['Body'])
Vg = np.vstack([p['V'] for p in D['meshes']['Body']])*10   # Godot = MH*0.1
dd, ii = cKDTree(Vg).query(ch14)
body = np.where(dd[:, None] < 0.01, Vg[ii], ch14)          # 1 mm
print('p29x1 vs p14x02 body: verts moved >1mm:', int((dd >= .01).sum()), 'max', dd.max())
base = mhclo.charlie_base(mp, body)
# skin weights per MH base vertex: body verts from the glb vertex they coincide with; helpers by IDW of nearest default-body verts
BJ = np.vstack([p['J'] for p in D['meshes']['Body']]); BW = np.vstack([p['W'] for p in D['meshes']['Body']])
NJ = len(D['jnames'])
dense = np.zeros((len(Vg), NJ)); np.add.at(dense, (np.repeat(np.arange(len(Vg)), 4), BJ.ravel()), BW.ravel())
baseW = np.zeros((len(mp), NJ)); baseW[:13380] = dense[ii]
dh, ih = cKDTree(mp[:13380]).query(mp[13380:], k=8)
wh = 1/np.maximum(dh, 1e-4)**2; wh /= wh.sum(1, keepdims=True)
baseW[13380:] = np.einsum('nk,nkj->nj', wh, baseW[ih])
src = json.load(open('garments.json'))
out = {}
for name, path in src.items():
    clo = mhclo.read_mhclo(path)
    import os
    V, VT, F, FT = mhclo.read_obj(os.path.join(os.path.dirname(path), clo['obj_file']))
    assert len(V) == len(clo['refs']), (name, len(V), len(clo['refs']))
    P = mhclo.fit(clo, base)*0.1
    s0 = mhclo.fit(clo, mp)  # default-body fit, sanity
    Wd = np.einsum('nk,nkj->nj', clo['w'].clip(0), baseW[clo['refs']])
    out[name+'/Wdense'] = Wd.astype(np.float32)
    out[name+'/V'] = P; out[name+'/F'] = F; out[name+'/FT'] = FT
    if VT is not None: out[name+'/VT'] = VT
    print(name, len(P), 'tris', len(F), 'bbox', P.min(0).round(3), P.max(0).round(3))
# split one-piece suits into connected components (top = _tee, bottom = _jeans)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
for name in [k[:-2] for k in list(out) if k.endswith('/V') and k.startswith('suit')]:
    V, F = out[name+'/V'], out[name+'/F']
    n, lab = connected_components(coo_matrix((np.ones(F.size), (F.ravel(), np.roll(F, 1, 1).ravel())), shape=(len(V),)*2), directed=False)
    comps = sorted(range(n), key=lambda k: -V[lab == k][:, 1].mean())
    for k, suf in zip(comps[:2], ['_tee', '_jeans']):
        keep = np.where(lab == k)[0]; remap = -np.ones(len(V), int); remap[keep] = np.arange(len(keep))
        fm = (lab[F[:, 0]] == k)
        out[name+suf+'/V'] = V[keep]; out[name+suf+'/F'] = remap[F[fm]]; out[name+suf+'/Wdense'] = out[name+'/Wdense'][keep]
        if name+'/FT' in out: out[name+suf+'/FT'] = out[name+'/FT'][fm]
        if name+'/VT' in out: out[name+suf+'/VT'] = out[name+'/VT']
np.savez(f'garments_{tag}.npz', **out)
