# Strap centreline + ribbon mesh for a pose file {pose, place}: horn button -> up the chest -> over the LEFT shoulder -> diagonally
# across the back -> round the right hip -> tail button. Internal points are projected onto the posed shirt (+ offset), so the strap lies
# on the clothes. usage: xmg_strap.py POSE.json OUT.npz [path=centreline.npy (e.g. the physics-settled one)]
import sys, os, json, numpy as np, trimesh
from scipy.interpolate import CubicSpline
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmg_rig import Rig; import xmg_guitar as G, xmg_place as PL
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
W_TAB = 0.034; BUCKLE = {}     # xmgf: filled by ribbon(): slide-buckle mesh (V, F, N) at ~9.3 cm from the horn button
W, TH, OFF = 0.050, 0.0015, 0.0025          # xmg4: flat webbing 50 x 1.5 mm; centre 2.5 mm off the shirt (1.75 mm gap under it)
def torso(r, pose):
    # round 3: sleeve faces (ForeArm/Hand-dominated) are left out - with the arms hanging at the ribs the strap path used to detour over them
    Ms = r.mats(pose); Vs = r.skin('MaxShirt', pose, Ms); Vj = r.skin('MaxJeans', pose, Ms)
    m = r.M['MaxShirt']; dom = np.array(r.names)[m['J'][np.arange(len(m['J'])), np.argmax(m['W'], 1)]]
    arm = np.array([('ForeArm' in b or 'Hand' in b) for b in dom]); Fs = m['F'][~arm[m['F']].any(1)]
    return trimesh.Trimesh(np.r_[Vs, Vj], np.r_[Fs, r.M['MaxJeans']['F'] + len(Vs)], process=False)
def project(m, X, off=OFF, only_inside=False):
    cp, d, t = trimesh.proximity.closest_point(m, X)
    bc = trimesh.triangles.points_to_barycentric(m.triangles[t], cp); vn = (m.vertex_normals[m.faces[t]] * bc[:, :, None]).sum(1)
    vn /= np.linalg.norm(vn, axis=1, keepdims=True); s = ((X - cp) * vn).sum(1)
    Y = cp + vn * off
    if only_inside: Y = np.where((s < off)[:, None], Y, X)
    return Y, vn
def centreline(r, pose, T, n=160):
    hb, tb = PL.apply(T, G.FEAT['btn_horn'][None])[0], PL.apply(T, G.FEAT['btn_tail'][None])[0]
    m = torso(r, pose)
    ctrl = np.array([hb, hb + [0.0, 0.07, 0.0], [0.115, 1.24, 0.08], [0.105, 1.335, -0.02], [0.06, 1.24, -0.12], [-0.05, 1.07, -0.13],
                     [-0.15, 0.95, -0.09], [-0.19, 0.90, 0.0], tb])
    ctrl[-3:-1] += (tb - [-0.256, 0.772, 0.058]) * [1, 1, 0]           # back points follow the tail button (designed at xmg1's tail position)
    ctrl[2:-2], _ = project(m, ctrl[2:-2])
    for _ in range(3):
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ctrl, axis=0), axis=1))]; cs = CubicSpline(L, ctrl, bc_type='natural')
        X = cs(np.linspace(0, L[-1], n)); X[2:-2], _ = project(m, X[2:-2], only_inside=True)
        for _ in range(10): X[1:-1] = 0.5 * X[1:-1] + 0.25 * (X[:-2] + X[2:])          # smooth, then re-project out of the clothes
        X[2:-2], _ = project(m, X[2:-2], only_inside=True); ctrl = X[::8].copy(); ctrl[-1] = X[-1]
    # lie ON the clothes over the shoulder/back (no floating over hollows): points within 4 cm are pulled onto the offset with a smooth
    # weight (1 at contact, 0 at 4 cm) and the curve is re-smoothed each pass, so the strap meets the shoulder without kinks
    for _ in range(12):
        cp, dd, _t = trimesh.proximity.closest_point(m, X); w = np.clip(1 - dd / 0.04, 0, 1) ** 2; w[:3] = w[-3:] = 0
        Y, _ = project(m, X); X = X + w[:, None] * (Y - X)
        for _ in range(3): X[2:-2] = 0.5 * X[2:-2] + 0.25 * (X[1:-3] + X[3:-1])
        X[2:-2], _ = project(m, X[2:-2], only_inside=True)
    return X, m
