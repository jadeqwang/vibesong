# Max skeleton + CPU LBS with the viewer pose semantics (same maths as audit/xmc_inverted.py: model-space YXZ Euler per bone,
# composed down the chain, rotation about the bone's rest origin; rest bone rotations are identity in these glbs).
import sys, json, numpy as np
from scipy.spatial.transform import Rotation as Rot
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
sys.path.insert(0, D + '/torso/tools'); import xmc_glb; from xmc_glb import GLB
sys.path.insert(0, D + '/male'); import xmc_skel as xs
xmc_glb.NC['MAT4'] = 16
def eul2q(e): x, y, z = np.radians(e); return Rot.from_euler('YXZ', [y, x, z])
def q2eul(q): y, x, z = q.as_euler('YXZ'); return [round(float(np.degrees(v)), 4) for v in (x, y, z)]
class Rig:
    def __init__(s, path, meshes=('Body', 'MaxBody', 'MaxNeckTop', 'MaxShirt', 'MaxJeans', 'MaxShoes')):
        g = GLB(path); s.g = g; sk = g.J['skins'][0]; N = g.J['nodes']
        s.names = [N[j]['name'] for j in sk['joints']]; s.bi = {n: i for i, n in enumerate(s.names)}
        par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; Gm = xs.node_globals(g.J)
        s.pos = {s.names[k]: Gm[j][:3, 3].copy() for k, j in enumerate(sk['joints'])}
        s.parent = {s.names[k]: (N[par[j]]['name'] if j in par and N[par[j]]['name'] in s.names else None) for k, j in enumerate(sk['joints'])}
        s.order = []
        def visit(n):
            s.order.append(n); [visit(c) for c in s.names if s.parent[c] == n]
        for r in [n for n in s.names if s.parent[n] is None]: visit(r)
        s.M = {}
        for m in g.J['meshes']:
            if m['name'] not in meshes: continue
            pr = m['primitives'][0]; A = pr['attributes']
            W = g.get(A['WEIGHTS_0']).astype(float)
            if W.max() > 1.5: W = W / 255.0
            s.M[m['name']] = dict(P=g.get(A['POSITION']).astype(float), F=g.get(pr['indices']).reshape(-1, 3).astype(np.int64),
                                  J=g.get(A['JOINTS_0']).astype(int), W=W)
    def fk(s, d):
        Q, X = {}, {}
        for n in s.order:
            p = s.parent[n]; q = (d[n] if isinstance(d.get(n), Rot) else eul2q(d[n])) if n in d else Rot.identity()
            Q[n] = (Q[p] * q) if p else q
            X[n] = (X[p] + Q[p].apply(s.pos[n] - s.pos[p])) if p else s.pos[n]
        return Q, X
    def mats(s, d):
        Q, X = s.fk(d); Ms = np.zeros((len(s.names), 4, 4))
        for i, n in enumerate(s.names):
            M = np.eye(4); M[:3, :3] = Q[n].as_matrix(); M[:3, 3] = X[n] - Q[n].apply(s.pos[n]); Ms[i] = M
        return Ms
    def skin(s, name, d, Ms=None):
        m = s.M[name]; Ms = s.mats(d) if Ms is None else Ms; Ph = np.c_[m['P'], np.ones(len(m['P']))]; out = np.zeros((len(Ph), 3))
        for c in range(4): out += m['W'][:, c:c + 1] * np.einsum('nij,nj->ni', Ms[m['J'][:, c]], Ph)[:, :3]
        return out
    def bone_verts(s, name, bone, wmin=0.9):
        m = s.M[name]; b = s.bi[bone]; w = (m['W'] * (m['J'] == b)).sum(1); return np.flatnonzero(w >= wmin)
