import numpy as np, sys
from views import load
from scipy import ndimage as nd
h = sys.argv[1]; woodhex = sys.argv[2].split(',')
occ, rgb, d = load(h); surf = occ & ~nd.binary_erosion(occ)
key = rgb[..., 0].astype(np.int32) * 65536 + rgb[..., 1].astype(np.int32) * 256 + rgb[..., 2]
W = np.isin(key, [int(x, 16) for x in woodhex]) & surf
lab, n = nd.label(W, np.ones((3, 3, 3)))
sz = nd.sum(W, lab, range(1, n + 1)); big = np.argsort(-sz)[:5]
print('components', n, 'largest', sz[big])
P = np.argwhere(np.isin(lab, big[sz[big] > 200] + 1)).astype(float)
c = P.mean(0); U, S, Vt = np.linalg.svd(P - c, full_matrices=False)
print('centre', c.round(1), 'sv', (S / np.sqrt(len(P))).round(1)); print('axes\n', Vt.round(3))
pr = (P - c) @ Vt.T; print('extent', pr.min(0).round(1), pr.max(0).round(1))
np.save(f'gtr_{h}.npy', np.concatenate([c, Vt.ravel()]))
