"""Sleeve-vs-arm penetration probe (xcc_mb*). For tee verts on the sleeves (rest |x|>XMIN), signed distance to the posed Body
(CharlieBody) surface along the body normal, rest pose vs a shot pose. usage: sleevepen.py GLB [SHOTS.json shotname] [XMIN=0.16]"""
import sys, json, numpy as np
sys.path.insert(0, '.')
import glbpose as g
from scipy.spatial import cKDTree
glb = sys.argv[1]; shots = sys.argv[2] if len(sys.argv) > 2 else 'male/shots_jc_mbb20.json'
sn = sys.argv[3] if len(sys.argv) > 3 else 'xcc_close_front'; XMIN = float(sys.argv[4]) if len(sys.argv) > 4 else 0.16
D = g.load(glb); pose = [x for x in json.load(open(shots)) if x['name'] == sn][0]['pose']


def gather(R, name):
    Vs, Fs, o = [], [], 0
    for n, m, V, F in R:
        if n != name: continue
        if Vs and len(V) == len(Vs[0]) and np.allclose(V, Vs[0]): Fs.append(F); continue   # shared buffer
        Vs.append(V); Fs.append(F + o); o += len(V)
    return np.vstack(Vs), np.vstack(Fs)


def vn(V, F):
    n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    return N/(np.linalg.norm(N, axis=1, keepdims=True)+1e-12)


R0 = g.posed(D, {}); TV0, TF = gather(R0, 'suit04_tee')
import os
sl = (np.abs(TV0[:, 0]) > XMIN) & (TV0[:, 1] > 1.0)
if os.environ.get('PEN_REGION') == 'shoulder': sl = (np.abs(TV0[:, 0]) < 0.15) & (TV0[:, 1] > 1.30)
for lab, pz in (('rest', {}), (sn, pose)):
    R = g.posed(D, pz); BV, BF = gather(R, 'CharlieBody'); TV, _ = gather(R, 'suit04_tee')
    used = np.unique(BF); BN = vn(BV, BF); t = cKDTree(BV[used])
    d, i = t.query(TV[sl]); i = used[i]; sd = np.einsum('ij,ij->i', TV[sl]-BV[i], BN[i])
    inside = sd < 0.0
    print(lab, 'sleeve verts', int(sl.sum()), 'inside arm', int(inside.sum()), 'min sd mm %.1f' % (sd.min()*1000),
          'p5 %.1f' % (np.percentile(sd, 5)*1000))
    if inside.sum():
        P = TV[sl][inside]; print('   inside at y %.3f..%.3f z %.3f..%.3f |x| %.3f..%.3f' % (P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max(), np.abs(P[:, 0]).min(), np.abs(P[:, 0]).max()))
