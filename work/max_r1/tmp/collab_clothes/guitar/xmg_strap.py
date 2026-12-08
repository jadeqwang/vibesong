# Strap centreline + ribbon mesh for a pose file {pose, place}: horn button -> up the chest -> over the LEFT shoulder -> diagonally
# across the back -> round the right hip -> tail button. Internal points are projected onto the posed shirt (+ offset), so the strap lies
# on the clothes. usage: xmg_strap.py POSE.json OUT.npz [path=centreline.npy (e.g. the physics-settled one)]
import sys, os, json, numpy as np, trimesh
from scipy.interpolate import CubicSpline
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmg_rig import Rig; import xmg_guitar as G, xmg_place as PL
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
W, TH, OFF = 0.050, 0.003, 0.0045           # strap width, thickness, centre offset from the shirt surface
def torso(r, pose):
    Ms = r.mats(pose); Vs = r.skin('MaxShirt', pose, Ms); Vj = r.skin('MaxJeans', pose, Ms)
    return trimesh.Trimesh(np.r_[Vs, Vj], np.r_[r.M['MaxShirt']['F'], r.M['MaxJeans']['F'] + len(Vs)], process=False)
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
    ctrl[2:-2], _ = project(m, ctrl[2:-2])
    for _ in range(3):
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ctrl, axis=0), axis=1))]; cs = CubicSpline(L, ctrl, bc_type='natural')
        X = cs(np.linspace(0, L[-1], n)); X[2:-2], _ = project(m, X[2:-2], only_inside=True)
        for _ in range(10): X[1:-1] = 0.5 * X[1:-1] + 0.25 * (X[:-2] + X[2:])          # smooth, then re-project out of the clothes
        X[2:-2], _ = project(m, X[2:-2], only_inside=True); ctrl = X[::8].copy(); ctrl[-1] = X[-1]
    return X, m
def ribbon(X, m, uv_tile=0.40):
    _, nrm = project(m, X); t = np.gradient(X, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    nrm = nrm - (nrm * t).sum(1, keepdims=True) * t; nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    for _ in range(6): nrm[1:-1] = nrm[1:-1] + 0.5 * (nrm[:-2] + nrm[2:]); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    wv = np.cross(t, nrm); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    corners = [(-1, 1), (1, 1), (1, -1), (-1, -1)]          # (width, normal) signs: outer face, inner face
    V = np.concatenate([X + a * W / 2 * wv + b * TH / 2 * nrm for a, b in corners], 0); n = len(X)
    UV = np.concatenate([np.c_[s / uv_tile, np.full(n, (a + 1) / 2 * 0.25 + (0 if b > 0 else 0.5))] for a, b in corners], 0)
    F = []
    for c in range(4):
        c2 = (c + 1) % 4
        for i in range(n - 1):
            a0, a1, b0, b1 = c * n + i, c * n + i + 1, c2 * n + i, c2 * n + i + 1; F += [(a0, b0, a1), (a1, b0, b1)]
    F = np.array(F); F = F[:, ::-1] if np.dot(np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]), nrm[0]) < 0 and False else F
    mm = trimesh.Trimesh(V, F, process=False); mm.fix_normals()
    return mm.vertices.view(np.ndarray), mm.faces.view(np.ndarray), UV, mm.vertex_normals.view(np.ndarray), s[-1]
if __name__ == '__main__':
    d = json.load(open(sys.argv[1])); r = Rig(os.environ.get('XMG_BUILD', f'{D}/build/xmc70.glb')); T = PL.T_of(d['place'])
    X, m = centreline(r, d['pose'], T)
    kw = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a)
    if 'path' in kw: X = np.load(kw['path'])
    V, F, UV, N, L = ribbon(X, m)
    np.savez(sys.argv[2], X=X, V=V, F=F, UV=UV, N=N, length=L)
    print('STRAP', sys.argv[2], 'length m', round(float(L), 3), 'verts', len(V))
