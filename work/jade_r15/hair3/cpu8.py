# cpu8.py TAG [TAG2 ...] : r8 CPU probe, no GPU (rasteriser = Astra's work/charlie_r1/hair/raster.cpp). Rasterises skin + clothes (BASENPZ) and the hair of out/TAG_hair.npz (faces with mean alpha > .5)
# in the 7 solved cameras, then the same skin|hair edge comparison against the drawings as probe8.py (render = id map). Writes out/TAG_cpu_<view>.png (id colours) and prints the per-view / weighted score.
import sys, ctypes, cv2, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/hair3'); from lib import *
sys.path.insert(0, W + '/metric'); from refprep import masks
_r = ctypes.CDLL(H3 + '/raster.so').raster
D = np.load(os.environ['BASENPZ']); WV = {'head_front': 3, 'head_q34_l': 2, 'head_q34_r': 2, 'head_q34_high': 2, 'head_q34_low': 2, 'head_profile_l': .85, 'head_profile_r': .85}
def tris(F):
    q = F[:, 3] >= 0 if F.shape[1] == 4 else np.zeros(len(F), bool); return np.concatenate([F[:, :3], F[q][:, [0, 2, 3]]]), np.concatenate([np.arange(len(F)), np.nonzero(q)[0]])
def idmap(T, v, res=1024):
    Hh = np.load(f'{H3}/out/{T}_hair.npz'); ht, hf = tris(Hh['F']); fa = np.array([Hh['A'][[i for i in f if i >= 0]].mean() for f in Hh['F']]); k = fa[hf] > 0.5; ht = ht[k]
    Vv = np.concatenate([D['pV'], D['jV'], D['tV'], Hh['V']]); n1, n2, n3 = len(D['pV']), len(D['jV']), len(D['tV'])
    Tt = np.concatenate([D['pT'], D['jT'] + n1, D['tT'] + n1 + n2, ht + n1 + n2 + n3]); cls = np.concatenate([np.full(len(D['pT']), 1), np.full(len(D['jT']) + len(D['tT']), 2), np.full(len(ht), 3)])
    p = np.ascontiguousarray(proj(cam(v), Vv, res), np.float32); t = np.ascontiguousarray(Tt, np.int32); dep = np.zeros(res * res, np.float32); ids = np.zeros(res * res, np.int32); ba = np.zeros(2 * res * res, np.float32)
    _r(res, res, len(t), *[ctypes.c_void_p(q.ctypes.data) for q in (p, t, dep, ids, ba)]); ids = ids.reshape(res, res); return np.where(ids >= 0, cls[np.maximum(ids, 0)], 0)
def edges_m(f):
    Hh, Wd = f.shape; L = np.full(Hh, -1); R = np.full(Hh, -1)
    for y in range(Hh):
        xs = np.flatnonzero(f[y])
        if len(xs) > 20: L[y] = xs[0]; R[y] = xs[-1]
    return L, R
_ref = {}
def ref(v):
    if v not in _ref:
        a = cv2.imread(f'{R2}/{v}.png'); _ref[v] = (edges_m(masks(a)['face']), cv2.cvtColor(a, cv2.COLOR_BGR2HSV)[..., 2] < 100)
    return _ref[v]
def run(T, save=True):
    res = {}
    for v in V7:
        im = idmap(T, v); sk = (im == 1).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(sk, connectivity=8); f = np.zeros_like(sk)
        if n > 1:
            for j in range(1, n):
                if st[j, 4] > 400 and st[j, 1] < 560: f |= (lab == j).astype(np.uint8)   # face / ears (not hands)
        f = cv2.morphologyEx(f, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        (La, Ra), dark = ref(v); Lb, Rb = edges_m(f.astype(bool)); c = cam(v); mm = c['S'] / 1024 * 1000; out = {}
        for side, (A_, B_, sg) in (('L', (La, Lb, -1)), ('R', (Ra, Rb, 1))):
            rows = {}
            for y in range(150, 620):
                if A_[y] < 0 or B_[y] < 0: continue
                if dark[y, np.clip(A_[y] + sg * np.arange(3, 9), 0, 1023)].mean() < 0.6: continue
                rows.setdefault(round(float(c['t'][1] + (512 - y) * c['S'] / 1024), 2), []).append(sg * (B_[y] - A_[y]) * mm)
            out[side] = {k: round(float(np.mean(x)), 1) for k, x in sorted(rows.items(), reverse=True) if len(x) > 8}
        res[v] = out
        if save: cv2.imwrite(f'{H3}/out/{T}_cpu_{v[5:]}.png', np.array([[205, 205, 205], [150, 180, 235], [245, 245, 245], [30, 28, 28]], np.uint8)[im])
    pv = {v: float(np.mean([abs(x) for s in res[v].values() for x in s.values()] or [0])) for v in res}
    print('CPU8', T, ' '.join(f'{v[5:]} {x:.1f}' for v, x in pv.items()), '| weighted %.2f | front+3/4 %.2f' % (sum(WV[v] * pv[v] for v in pv) / sum(WV.values()), np.mean([pv[v] for v in pv if 'profile' not in v])))
    return res
if __name__ == '__main__':
    for T in sys.argv[1:]:
        r = run(T)
        if os.environ.get('V'):
            for v in V7: print(' ', v[5:], ' '.join(f'{s}:' + ','.join(f'{k:.2f}:{x:+.0f}' for k, x in r[v][s].items()) for s in 'LR'))
