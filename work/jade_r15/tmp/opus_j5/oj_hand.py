"""oj_hand: close the fanned fingers and tuck the thumb in the REST pose (rebind), as the drawing's relaxed hands.
usage: oj_hand.py IN.glb OUT.glb [spread_keep=0.3] [curl1=8] [curl2=6] [thumb=14]
World-space finger rotations are skinned onto every vertex weighted to the finger joints (LBS with the current binds),
then the finger nodes' local TRS and inverse binds are rewritten so the new shape IS the rest pose.
Only finger joints change; head/neck/hair joints and protected meshes are untouched (asserted)."""
import sys, numpy as np
sys.path.insert(0, 'tools')
from jbglb import xs
from splice import Splice
from scipy.spatial.transform import Rotation as Rot

a = sys.argv; IN, OUT = a[1], a[2]
kw = dict(spread_keep=.3, curl1=8., curl2=6., thumb=14.)
for t in a[3:]:
    k, v = t.split('='); kw[k] = float(v)
s = Splice(IN); J = s.J
N = {n.get('name'): i for i, n in enumerate(J['nodes'])}
G = xs.node_globals(J)
skin = J['skins'][0]; joints = skin['joints']; IBM = s.get(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
for k, j in enumerate(joints):  # bind == rest globals?
    assert np.allclose(np.linalg.inv(IBM[k]), G[j], atol=1e-4), J['nodes'][j]['name']
parent = {c: i for i, n in enumerate(J['nodes']) for c in n.get('children', [])}
def desc(i):
    out = [i]
    for c in J['nodes'][i].get('children', []): out += desc(c)
    return out
def rotT(axis, deg, pivot):
    M = np.eye(4); M[:3, :3] = Rot.from_rotvec(np.radians(deg) * axis / np.linalg.norm(axis)).as_matrix()
    M[:3, 3] = pivot - M[:3, :3] @ pivot; return M
D = {i: np.eye(4) for i in range(len(J['nodes']))}  # world delta per node
pos = lambda i: G[i][:3, 3]
report = {}
for side in ('Left', 'Right'):
    H = pos(N[side + 'Hand'])
    n = np.cross(pos(N[side + 'HandIndex1']) - H, pos(N[side + 'HandPinky1']) - H); n /= np.linalg.norm(n)
    if side == 'Right': n = -n  # cross order mirrors: flip so n is the back-of-hand normal on both sides
    n_back = n
    assert (n_back[0] > 0) == (side == 'Left'), (side, n_back)  # back of hand faces away from the body
    def fdir(f, i=1):
        p, q = pos(N[f'{side}Hand{f}{i}']), pos(N[f'{side}Hand{f}{i+1}']); return (q - p) / np.linalg.norm(q - p)
    m = fdir('Middle'); m_p = m - n_back * (m @ n_back)
    for f in ('Index', 'Ring', 'Pinky', 'Middle'):
        d = fdir(f); d_p = d - n_back * (d @ n_back)
        ang = np.degrees(np.arctan2(np.cross(m_p, d_p) @ n_back, m_p @ d_p))  # signed spread about the back normal
        r1 = N[f'{side}Hand{f}1']; piv = pos(r1)
        M = rotT(n_back, -ang * (1 - kw['spread_keep']), piv) if f != 'Middle' else np.eye(4)
        # flexion toward the palm at MCP (1) then PIP (2), axis = n_back x d
        d1 = (M[:3, :3] @ d)
        M = rotT(np.cross(n_back, d1), kw['curl1'], piv) @ M
        for i in desc(r1): D[i] = M @ D[i]
        r2 = N[f'{side}Hand{f}2']; piv2 = (D[r2] @ np.r_[pos(r2), 1])[:3]
        d2 = D[r2][:3, :3] @ fdir(f, 2)
        M2 = rotT(np.cross(n_back, d2), kw['curl2'], piv2)
        for i in desc(r2): D[i] = M2 @ D[i]
        report[f'{side}{f}_spread_before'] = round(float(ang), 1)
    # thumb: adduct toward the index finger
    t1 = N[side + 'HandThumb1']; td = fdir('Thumb'); ix = fdir('Index')
    ax = np.cross(td, ix)
    report[side + 'Thumb_to_index_before'] = round(float(np.degrees(np.arccos(td @ ix))), 1)
    M = rotT(ax, kw['thumb'], pos(t1))
    for i in desc(t1): D[i] = M @ D[i]
changed = [i for i in D if not np.allclose(D[i], np.eye(4))]
names = [J['nodes'][i]['name'] for i in changed]
assert all('Hand' in nm for nm in names), names
# new globals, local TRS, inverse binds
G2 = {i: D[i] @ G[i] for i in changed}
for i in changed:
    Pm = G2.get(parent[i], G[parent[i]]); L = np.linalg.inv(Pm) @ G2[i]
    nd = J['nodes'][i]; nd.pop('matrix', None)
    sc = np.linalg.norm(L[:3, :3], axis=0); assert np.allclose(sc, 1, atol=1e-4), sc
    nd['translation'] = [float(x) for x in L[:3, 3]]; nd['rotation'] = [float(x) for x in Rot.from_matrix(L[:3, :3]).as_quat()]
IBM2 = IBM.copy()
for k, j in enumerate(joints):
    if j in G2: IBM2[k] = np.linalg.inv(G2[j])
s.put(skin['inverseBindMatrices'], IBM2.transpose(0, 2, 1).reshape(-1, 16))
# skin every mesh's vertices that carry finger weight
jidx = {k for k, j in enumerate(joints) if j in G2}
Dk = np.stack([D[j] for j in joints])
moved = {}
for m in J['meshes']:
    for pi, p in enumerate(m['primitives']):
        A = p['attributes']
        if 'JOINTS_0' not in A: continue
        Jn = s.get(A['JOINTS_0']).astype(int); W = s.get(A['WEIGHTS_0']).astype(float)
        if s.J['accessors'][A['WEIGHTS_0']].get('normalized'): W = W / (255 if W.max() > 1.5 and W.max() <= 255 else 65535 if W.max() > 255 else 1)
        sel = np.isin(Jn, list(jidx)) & (W > 0)
        rows = sel.any(1)
        if not rows.any(): continue
        if m['name'] in ('Body', 'Eyes', 'JadeHair', 'Lash', 'TeethLib', 'TongueLib', 'JadeNeckTop'):
            used = np.zeros(len(Jn), bool); used[s.get(p['indices']).ravel()] = True
            assert not (rows & used).any(), ('protected mesh draws finger vertices', m['name'])
            continue  # hidden (unreferenced) hand verts of the protected head mesh: leave byte-identical
        W = W / W.sum(1, keepdims=True)
        Mv = np.einsum('vk,vkij->vij', W[rows], Dk[Jn[rows]])
        P = s.get(A['POSITION']); P[rows] = np.einsum('vij,vj->vi', Mv[:, :3, :3], P[rows]) + Mv[:, :3, 3]
        s.put(A['POSITION'], P)
        if 'NORMAL' in A:
            Nn = s.get(A['NORMAL']); Nn[rows] = np.einsum('vij,vj->vi', Mv[:, :3, :3], Nn[rows]); Nn[rows] /= np.linalg.norm(Nn[rows], axis=1, keepdims=True); s.put(A['NORMAL'], Nn)
        if 'TANGENT' in A:
            T = s.get(A['TANGENT']); T[rows, :3] = np.einsum('vij,vj->vi', Mv[:, :3, :3], T[rows, :3]); s.put(A['TANGENT'], T)
        moved[f"{m['name']}/{pi}"] = int(rows.sum())
        if p.get('targets'): print('WARN morph targets on', m['name'])
s.save(OUT)
print(dict(kw=kw, joints_changed=len(changed), moved=moved, **report))
