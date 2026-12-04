"""r4_jawsmooth.py KEYS_IN.npz DUMP_DIR KEYS_OUT.npz [json]: soften the crease Faceit's jaw weights leave on the cheek when the
jaw opens: the delta of every re-hinged jaw key is Laplacian-smoothed on cheek/jaw skin (lips and the mouth bag excluded)."""
import sys, os, json, numpy as np, scipy.sparse as sp
sys.path.insert(0, os.path.dirname(__file__)); from r4_lib import load_dump
a = sys.argv[1:]; C = json.loads(a[3]) if len(a) > 3 else {}
K = dict(np.load(a[0])); h = load_dump(os.path.join(a[1], 'dump_Head.npz')); T = h['Tv']; B = K['Head|Basis']; n = len(B)
J = np.array(json.load(open(C.get('corr', '/home/jade/Documents/vibesong/bakeoff/face_mh/out/jade/fit/corr.json')))['J3'])
rep = json.load(open(C.get('jaw_report', 'out/jade_r4/jaw_v3.json')))['keys']
E = set()
for t in T:
    for i, j in ((0, 1), (1, 2), (2, 0)): E.add((min(t[i], t[j]), max(t[i], t[j])))
E = np.array(sorted(E)); A = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n)).tocsr()
deg = np.asarray(A.sum(1)).ravel()
mc = J[[61, 291]].mean(0); hw = abs(J[291][0] - J[61][0]) / 2 + C.get('lip_margin', 0.004)
lip_y = float(np.nanmean(J[[13, 14]][:, 1]))
lipzone = (np.abs(B[:, 0] - mc[0]) < hw) & (np.abs(B[:, 2] - mc[2]) < C.get('lip_h', 0.009))
inner = B[:, 1] > lip_y + 0.004
sel = ~lipzone & ~inner & (B[:, 2] < mc[2] + C.get('zup', 0.045))
for k in rep:
    d = K[f'Head|{k}'] - B
    for it in range(C.get('it', 8)):
        avg = (A @ d) / np.maximum(deg, 1)[:, None]; d = np.where(sel[:, None], 0.5 * d + 0.5 * avg, d)
    K[f'Head|{k}'] = B + d
np.savez_compressed(a[2], **K); print('JAWSMOOTH keys', len(rep), 'verts', int(sel.sum()))
