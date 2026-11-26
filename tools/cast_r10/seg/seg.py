# r10 cast: segment a fused voxel statue into rig parts (engine axes: i = x fwd, j = y up, k = z hero right)
import numpy as np, json, sys
from scipy import ndimage as nd
from views import load
from guitar import guitar_mask, hexset, keyof, skinlike
NAMES = ['none', 'head', 'pelvis', 'chest', 'uarmR', 'larmR', 'handR', 'uarmL', 'larmL', 'handL', 'thighR', 'shinR', 'footR', 'toeR', 'thighL', 'shinL', 'footL', 'toeL', 'guitar']
L = {n: i for i, n in enumerate(NAMES)}
def segdist(P, a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
def segment(h, J, C):
    occ, rgb, d = load(h); G = np.zeros_like(occ)
    surf0 = occ & ~nd.binary_erosion(occ)
    if C.get('guitar'):
        fr = np.load(C['guitar']['frame']); wood = hexset(C['guitar']['wood'])
        G = guitar_mask(occ, rgb, fr, wood, **C['guitar'].get('opts', {}))
        for o2 in C['guitar'].get('more', []): G |= guitar_mask(occ, rgb, fr, wood, **o2)
        _, ind0 = nd.distance_transform_edt(~surf0, return_indices=True); skn = (skinlike(rgb) & surf0)[tuple(ind0)]
        a1 = np.zeros(occ.shape, np.float32); gi = np.argwhere(G); a1[tuple(gi.T)] = (gi - fr[:3]) @ fr[3:6]
        G &= ~(skn & (a1 < C['guitar'].get('skin_a1max', 1e9)))   # fingers lying on the guitar BODY stay with the hands (the neck stays whole through the fretting fist)
        key = keyof(rgb); woodm = np.isin(key, wood)
        for _ in range(5): G |= nd.binary_dilation(G) & occ & woodm & ~skinlike(rgb)   # wood-coloured bits (incl. inside the hands) next to it     # stray wood-coloured surface bits next to it
        body = occ & ~G; lab, n = nd.label(body); s = nd.sum(body, lab, range(1, n + 1)); keep = lab == (np.argmax(s) + 1)
        small = body & ~keep; G |= small & nd.binary_dilation(G, iterations=3); occ = occ & (keep | G)
    body = occ & ~G
    P = np.argwhere(body).astype(float) + 0.5
    jn = J['neck'][1]; jh = J['hip'][1]
    INF = 1e9; D = np.full((len(P), len(NAMES)), INF, np.float32)
    # torso: anisotropic capsule (hip -> neck)
    hp = np.array(J['hip'], float); nk = np.array(J['neck'], float)
    ri, rk = C['torso_r']
    t = np.clip((P[:, 1] - hp[1]) / (nk[1] - hp[1]), 0, 1); ax = hp + t[:, None] * (nk - hp)
    dj = np.maximum(0, hp[1] - P[:, 1]) + np.maximum(0, P[:, 1] - nk[1])
    dt = np.sqrt(((P[:, 0] - ax[:, 0]) / ri) ** 2 + ((P[:, 2] - ax[:, 2]) / rk) ** 2 + (dj / rk) ** 2)
    D[:, L['chest']] = np.where(P[:, 1] > jh - C.get('pelvis_below', 30), dt, INF)
    hd = segdist(P, nk, nk + [0, C['head_len'], 0]) / C['r_head']; D[:, L['head']] = np.where(P[:, 1] >= jn, hd, INF)
    D[:, L['chest']] = np.where(P[:, 1] >= jn + 2, INF, D[:, L['chest']]) if C.get('neck_cut', True) else D[:, L['chest']]
    for sd in 'RL':
        sh, el, wr, hc = [np.array(J[k + sd], float) for k in ['shoulder', 'elbow', 'wrist', 'hand']]
        tip = wr + (hc - wr) * C.get('hand_ext', 1.8)
        D[:, L['uarm' + sd]] = segdist(P, sh, el) / C['r_ua']; D[:, L['larm' + sd]] = segdist(P, el, wr) / C['r_la']; D[:, L['hand' + sd]] = segdist(P, wr, tip) / C['r_hand']
        hj, kn, an, to = [np.array(J[k + sd], float) for k in ['hip', 'knee', 'ankle', 'toe']]
        legok = P[:, 1] < jh - C.get('leg_top', 4)
        D[:, L['thigh' + sd]] = np.where(legok, segdist(P, hj, kn) / C['r_thigh'], INF); D[:, L['shin' + sd]] = np.where(legok, segdist(P, kn, an) / C['r_shin'], INF)
        D[:, L['foot' + sd]] = np.where(legok, segdist(P, an, to) / C['r_foot'], INF)
    # hands are skin: a voxel whose nearest ORIGINAL surface colour is not skin cannot be a hand (pants / pockets / guitar bits)
    sk = skinlike(rgb) & surf0
    _, ind = nd.distance_transform_edt(~surf0, return_indices=True)
    pi = (P - 0.5).astype(int); ns = ind[:, pi[:, 0], pi[:, 1], pi[:, 2]]; nskin = sk[ns[0], ns[1], ns[2]]
    for sd in 'RL':
        D[~nskin, L['hand' + sd]] = INF
    lab = np.argmin(D, 1)
    # fingertips that ended on the hips / thighs (hands hanging at the pockets) -> back to the nearest hand
    for sd in 'RL':
        hc = np.array(J['hand' + sd], float); near = (np.linalg.norm(P - hc, axis=1) < C.get('hand_grab', 22)) & nskin & np.isin(lab, [L['pelvis'], L['thighR'], L['thighL'], L['chest']])
        lab[near] = L['hand' + sd]
    LB = np.zeros(occ.shape, np.int16); idx = tuple((P - 0.5).astype(int).T); LB[idx] = lab
    LB[G] = L['guitar']
    # connectivity: per label keep the component holding most voxels; orphans -> nearest kept label
    for li in range(1, len(NAMES) - 1):
        m = LB == li
        if not m.any(): continue
        cl, n = nd.label(m)
        if n > 1: s = nd.sum(m, cl, range(1, n + 1)); LB[m & (cl != np.argmax(s) + 1)] = -1
    orphan = LB == -1
    if orphan.any():
        _, ind = nd.distance_transform_edt((LB <= 0), return_indices=True); near = LB[tuple(ind)]; LB[orphan] = near[orphan]
    # torso -> pelvis / chest at the waist
    w = J['waist'][1]; ch = LB == L['chest']; LB[ch & (np.arange(occ.shape[1])[None, :, None] < w)] = L['pelvis']
    # foot / toe from the shin + foot labels: below the ankle top -> foot, forward of the ball -> toe
    for sd in 'RL':
        lg = (LB == L['shin' + sd]) | (LB == L['foot' + sd]); jj = np.arange(occ.shape[1])[None, :, None]; ii = np.arange(occ.shape[0])[:, None, None]
        an = J['ankle' + sd]; to = J['toe' + sd]
        LB[lg] = L['shin' + sd]; ft = lg & (jj < an[1] + C.get('ankle_top', 6)); LB[ft] = L['foot' + sd]; LB[ft & (ii > to[0] - C.get('ball_back', 8))] = L['toe' + sd]
    return occ, rgb, LB, G, surf0
if __name__ == '__main__':
    h = sys.argv[1]; J = json.load(open(f'joints_{h}.json')); C = json.load(open(f'cfg_{h}.json'))
    occ, rgb, LB, G, surf0 = segment(h, J, C)
    np.save(f'LB_{h}.npy', LB)
    from showlab import sheet
    sheet(LB, occ, rgb, f'seg_{h}.png', 0.6)
    print({n: int((LB == i).sum()) for i, n in enumerate(NAMES) if i})
