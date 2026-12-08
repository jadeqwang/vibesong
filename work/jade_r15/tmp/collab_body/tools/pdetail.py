# parametric cargo-pants details shared by geometry (jb_pantsdetail.py) and texture (jb_pantstex.py): straps / buckles from the drawn
# bands (straps.json, per view), cargo pockets as profile-view rectangles on the outer side of each leg (both legs), flap at the top.
import json, numpy as np
POCKETS = [dict(y=(-0.093, 0.035), z=(0.46, 0.74), flap=0.055), dict(y=(-0.099, 0.052), z=(0.144, 0.344), flap=0.05)]
def load(fn):
    B = []
    for b in json.load(open(fn)):
        if b['view'] == 'profile' and b['hw'] < 0.008: continue          # strap seen edge-on at the leg front
        if abs(b['u'][0]) > 0.35: continue                               # neighbour figure
        if b['cls'] == 'black' and b['hw'] < 0.007: continue             # strap outlines, not buckles
        b['hw'] = max(b['hw'], 0.009) if b['cls'] == 'orange' else b['hw'] + 0.003
        B.append(b)
    # one strap drawn in pieces (interrupted by buckles): merge collinear orange bands of a view across small z gaps
    out = []
    for b in sorted(B, key=lambda b: (b['view'], b['cls'], b['z'][0])):
        p = out[-1] if out else None
        if p and p['view'] == b['view'] and p['cls'] == b['cls'] == 'orange' and 0 <= b['z'][0] - p['z'][-1] < 0.08 \
                and abs(b['u'][0] - p['u'][-1]) < 0.02 and b['view'] != 'profile':
            p['z'] = p['z'] + b['z']; p['u'] = p['u'] + b['u']; p['hw'] = max(p['hw'], b['hw'])
        else: out.append(dict(b))
    return out
def _face(view, n, mirror=False):
    if view == 'front': return n[:, 1] < 0.0
    if view == 'back': return n[:, 1] > 0.0
    return (n[:, 0] < 0.0) if mirror else (n[:, 0] > 0.0)
def bands(P, n, B):
    """-> label per point: 0 none, 1 strap, 2 buckle; edge = signed distance to the band edge (m, <0 inside)"""
    lab = np.zeros(len(P), np.int8); edge = np.full(len(P), 1.0)
    for b in B:
        z = np.array(b['z']); u = np.array(b['u'])
        for mirror in ((False, True) if b['view'] == 'profile' else (False,)):
            side = (P[:, 0] < 0) if mirror else (P[:, 0] > 0) if b['view'] == 'profile' else np.ones(len(P), bool)
            m = side & _face(b['view'], n, mirror) & (P[:, 2] >= z[0] - 0.002) & (P[:, 2] <= z[-1] + 0.002)
            if not m.any(): continue
            idx = np.flatnonzero(m); pu = {'front': P[idx, 0], 'back': -P[idx, 0], 'profile': P[idx, 1]}[b['view']]
            uc = np.interp(P[idx, 2], z, u); d = np.abs(pu - uc) - b['hw']
            dz = np.maximum(z[0] - P[idx, 2], P[idx, 2] - z[-1]); d = np.maximum(d, dz)
            ins = d < 0; L = 2 if b['cls'] == 'black' else 1
            sel = idx[ins]; lab[sel] = np.maximum(lab[sel], L); edge[idx] = np.minimum(edge[idx], d)
    return lab, edge
def pockets(P, n):
    """-> inside (bool), border distance (m, >0 inside), flap distance below the flap line (m; <0 above = flap)"""
    ins = np.zeros(len(P), bool); bd = np.full(len(P), -1.0); fd = np.full(len(P), 1.0)
    for pk in POCKETS:
        for sgn in (1, -1):
            m = (np.sign(P[:, 0]) == sgn) & (n[:, 0] * sgn > 0.3)
            y0, y1 = pk['y']; z0, z1 = pk['z']
            d = np.minimum.reduce([P[:, 1] - y0, y1 - P[:, 1], P[:, 2] - z0, z1 - P[:, 2]])
            k = m & (d > bd); bd[k] = d[k]; ins |= m & (d > 0)
            fd[k] = (z1 - pk['flap']) - P[k, 2]
    return ins, bd, fd
