# r10 cast: segmented statue -> engine asset (engine/assets/cast_r10/<hero>.json + .bin)
import numpy as np, json, sys, os
from scipy import ndimage as nd
from scipy.spatial.transform import Rotation as Rot
from seg import segment, NAMES, L
OUT = '/home/jade/Documents/vibesong/engine/assets/cast_r10'
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def bind(d_u, d_l=None, hint=None):
    """rotation (statue -> rest) taking bone dir d_u to -Y; the bend normal (d_u x d_l, or hint) to +Z"""
    d = unit(d_u); n = np.cross(d, unit(d_l)) if d_l is not None else None
    if n is None or np.linalg.norm(n) < 0.25: n = np.asarray(hint, float)
    n = n - (n @ d) * d; n = unit(n)
    A = np.stack([np.cross(-d, n), -d, n], 1)   # columns: statue vectors that map to X, Y, Z ... (we want R @ (-d) = Y? no: R d = -Y)
    # R maps statue -> rest: R @ d = -Y, R @ n = +Z, R @ (n x d)... build from bases
    S = np.stack([np.cross(n, -d), -d, n], 0)    # rows: statue-space images of rest X, Y, Z  => R = S (rows) maps statue v -> [x,y,z] coords in rest
    R = S
    if np.linalg.det(R) < 0: R[0] *= -1
    return R
def quat(R): x, y, z, w = Rot.from_matrix(R).as_quat(); return [float(x), float(y), float(z), float(w)]
def nohat(occ, rgb, LB, J, C):
    # Charlie without the cap: cap voxels (cap colours, above the brim line) go; a hair dome fills the skull under it
    from guitar import keyof, hexset
    H = C['nohat']; key = keyof(rgb); head = LB == L['head']; jj = np.arange(occ.shape[1])[None, :, None]
    surf = occ & ~nd.binary_erosion(occ); capc = np.isin(key, hexset(H['cap'])) & surf & head & (jj > H['j0'])
    lab = np.zeros(occ.shape, np.int8); lab[capc] = 1; lab[surf & ~capc] = 2
    _, ind = nd.distance_transform_edt(lab == 0, return_indices=True); near = lab[tuple(ind)]
    cap = head & (jj > H['j0']) & (near == 1)
    c = np.array(H['centre'], float); r = np.array(H['radii'], float)
    g = np.indices(occ.shape).astype(float) + 0.5
    dome = (((g[0] - c[0]) / r[0]) ** 2 + ((g[1] - c[1]) / r[1]) ** 2 + ((g[2] - c[2]) / r[2]) ** 2 < 1) & (jj > H['j0'] - 4)
    ii = np.arange(occ.shape[0])[:, None, None]
    keep = dome & (cap | (~occ & ((jj >= H.get('j_fill', 488)) | (ii < H.get('i_fill', 60)))))   # never fill in front of the face below the brow line
    rng = np.random.default_rng(7); hair = np.array([int(x, 16) for x in H['hair'].split(',')])
    pick = hair[rng.integers(0, len(hair), keep.sum())]
    rgb[keep] = np.c_[(pick >> 16) & 255, (pick >> 8) & 255, pick & 255]
    occ = (occ & ~cap) | keep; LB[cap & ~keep] = 0; LB[keep] = L['head']
    r_, g_, b_ = [rgb[..., q].astype(int) for q in range(3)]
    beige = (LB == L['head']) & (jj > H['j0'] - 2) & (r_ > 140) & (r_ < 229) & (r_ - b_ > 25) & (r_ - b_ < 95) & (g_ > 115)
    pick = hair[rng.integers(0, len(hair), beige.sum())]; rgb[beige] = np.c_[(pick >> 16) & 255, (pick >> 8) & 255, pick & 255]
    print('nohat: cap voxels', int(cap.sum()), 'dome fill', int(keep.sum()))
    return occ, rgb, LB
