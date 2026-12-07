"""CPU loader + skinning for the Charlie glb (xcc collab clothes). No GPU.
load(glb) -> dict of meshes {name: [(V(n,3), F(m,3), material_name, J(n,4), W(n,4)), ...]}, joints, rest globals.
pose_verts(...) applies the viewer.gd pose convention: euler (deg) rotation in MODEL space about the bone origin,
propagated to the bone's descendants (Godot set_bone_pose_rotation on rest)."""
import json, struct, numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def _q2m(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])


def _local(n):
    M = np.eye(4)
    if 'matrix' in n:
        return np.array(n['matrix']).reshape(4, 4).T
    S = np.diag(n.get('scale', [1, 1, 1]))
    R = _q2m(n.get('rotation', [0, 0, 0, 1]))
    M[:3, :3] = R @ S
    M[:3, 3] = n.get('translation', [0, 0, 0])
    return M


def load(path, meshes=None):
    """B1 switch: env XCC_BODY=build/xcc_b13.glb redirects every load of the pin (p29x1.glb) to that glb, and the CharlieBody
    primitives (new MPFB body) are listed under 'Body' too, so the garment scripts see the whole new body unchanged."""
    import os
    nb = os.environ.get('XCC_BODY')
    if nb and (path.endswith('p29x1.glb') or os.path.realpath(path) == os.path.realpath(nb)):
        D = _load(nb, None if meshes is None else list(meshes)+['CharlieBody'])
        def compact(p):   # keep only referenced verts (CharlieBody prims share one vertex set; Body seam prims keep stale verts)
            u, inv = np.unique(p['F'], return_inverse=True); n = len(p['V']); q = dict(p)
            for k, v in p.items():
                if isinstance(v, np.ndarray) and v.ndim >= 1 and len(v) == n and k != 'F': q[k] = v[u]
            q['F'] = inv.reshape(p['F'].shape); return q
        D['meshes']['Body'] = [compact(p) for p in D['meshes'].get('Body', [])] + [compact(p) for p in D['meshes'].pop('CharlieBody', [])]
        return D
    return _load(path, meshes)


def _load(path, meshes=None):
    f = open(path, 'rb'); f.read(12)
    l, _ = struct.unpack('<II', f.read(8)); j = json.loads(f.read(l))
    l2, _ = struct.unpack('<II', f.read(8)); binb = f.read(l2)

    def acc(i):
        a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]
        dt = np.dtype(CT[a['componentType']]); nc = NC[a['type']]
        off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        stride = bv.get('byteStride', dt.itemsize*nc)
        raw = np.frombuffer(binb, dtype=np.uint8, count=stride*(a['count']-1)+dt.itemsize*nc, offset=off)
        out = np.lib.stride_tricks.as_strided(raw, shape=(a['count'], dt.itemsize*nc), strides=(stride, 1)).copy()
        out = out.view(dt).reshape(a['count'], nc)
        if a.get('normalized'):
            out = out.astype(np.float32) / np.iinfo(dt).max
        return out
    # globals
    parent = {}
    for i, n in enumerate(j['nodes']):
        for c in n.get('children', []):
            parent[c] = i
    G = {}

    def glob(i):
        if i in G: return G[i]
        M = _local(j['nodes'][i])
        if i in parent: M = glob(parent[i]) @ M
        G[i] = M; return M
    for i in range(len(j['nodes'])): glob(i)
    skin = j['skins'][0]
    joints = skin['joints']
    IBM = acc(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    jnames = [j['nodes'][k]['name'] for k in joints]
    jparent = [joints.index(parent[k]) if parent.get(k) in joints else -1 for k in joints]
    mats = [m['name'] for m in j['materials']]
    out = {}
    for i, n in enumerate(j['nodes']):
        if 'mesh' not in n: continue
        if meshes and n['name'] not in meshes: continue
        prims = []
        for p in j['meshes'][n['mesh']]['primitives']:
            V = acc(p['attributes']['POSITION']).astype(np.float64)
            F = acc(p['indices']).reshape(-1, 3).astype(np.int64)
            Jn = acc(p['attributes']['JOINTS_0']).astype(np.int64) if 'JOINTS_0' in p['attributes'] else None
            Wn = acc(p['attributes']['WEIGHTS_0']).astype(np.float64) if 'WEIGHTS_0' in p['attributes'] else None
            UV = acc(p['attributes']['TEXCOORD_0']).astype(np.float64) if 'TEXCOORD_0' in p['attributes'] else None
            prims.append(dict(V=V, F=F, mat=mats[p['material']] if 'material' in p else '', J=Jn, W=Wn, UV=UV,
                              skinned='skin' in n, node_M=G[i]))
        out[n['name']] = prims
    Gj = np.array([G[k] for k in joints])
    return dict(meshes=out, jnames=jnames, jparent=jparent, Grest=Gj, IBM=IBM)


def _rot(e):
    a, b, c = np.radians(e)
    Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return Ry @ Rx @ Rz   # Godot Quaternion.from_euler default order YXZ


def bone_mats(D, pose):
    """Per-joint skinning matrix (4x4) for a viewer.gd pose dict."""
    nj = len(D['jnames']); Gp = D['Grest'].copy()
    # apply in hierarchy order (parents first): rotation about bone origin in model space
    order = sorted(range(nj), key=lambda k: _depth(D, k))
    delta = [np.eye(4) for _ in range(nj)]
    for k in order:
        par = D['jparent'][k]
        Dk = delta[par].copy() if par >= 0 else np.eye(4)
        name = D['jnames'][k]
        if name in pose:   # viewer.gd: global = Qparent * q * rest_g, i.e. q about the REST origin, then carried by the parent
            o = D['Grest'][k][:3, 3]   # (fixed 2026-12-07: was q applied after the parent = wrong for chained poses)
            R = np.eye(4); R[:3, :3] = _rot(pose[name])
            T1 = np.eye(4); T1[:3, 3] = o; T2 = np.eye(4); T2[:3, 3] = -o
            Dk = Dk @ T1 @ R @ T2
        delta[k] = Dk
    return np.array([delta[k] @ D['Grest'][k] @ D['IBM'][k] for k in range(nj)])


def _depth(D, k):
    d = 0
    while D['jparent'][k] >= 0:
        k = D['jparent'][k]; d += 1
    return d


def posed(D, pose, names=None):
    """List of (name, mat, Vposed, F) in model space."""
    S = bone_mats(D, pose)
    res = []
    for name, prims in D['meshes'].items():
        if names and name not in names: continue
        for p in prims:
            V = p['V']
            Vh = np.c_[V, np.ones(len(V))]
            if p['skinned'] and p['J'] is not None:
                M = np.einsum('nk,nkij->nij', p['W'], S[p['J']])
                Vp = np.einsum('nij,nj->ni', M, Vh)[:, :3]
            else:
                Vp = (p['node_M'] @ Vh.T).T[:, :3]
            res.append((name, p['mat'], Vp, p['F']))
    return res


def joint_pos(D, pose):
    S = bone_mats(D, pose)
    # posed joint origin = S @ (rest global origin)
    return {n: (S[k] @ D['Grest'][k][:, 3])[:3] for k, n in enumerate(D['jnames'])}
