# r4/cpu4.py TAG [TAG2 ..] : CPU silhouette probe, no GPU (Astra's raster.so). Body/Eyes of build/M4_base.npz + hair (TAG = out/TAG_hair.npz from gen4; 'M4' = the hair inside M4_base).
# Per view: top = hair-top height vs drawing (mm, + = render taller), nape = lowest hair behind the ear (profiles/back, mm, + = longer), hm = hair-matte IoU, head = whole-head IoU (y<700),
# cov = drawn face(skin) pixels shown as skin in the render (y<700, profile cover proxy). Writes out/TAG_cpu.jpg overlays (red = drawn hair only, blue = render hair only).
import sys, ctypes, cv2, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/hair2'); from lib import *
sys.path.insert(0, W + '/metric'); from refprep import masks
from refmask import hairm
_r = ctypes.CDLL('/home/jade/Documents/vibesong/work/charlie_r1/hair/raster.so').raster
B = np.load(W + '/build/M4_base.npz')
def g2b_(v): return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
BODY = [(g2b_(B[f'{o}/V']), B[f'{o}/tri']) for o in ('Body', 'Eyes') if f'{o}/V' in B]
def hair(T):
    if T == 'M4':
        V = g2b_(B['JadeHair/V']); t = B['JadeHair/tri']; uv = B['JadeHair/loop_uv'][B['JadeHair/tri_loop']]
        ux = uv[..., 0].mean(1); a = np.where((ux >= 2000) & (ux < 3000), uv[..., 1].mean(1), 1.0); return V, t[a > 0.5]
    H = np.load(f'{HD}/out/{T}_hair.npz'); return H['V'], H['T'][H['A'] > 0.5]
def idmap(T, v, res=1024):
    Vh, Th = hair(T); Vs = [b[0] for b in BODY] + [Vh]; Ts = []; cl = []; n = 0
    for i, (V, t) in enumerate(BODY + [(Vh, Th)]):
        Ts.append(t + n); cl.append(np.full(len(t), 3 if i == len(BODY) else 1)); n += len(V)
    Vv = np.concatenate(Vs); Tt = np.ascontiguousarray(np.concatenate(Ts), np.int32); cls = np.concatenate(cl)
    p = np.ascontiguousarray(proj(cam(v), Vv, res), np.float32); dep = np.zeros(res * res, np.float32); ids = np.zeros(res * res, np.int32); ba = np.zeros(2 * res * res, np.float32)
    _r(res, res, len(Tt), *[ctypes.c_void_p(q.ctypes.data) for q in (p, Tt, dep, ids, ba)]); ids = ids.reshape(res, res); return np.where(ids >= 0, cls[np.maximum(ids, 0)], 0)
_ref = {}
def ref(v):
    if v not in _ref:
        a = cv2.imread(f'{R2}/{v}.png'); m = masks(a); _ref[v] = (a, ~m['bg'], hairm(a), m['face'])
    return _ref[v]
def top(m): return np.nonzero(m[:700].any(1))[0].min()
def nape(h, v):
    cols = np.nonzero(h[:650].any(0))[0]
    if 'profile_l' in v: sub = h[:, int(np.percentile(cols, 70)):]
    elif 'profile_r' in v: sub = h[:, :int(np.percentile(cols, 30))]
    else: sub = h
    r = np.nonzero(sub[:820].sum(1) > 3)[0]; return r.max()
VW = {'head_front': 3, 'head_q34_l': 2, 'head_q34_r': 2, 'head_profile_l': 1.5, 'head_profile_r': 1.5, 'head_q34_high': 1, 'head_q34_low': 1, 'head_high_front': 0.5, 'head_back': 0.5}
for T in sys.argv[1:]:
    rows = []; tiles = []; tot = 0
    for v in VALL:
        a, As, Ah, Af = ref(v); im = idmap(T, v); Bs = im > 0; Bh = im == 3; Bk = im == 1; mm = SH[v]['ortho'] * 1000 / 1024; tp = np.zeros_like(As); tp[:700] = True
        iou = lambda x, y: float((x & y & tp).sum() / max(1, ((x | y) & tp).sum()))
        r = dict(top=(top(As) - top(Bs)) * mm, hm=iou(Ah, Bh), head=iou(As, Bs), cov=float((Af & Bk & tp).sum() / max(1, (Af & tp).sum())))
        if 'profile' in v or 'back' in v: r['nape'] = (nape(Bh, v) - nape(Ah, v)) * mm
        rows.append((v, r)); tot += VW[v] * r['hm']
        o = (a.astype(np.float32) * 0.5 + 64).astype(np.uint8); o[Bh & ~Ah] = (255, 128, 0); o[Ah & ~Bh] = (0, 0, 255)
        cv2.putText(o, v[5:], (160, 40), 0, 1.2, (255, 255, 255), 2); tiles.append(cv2.resize(o[0:720, 150:870], (360, 360)))
    print(f'== {T}  wHM {tot / sum(VW.values()):.4f}')
    for v, r in rows: print(f'  {v[5:]:12s} top {r["top"]:+5.0f} ' + (f'nape {r["nape"]:+5.0f} ' if 'nape' in r else ' ' * 11) + f'hm {r["hm"]:.3f} head {r["head"]:.3f} cov {r["cov"]:.3f}')
    cv2.imwrite(f'{HD}/out/{T}_cpu.jpg', np.vstack([np.hstack(tiles[0:5]), np.hstack(tiles[5:9] + [tiles[0] * 0])]), [cv2.IMWRITE_JPEG_QUALITY, 82])
