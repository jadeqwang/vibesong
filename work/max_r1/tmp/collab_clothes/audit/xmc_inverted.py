# Inverted-triangle check on the Body at the arm roots / shoulders, rest pose + posed (CPU LBS with the glb's own skeleton,
# viewer pose semantics). A triangle is "inverted" when its normal points toward the nearest bone segment (inside-out fold).
# usage: xmc_inverted.py GLB [SHOTS.json [shot names comma-separated]]
import sys, json, numpy as np
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); import xmc_glb; from xmc_glb import GLB
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/male'); import xmc_skel as xs
xmc_glb.NC['MAT4'] = 16
GL = sys.argv[1]; g = GLB(GL)
Ps, Fs, Js, Ws, off = [], [], [], [], 0
for m in g.J['meshes']:
    if m['name'] not in ('Body', 'MaxBody'): continue
    pr = m['primitives'][0]; A = pr['attributes']
    Ps.append(g.get(A['POSITION']).astype(float)); Fs.append(g.get(pr['indices']).reshape(-1, 3) + off); off += len(Ps[-1])
    Js.append(g.get(A['JOINTS_0']).astype(int)); Ws.append(g.get(A['WEIGHTS_0']).astype(float))
P, F, J4, W4 = np.concatenate(Ps), np.concatenate(Fs), np.concatenate(Js), np.concatenate(Ws)
sk = g.J['skins'][0]; N = g.J['nodes']; names = [N[j]['name'] for j in sk['joints']]
par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}
Gm = xs.node_globals(g.J); IB = g.get(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
pos = {names[k]: Gm[j][:3, 3] for k, j in enumerate(sk['joints'])}
parent = {names[k]: (N[par[j]]['name'] if j in par and N[par[j]]['name'] in names else None) for k, j in enumerate(sk['joints'])}
order = []
def visit(n):
    order.append(n); [visit(c) for c in names if parent[c] == n]
for r in [n for n in names if parent[n] is None]: visit(r)
def eul2q(e): x, y, z = np.radians(e); return Rot.from_euler('YXZ', [y, x, z])
def skin(d):
    Q, X, S = {}, {}, {}
    for n in order:
        p = parent[n]; q = eul2q(d[n]) if n in d else Rot.identity()
        Q[n] = (Q[p] * q) if p else q
        X[n] = (X[p] + Q[p].apply(pos[n] - pos[p])) if p else pos[n]
        M = np.eye(4); M[:3, :3] = Q[n].as_matrix(); M[:3, 3] = X[n] - Q[n].apply(pos[n]); S[n] = M   # posed * inv(rest), rest rot = node rot (identity-ish)
    Ms = np.array([S[n] for n in names])
    Ph = np.c_[P, np.ones(len(P))]
    out = np.zeros((len(P), 3))
    for c in range(4): out += W4[:, c:c + 1] * np.einsum('nij,nj->ni', Ms[J4[:, c]], Ph)[:, :3]
    return out, X
SEG = [('Spine2', 'Neck'), ('Spine1', 'Spine2'), ('LeftShoulder', 'LeftArm'), ('LeftArm', 'LeftForeArm'), ('RightShoulder', 'RightArm'), ('RightArm', 'RightForeArm'), ('Neck', 'Head')]
def inverted(X, J):
    # local fold test: face normal against the smoothed surface normal (welded by position, 3 rings of averaging)
    key = np.unique(np.round(X, 5), axis=0, return_inverse=True)[1].ravel(); K = key.max() + 1
    n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); c = X[F].mean(1)
    vn = np.zeros((K, 3))
    for k in range(3): np.add.at(vn, key[F[:, k]], n)
    from scipy.sparse import coo_matrix
    e = np.r_[np.c_[key[F[:, 0]], key[F[:, 1]]], np.c_[key[F[:, 1]], key[F[:, 2]]], np.c_[key[F[:, 2]], key[F[:, 0]]]]
    Adj = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(K, K)).tocsr(); Adj = ((Adj + Adj.T) > 0).astype(float)
    for _ in range(3): vn = vn + Adj @ vn
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
    sn = vn[key[F]].sum(1)
    area = np.linalg.norm(n, axis=1) > 1e-10
    inv = ((n * sn).sum(1) / np.maximum(np.linalg.norm(n, axis=1) * np.linalg.norm(sn, axis=1), 1e-12) < -0.2) & area
    zA = float(dict(a.split('=') for a in sys.argv if a.startswith('za=')).get('za', J['LeftArm'][1])); box = (np.abs(c[:, 0]) > 0.04) & (np.abs(c[:, 0]) < 0.30) & (c[:, 1] > zA - 0.12) & (c[:, 1] < zA + 0.12)
    if 'where' in sys.argv[-1:]: print('  folded tri centres (glTF x,y,z):', np.round(c[inv & box], 3)[:20].tolist())
    return int((inv & box & (c[:, 0] > 0)).sum()), int((inv & box & (c[:, 0] < 0)).sum())
X0, J0 = skin({})
res = {'rest': inverted(X0, J0)}
if len(sys.argv) > 2:
    shots = json.load(open(sys.argv[2])); want = sys.argv[3].split(',') if len(sys.argv) > 3 else None
    for sh in shots:
        if want and sh['name'] not in want: continue
        Xp, Jp = skin(sh.get('pose', {})); res[sh['name']] = inverted(Xp, Jp)
print('INVERTED (L,R) shoulder box', GL.split('/')[-1], res)
