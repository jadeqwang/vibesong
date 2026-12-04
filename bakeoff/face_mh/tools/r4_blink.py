"""r4_blink.py KEYS_IN.npz DUMP_DIR KEYS_OUT.npz [json]: Faceit's eyeBlink keys stop short (iris visible under the lid) and
fold at the outer corner. Scale the blink delta (default 1.15) and smooth the delta field over the mesh (graph Laplacian,
only verts that move) so the closing lid has no notch. Applies to eyeBlinkLeft/Right and eyeSquint? no: blink keys only."""
import sys, os, json, numpy as np, scipy.sparse as sp
sys.path.insert(0, os.path.dirname(__file__)); from r4_lib import load_dump
a = sys.argv[1:]; C = json.loads(a[3]) if len(a) > 3 else {}
K = dict(np.load(a[0])); h = load_dump(os.path.join(a[1], 'dump_Head.npz')); T = h['Tv']; B = K['Head|Basis']; n = len(B)
E = set()
for t in T:
    for i, j in ((0, 1), (1, 2), (2, 0)): E.add((min(t[i], t[j]), max(t[i], t[j])))
E = np.array(sorted(E)); A = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n)).tocsr()
deg = np.asarray(A.sum(1)).ravel()
for k in C.get('keys', ['eyeBlinkLeft', 'eyeBlinkRight']):
    d = (K[f'Head|{k}'] - B) * C.get('scale', 1.15); mv = np.linalg.norm(d, axis=1) > 1e-5
    mv = (A @ mv.astype(float)) > 0
    for it in range(C.get('it', 4)):
        avg = (A @ d) / np.maximum(deg, 1)[:, None]; d = np.where(mv[:, None], (1 - C.get('alpha', 0.5)) * d + C.get('alpha', 0.5) * avg, d)
    K[f'Head|{k}'] = B + d
np.savez_compressed(a[2], **K); print('BLINK', C)