def ribbon(X, m, uv_tile=0.40):
    _, nrm = project(m, X); t = np.gradient(X, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    nrm = nrm - (nrm * t).sum(1, keepdims=True) * t; nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    for _ in range(6): nrm[1:-1] = nrm[1:-1] + 0.5 * (nrm[:-2] + nrm[2:]); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    wv = np.cross(t, nrm)
    def sdist(P):
        cp, dd, tt = trimesh.proximity.closest_point(m, P); sg = np.sign(((P - cp) * m.face_normals[tt]).sum(1)); sg[dd > 0.01] = 1; return sg * dd
    X = X.copy()
    CLR = 0.003     # inner-face clearance: the renderer's shirt pokes through at the shoulder crest at 1 mm (render vs CPU LBS + collar thickness)
    from scipy.ndimage import gaussian_filter1d
    # xmgf: end tabs - the last 7.5 cm at each button narrows to a 34 mm tab (as drawn: webbing -> slide buckle -> leather end tab)
    s0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; de = np.minimum(s0, s0[-1] - s0)
    Wv = (W_TAB + (W - W_TAB) * np.clip((de - 0.075) / 0.012, 0, 1))[:, None]
    X0 = X.copy(); Lf = np.zeros(len(X)); Sf = np.zeros(len(X))
    for _ in range(16):       # a flat 50 mm strap over a concave patch digs its edges in: lift each section until its inner face clears CLR, and
        # slide it sideways off a wall it touches with one edge only (e.g. the collar stand). Offsets are smoothed along the strap (no zig-zag edges).
        X = X0 + Lf[:, None] * nrm + Sf[:, None] * wv
        lo = {a: sdist(X + a * Wv / 2 * wv - TH / 2 * nrm) for a in (-1, -0.5, 0, 0.5, 1)}
        up = {a: sdist(X + a * Wv / 2 * wv + TH / 2 * nrm) for a in (-1, 1)}     # outer-face edges too (a thin collar shell flips the sign test)
        mid = np.minimum.reduce([lo[-0.5], lo[0], lo[0.5]])
        dl = np.clip(CLR - np.minimum(lo[-1], up[-1]), 0, None); dr = np.clip(CLR - np.minimum(lo[1], up[1]), 0, None)
        lift = np.clip(CLR - mid, 0, None) + 0.3 * np.minimum(dl, dr); side = 0.7 * (dl - dr)
        for v in (lift, side): v[:3] = v[-3:] = 0
        Lf = gaussian_filter1d(Lf + lift * 1.5, 3, mode='nearest'); Sf = gaussian_filter1d(Sf + side * 1.5, 4, mode='nearest')
        Lf[:3] = Lf[-3:] = 0; Sf[:3] = Sf[-3:] = 0
    X = X0 + Lf[:, None] * nrm + Sf[:, None] * wv
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    kb = int(np.argmin(np.abs(s - 0.093))); c = X[kb] + nrm[kb] * (TH / 2 + 0.0016); BV, BF, BN = [], [], []
    def box(ct, hx, hy, hz):           # axes: x = wv (across), y = t (along), z = nrm
        A = np.stack([wv[kb], t[kb], nrm[kb]], 1); h3 = (hx, hy, hz)
        for ax_ in range(3):
            for sg in (-1, 1):
                u_, v_ = [(1, 2), (2, 0), (0, 1)][ax_]; q = []
                for du, dv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = np.zeros(3); p[ax_] = sg * h3[ax_]; p[u_] = du * h3[u_]; p[v_] = dv * h3[v_]; q.append(ct + A @ p)
                k = sum(len(v) for v in BV); BV.append(np.array(q)); BN.append(np.tile(A[:, ax_] * sg, (4, 1))); BF.append(np.array([[k, k + 1, k + 2], [k, k + 2, k + 3]] if sg > 0 else [[k, k + 2, k + 1], [k, k + 3, k + 2]]))
    for dy in (-0.009, 0.0, 0.009): box(c + t[kb] * dy, 0.029, 0.0016, 0.0014)       # three cross bars
    for dx in (-0.0275, 0.0275): box(c + wv[kb] * dx, 0.0016, 0.0106, 0.0014)       # side bars
    BUCKLE.update(V=np.concatenate(BV), F=np.concatenate(BF), N=np.concatenate(BN))
    n = len(X); Vs, Ns, UVs, Fs = [], [], [], []
    # four flat faces (outer, edge, inner, edge), each with its own verts -> crisp flat shading, no rounded 'bulge'
    faces = [((-1, 1), (1, 1), nrm, 0.0), ((1, 1), (1, -1), wv, None), ((1, -1), (-1, -1), -nrm, 0.5), ((-1, -1), (-1, 1), -wv, None)]
    for (a0, b0), (a1, b1), nn, v0 in faces:
        k = sum(len(v) for v in Vs)
        P0 = X + a0 * Wv / 2 * wv + b0 * TH / 2 * nrm; P1 = X + a1 * Wv / 2 * wv + b1 * TH / 2 * nrm
        Vs += [P0, P1]; Ns += [nn, nn]
        vv = (0.0, 0.25) if v0 is None else (v0, v0 + 0.25)
        UVs += [np.c_[s / uv_tile, np.full(n, vv[0])], np.c_[s / uv_tile, np.full(n, vv[1])]]
        i = np.arange(n - 1); A, B, C, Dd = k + i, k + i + 1, k + n + i, k + n + i + 1
        Fq = np.r_[np.c_[A, C, B], np.c_[B, C, Dd]]
        t0 = Fq[0]; Vc = np.concatenate(Vs)
        if np.dot(np.cross(Vc[t0[1]] - Vc[t0[0]], Vc[t0[2]] - Vc[t0[0]]), nn[0]) < 0: Fq = Fq[:, ::-1]
        Fs.append(Fq)
    return np.concatenate(Vs), np.concatenate(Fs), np.concatenate(UVs), np.concatenate(Ns), s[-1]
if __name__ == '__main__':
    d = json.load(open(sys.argv[1])); r = Rig(os.environ.get('XMG_BUILD', f'{D}/build/xmc70.glb')); T = PL.T_of(d['place'])
    X, m = centreline(r, d['pose'], T)
    kw = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a)
    if 'path' in kw: X = np.load(kw['path'])
    V, F, UV, N, L = ribbon(X, m)
    np.savez(sys.argv[2], X=X, V=V, F=F, UV=UV, N=N, length=L, BV=BUCKLE['V'], BF=BUCKLE['F'], BN=BUCKLE['N'])
    print('STRAP', sys.argv[2], 'length m', round(float(L), 3), 'verts', len(V))
