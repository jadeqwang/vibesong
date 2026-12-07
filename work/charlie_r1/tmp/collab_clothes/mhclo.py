"""MakeHuman .mhclo fitting onto Charlie's Body without MPFB at runtime (xcc).
Charlie's Body keeps MakeHuman hm08 vertex order for verts 0..13379 (checked on p14x02: every Body edge among them exists in
the MPFB basemesh). Helper verts (tights/skirt, deleted on Charlie) = MPFB default helpers + displacement interpolated from the
nearest body verts. All maths in MH coordinates (decimetres, y up, z forward); Godot coords = MH * 0.1 (x, y, z)."""
import numpy as np
from scipy.spatial import cKDTree


def read_obj(path):
    V, VT, F, FT = [], [], [], []
    for ln in open(path, errors='ignore'):
        t = ln.split()
        if not t: continue
        if t[0] == 'v': V.append([float(x) for x in t[1:4]])
        elif t[0] == 'vt': VT.append([float(x) for x in t[1:3]])
        elif t[0] == 'f':
            ids = [p.split('/') for p in t[1:]]
            f = [int(p[0]) - 1 for p in ids]; ft = [int(p[1]) - 1 if len(p) > 1 and p[1] else -1 for p in ids]
            for k in range(1, len(f) - 1):   # fan-triangulate
                F.append([f[0], f[k], f[k+1]]); FT.append([ft[0], ft[k], ft[k+1]])
    return np.array(V), np.array(VT) if VT else None, np.array(F), np.array(FT)


def read_mhclo(path):
    d = dict(refs=[], w=[], off=[], scale={}, delete=[])
    mode = None
    for ln in open(path, errors='ignore'):
        t = ln.split()
        if not t or t[0].startswith('#'): continue
        if t[0] in ('x_scale', 'y_scale', 'z_scale'):
            d['scale'][t[0][0]] = (int(t[1]), int(t[2]), float(t[3])); continue
        if t[0] == 'verts': mode = 'v'; continue
        if t[0] == 'delete_verts': mode = 'd'; continue
        if t[0] in ('obj_file', 'name', 'material', 'z_depth', 'uuid', 'basemesh'):
            d[t[0]] = t[1] if len(t) > 1 else ''; mode = None if t[0] != 'z_depth' else mode; continue
        if mode == 'v':
            if len(t) == 9:
                d['refs'].append([int(x) for x in t[:3]]); d['w'].append([float(x) for x in t[3:6]]); d['off'].append([float(x) for x in t[6:9]])
            elif len(t) == 1:
                d['refs'].append([int(t[0])]*3); d['w'].append([1, 0, 0]); d['off'].append([0, 0, 0])
        elif mode == 'd':
            for x in t:
                try:
                    if '-' in x.strip('-'):
                        a, b = x.split('-'); d['delete'] += list(range(int(a), int(b)+1))
                    else: d['delete'].append(int(x))
                except ValueError: pass
    for k in ('refs', 'w', 'off'): d[k] = np.array(d[k])
    return d


def fit(clo, base):
    """base: (19158,3) basemesh in MH coords. Returns fitted cloth verts (MH coords)."""
    s = np.ones(3)
    for ax, i in (('x', 0), ('y', 1), ('z', 2)):
        if ax in clo['scale']:
            a, b, dist = clo['scale'][ax]; s[i] = abs(base[a, i] - base[b, i]) / dist
    P = np.einsum('nk,nkj->nj', clo['w'], base[clo['refs']])
    return P + clo['off'] * s


def charlie_base(mpfb_default, charlie_body_mh, k=8):
    """mpfb_default (19158,3) MH coords; charlie_body_mh (13380,3) MH coords (same order). Helpers follow by IDW displacement."""
    out = mpfb_default.copy(); out[:13380] = charlie_body_mh
    disp = charlie_body_mh - mpfb_default[:13380]
    tree = cKDTree(mpfb_default[:13380])
    d, i = tree.query(mpfb_default[13380:], k=k)
    w = 1 / np.maximum(d, 1e-4)**2; w /= w.sum(1, keepdims=True)
    out[13380:] = mpfb_default[13380:] + np.einsum('nk,nkj->nj', w, disp[i])
    return out
