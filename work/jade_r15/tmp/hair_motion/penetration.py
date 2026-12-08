# Hair-through-jacket/body check by CPU skinning (bone world matrices dumped by motion.gd) .
# Per frame: hair vertices that lie more than DEPTH behind the nearest jacket (or body) surface point within 4 cm (signed by its normal).
# usage: penetration.py ANIM.glb OUTDIR  -> OUTDIR/penetration.json
import sys, json, struct, glob, os, numpy as np
from scipy.spatial import cKDTree
DEPTH = 0.005
p, d = sys.argv[1], sys.argv[2]; b = open(p, 'rb').read()
jl = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + jl]); bin0 = 20 + jl + 8
def acc(i):
    a = g['accessors'][i]; bv = g['bufferViews'][a['bufferView']]
    n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
    dt = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}[a['componentType']]
    off = bin0 + bv.get('byteOffset', 0) + a.get('byteOffset', 0); st = bv.get('byteStride', 0); isz = np.dtype(dt).itemsize * n
    if st and st != isz: return np.frombuffer(b, np.uint8, a['count'] * st, off).reshape(a['count'], st)[:, :isz].copy().view(dt).reshape(a['count'], n)
    return np.frombuffer(b, dt, a['count'] * n, off).reshape(a['count'], n)
N = g['nodes']; sk = g['skins'][0]; jn = [N[j]['name'] for j in sk['joints']]
IBM = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)   # column-major
def mesh(name):
    n = [x for x in N if x.get('name') == name and 'mesh' in x][0]; P = []; Nn = []; J = []; W = []
    for pr in g['meshes'][n['mesh']]['primitives']:
        at = pr['attributes']; P.append(acc(at['POSITION'])); Nn.append(acc(at['NORMAL'])); J.append(acc(at['JOINTS_0']).astype(int))
        w = acc(at['WEIGHTS_0']).astype(float); W.append(w / w.sum(1, keepdims=True))
    return [np.concatenate(x).astype(float) if i != 2 else np.concatenate(x) for i, x in enumerate((P, Nn, J, W))]
hair = mesh('JadeHair'); jac = mesh('JadeJacket2'); body = mesh('JadeBody')
low = hair[0][:, 1] < 1.40   # hair below the head (where springs act)
hair = [x[low] for x in hair]
def skin(m, M):
    P, Nn, J, W = m; A = M[J]                                   # V x 4 x 4 x 4
    T = (A * W[..., None, None]).sum(1)
    v = np.einsum('vij,vj->vi', T[:, :3, :3], P) + T[:, :3, 3]
    n = np.einsum('vij,vj->vi', T[:, :3, :3], Nn); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    return v, n
out = {}
for fj in sorted(glob.glob(d + '/bones_*.json')):
    D = json.load(open(fj)); names = D['names']; idx = [names.index(x) for x in jn]
    for f, B in D['frames'].items():
        B = np.array(B); G = np.tile(np.eye(4), (len(B), 1, 1)); G[:, :3, 0] = B[:, 0:3]; G[:, :3, 1] = B[:, 3:6]; G[:, :3, 2] = B[:, 6:9]; G[:, :3, 3] = B[:, 9:12]
        M = G[idx] @ IBM
        hv, _ = skin(hair, M); r = {}
        for nm, m in (('jacket', jac), ('body', body)):
            v, n = skin(m, M); dist, k = cKDTree(v).query(hv, distance_upper_bound=0.04); ok = np.isfinite(dist)
            s = np.einsum('ij,ij->i', hv[ok] - v[k[ok]], n[k[ok]]); r[nm] = [int((s < -DEPTH).sum()), float(-s.min()) if len(s) else 0.0]
        out[int(f)] = r
json.dump(out, open(d + '/penetration.json', 'w'))
fr = sorted(out); J = np.array([out[f]['jacket'][0] for f in fr]); Bo = np.array([out[f]['body'][0] for f in fr])
print(os.path.basename(d.rstrip('/')), f"hair verts >{DEPTH*1000:.0f} mm inside jacket: median {np.median(J):.0f} max {J.max()} (frame {fr[int(J.argmax())]}, depth {max(out[f]['jacket'][1] for f in fr)*100:.1f} cm) | body: median {np.median(Bo):.0f} max {Bo.max()} | of {low.sum()} lower-hair verts")