def main(h):
    base = h.replace('_nohat', '')
    J = json.load(open(f'joints_{base}.json')); C = json.load(open(f'cfg_{base}.json'))
    occ, rgb, LB, G, surf0 = segment(base, J, C)
    occ0 = occ
    if h.endswith('_nohat'): occ, rgb, LB = nohat(occ, rgb.copy(), LB, J, C); surf0 = occ & ~nd.binary_erosion(occ)
    if os.path.exists(f'LBfix_{h}.py'): exec(open(f'LBfix_{h}.py').read())
    rgb = rgb.copy()
    # recolour voxels exposed by the cut-outs (guitar / cap removal) from the nearest ORIGINAL surface voxel of the same label
    for li in range(1, len(NAMES)):
        m = LB == li
        if not m.any(): continue
        ex = m & ~nd.binary_erosion(m) & ~surf0
        # only voxels whose exposure comes from a removed neighbour region (guitar), not from rig cuts: next to the guitar / outside
        near_removed = nd.binary_dilation((LB == L['guitar']) if li != L['guitar'] else ((LB > 0) & (LB != L['guitar'])), iterations=2)
        ex &= near_removed
        src = m & surf0 & ~near_removed if li != L['guitar'] else m & surf0
        if not ex.any() or not src.any(): continue
        _, ind = nd.distance_transform_edt(~src, return_indices=True)
        p = np.argwhere(ex); q = ind[:, p[:, 0], p[:, 1], p[:, 2]].T
        rgb[p[:, 0], p[:, 1], p[:, 2]] = rgb[q[:, 0], q[:, 1], q[:, 2]]
    from guitar import skinlike
    sk = skinlike(rgb)
    for pn in ['handR', 'handL']:
        m = LB == L[pn]; bad = m & ~sk; src = m & sk
        if C.get('guitar') and bad.any() and src.any():
            _, ind = nd.distance_transform_edt(~src, return_indices=True); p = np.argwhere(bad); q = ind[:, p[:, 0], p[:, 1], p[:, 2]].T
            rgb[p[:, 0], p[:, 1], p[:, 2]] = rgb[q[:, 0], q[:, 1], q[:, 2]]
    js = np.where(occ0.any((0, 2)))[0]; jmin, jmax = js.min(), js.max() + 1   # (nohat: the capped statue's height -> same scale)
    s = C['target_h'] / (jmax - jmin)
    cx = (J['ankleR'][0] + J['ankleL'][0]) / 2; cz = (J['ankleR'][2] + J['ankleL'][2]) / 2
    M = lambda p: np.array([(p[0] - cx) * s, (p[1] - jmin) * s, (p[2] - cz) * s])
    P = {k: M(v) for k, v in J.items()}
    # binds
    Rb = {}
    for sd in 'RL':
        du = P['elbow' + sd] - P['shoulder' + sd]; dl = P['wrist' + sd] - P['elbow' + sd]
        Rb['uarm' + sd] = bind(du, dl, [0, 0, 1]); Rb['larm' + sd] = bind(dl, -du if False else None, Rb['uarm' + sd].T @ np.array([0, 0, 1.0]))
        Rb['hand' + sd] = Rb['larm' + sd]
        Rb['thigh' + sd] = bind(P['knee' + sd] - P['hip' + sd], None, [0, 0, 1]); Rb['shin' + sd] = bind(P['ankle' + sd] - P['knee' + sd], None, [0, 0, 1])
        Rb['foot' + sd] = Rb['toe' + sd] = Rb['shin' + sd]
    # rest pivots
    RP = {'hip': P['hip'], 'waist': P['waist'], 'neck': P['neck']}
    for sd in 'RL':
        RP['shoulder' + sd] = P['shoulder' + sd]; RP['elbow' + sd] = RP['shoulder' + sd] + [0, -np.linalg.norm(P['elbow' + sd] - P['shoulder' + sd]), 0]
        RP['wrist' + sd] = RP['elbow' + sd] + [0, -np.linalg.norm(P['wrist' + sd] - P['elbow' + sd]), 0]
        RP['hip' + sd] = P['hip' + sd]; RP['knee' + sd] = RP['hip' + sd] + [0, -np.linalg.norm(P['knee' + sd] - P['hip' + sd]), 0]
        RP['ankle' + sd] = RP['knee' + sd] + [0, -np.linalg.norm(P['ankle' + sd] - P['knee' + sd]), 0]
        RP['toe' + sd] = RP['ankle' + sd] + Rb['shin' + sd] @ (P['toe' + sd] - P['ankle' + sd])
    # part -> (joint pivot name statue / rest, bind, ball parent)
    PART = {'pelvis': ('hip', None), 'chest': ('waist', 'pelvis'), 'head': ('neck', 'chest')}
    for sd in 'RL':
        PART.update({'uarm' + sd: ('shoulder' + sd, 'chest'), 'larm' + sd: ('elbow' + sd, 'uarm' + sd), 'hand' + sd: ('wrist' + sd, 'larm' + sd),
                     'thigh' + sd: ('hip' + sd, 'pelvis'), 'shin' + sd: ('knee' + sd, 'thigh' + sd), 'foot' + sd: ('ankle' + sd, 'shin' + sd), 'toe' + sd: ('toe' + sd, 'foot' + sd)})
    BALL = C.get('ball', {})
    def rball(part):
        b = {'uarm': C['r_ua'] * 0.85, 'larm': C['r_la'] * 0.9, 'hand': C['r_hand'] * 0.75, 'thigh': C['r_thigh'] * 0.8, 'shin': C['r_shin'] * 0.85, 'foot': C['r_shin'] * 0.7, 'toe': 6, 'chest': C['torso_r'][0] * 0.7, 'head': C.get('r_neck', 15)}
        for k, v in b.items():
            if part.startswith(k): return BALL.get(k, v)
        return 0
    # rest sole height
    ys = []
    for sd in 'RL':
        for pn in ['foot' + sd, 'toe' + sd]:
            v = (np.argwhere(LB == L[pn]) + 0.5); v = np.c_[(v[:, 0] - cx) * s, (v[:, 1] - jmin) * s, (v[:, 2] - cz) * s]
            piv = 'ankle' + sd if pn.startswith('foot') else 'toe' + sd
            ys.append(((v - P[piv]) @ Rb[pn].T + RP[piv])[:, 1].min() - 0.5 * s)
    dy = -min(ys)
    for k in RP: RP[k] = RP[k] + [0, dy, 0]
    blob = bytearray(); parts = []
    def addgrid(mask, name, joint, statue_piv, R, extra=None):
        ii = np.argwhere(mask); lo = ii.min(0); hi = ii.max(0) + 1; sub = mask[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]]
        ex = sub & ~nd.binary_erosion(sub, border_value=0)
        A = np.ascontiguousarray(sub.transpose(2, 1, 0)); E = np.ascontiguousarray(ex.transpose(2, 1, 0))
        cols = np.ascontiguousarray(rgb[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]].transpose(2, 1, 0, 3))[E]
        o1 = len(blob); blob.extend(np.packbits(A.ravel(), bitorder='little').tobytes()); o2 = len(blob); blob.extend(cols.astype(np.uint8).tobytes())
        org = [float((lo[0] - cx) * s - statue_piv[0]), float((lo[1] - jmin) * s - statue_piv[1]), float((lo[2] - cz) * s - statue_piv[2])]
        d = {'name': name, 'joint': joint, 'dims': [int(x) for x in sub.shape], 'origin': org, 'occ': [o1, o2 - o1], 'col': [o2, len(blob) - o2], 'nex': int(E.sum()),
             'quat': quat(R) if R is not None else [0, 0, 0, 1]}
        if extra: d.update(extra)
        parts.append(d)
    for pn, (jt, parent) in PART.items():
        m = LB == L[pn]
        if parent and rball(pn) > 0:
            c = np.array(J[jt], float); r = rball(pn) ; lo = np.maximum(0, np.floor(c - r).astype(int)); hi = np.minimum(np.array(occ.shape), np.ceil(c + r + 1).astype(int))
            g = np.mgrid[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]].astype(float) + 0.5
            ball = ((g[0] - c[0]) ** 2 + (g[1] - c[1]) ** 2 + (g[2] - c[2]) ** 2) < r * r
            sl = (slice(lo[0], hi[0]), slice(lo[1], hi[1]), slice(lo[2], hi[2]))
            m[sl] |= ball & (LB[sl] == L[parent])
        addgrid(m, pn, jt, P[jt], Rb.get(pn))
    meta = {'hero': h, 's': s, 'u': float(RP['hip'][1] / 45.5), 'height': float((np.where(occ.any((0, 2)))[0].max() + 1 - jmin) * s), 'piv': {k: [float(x) for x in v] for k, v in RP.items()},
            'hand': {sd: [float(x) for x in Rb['larm' + sd] @ (P['hand' + sd] - P['wrist' + sd])] for sd in 'RL'}}
    # foot contact points (ankle space, rest)
    meta['foot'] = {}
    for sd in 'RL':
        v = np.argwhere((LB == L['foot' + sd]) | (LB == L['toe' + sd])) + 0.5; v = np.c_[(v[:, 0] - cx) * s, (v[:, 1] - jmin) * s, (v[:, 2] - cz) * s]
        r = (v - P['ankle' + sd]) @ Rb['shin' + sd].T; meta['foot'][sd] = {'heel': [float(r[:, 0].min() + 1.3 * meta['u']), float(r[:, 1].min() - 0.5 * s), 0], 'toe': [float(r[:, 0].max() - 1.3 * meta['u']), float(r[:, 1].min() - 0.5 * s), 0]}
    if (LB == L['guitar']).any():
        fr = np.load(C['guitar']['frame']); V = fr[3:].reshape(3, 3)
        gv = np.argwhere(LB == L['guitar']) + 0.5; gm = np.c_[(gv[:, 0] - cx) * s, (gv[:, 1] - jmin) * s, (gv[:, 2] - cz) * s]
        a1 = unit(V[0]); a3 = unit(V[2]);
        if a3[0] < 0: a3 = -a3
        pr = (gm - gm.mean(0)) @ a1
        if abs(pr.min()) > abs(pr.max()): a1 = -a1     # neck = the long side
        a2 = np.cross(a3, a1); Qc = np.stack([a1, a2, a3], 1)   # canonical -> statue
        gcn = gm.mean(0); prs = (gm - gcn) @ Qc
        # body centre: centroid of the body end (the lower 45% along the neck axis)
        body = prs[:, 0] < np.percentile(prs[:, 0], 45); gc = gcn + Qc @ prs[body].mean(0)
        addgrid(LB == L['guitar'], 'guitar', 'guitar', gc, None)
        u = meta['u']; can = lambda p: (Qc.T @ (np.asarray(p) - gc)) / u
        pc = (gm - gc) @ Qc / u
        neck = pc[(pc[:, 0] > np.percentile(pc[:, 0], 70))]
        fretH = can(P['handL']); pickH = can(P['handR'])
        meta['guitar'] = {'centre': [float(x) for x in gc], 'Qc': Qc.T.ravel().tolist(), 'g47': {
            'face': float(np.percentile(pc[pc[:, 0] < np.percentile(pc[:, 0], 40)][:, 2], 95)), 'neckZ': float(np.median(neck[:, 2])),
            'fret': float(fretH[0]), 'wrap': [float(fretH[2] - np.median(neck[:, 2])) * 0.5, float(fretH[1] - np.median(neck[:, 1]))], 'pick': [float(pickH[0]), float(pickH[1])],
            'over': float(max(2.0, pickH[2] - np.percentile(pc[:, 2], 95))), 'elbow': [-0.55, 0.9, 1.25], 'elbowL': [0.15, -1, -0.55]},
            'extent': [pc.min(0).tolist(), pc.max(0).tolist()], 'statue_hands': {'L': fretH.tolist(), 'R': pickH.tolist()}}
        if C['guitar'].get('slung'):
            SL = C['guitar'].get('slung_at', {})
            jb = int(J['waist'][1] + SL.get('dj', 60)); ch = np.argwhere(np.isin(LB[:, jb - 10:jb + 10], [L['chest'], L['pelvis']]))
            back = (ch[:, 0].min() - cx) * s
            halfT = (pc[:, 2].max() - pc[:, 2].min()) * u / 2
            zoff = (pc[:, 2].max() + pc[:, 2].min()) / 2 * u   # canonical z centre offset of the voxels from gc
            a = SL.get('tilt', 0.45)
            meta['guitar']['slung'] = {'pos': [float(back - halfT - SL.get('gap', 0.4) - zoff), float((jb - jmin) * s + dy), float(SL.get('z', 0.0))],
                                       'x': [0, float(np.cos(a)), float(-np.sin(a))], 'z': [-1, 0, 0]}
    os.makedirs(OUT, exist_ok=True)
    meta['parts'] = parts; meta['bytes'] = len(blob)
    json.dump(meta, open(f'{OUT}/{h}.json', 'w'), indent=0); open(f'{OUT}/{h}.bin', 'wb').write(bytes(blob))
    print(h, 'scale', round(s, 4), 'u', round(meta['u'], 4), 'bytes', len(blob), 'parts', len(parts), 'exposed', sum(p['nex'] for p in parts))
    if 'guitar' in meta: print('g47', meta['guitar']['g47'])
if __name__ == '__main__': main(sys.argv[1])
