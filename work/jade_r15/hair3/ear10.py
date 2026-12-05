# ear10.py TAG [TAG..] : r10 ear check, CPU only. (1) visible ear fraction per view = ear pixels seen with the hair / without any hair (hair faces with mean alpha > .3; CPU rasteriser), (2) distance from hair verts with alpha > .5 (cap tag 6 excluded: it lies on the scalp) to the ear surface (sampled), mm: min and count < 3 mm.
import sys, ctypes, cv2, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/hair3'); from lib import *
import cpu8; from scipy.spatial import cKDTree
D = cpu8.D; et = (D['bG_ears'][D['pT']] > 0.5).all(1); E = np.load(os.environ['EARNPZ']); EV = E['V']
tr = np.concatenate([E['P'], E['Q'][:, :3], E['Q'][:, [0, 2, 3]]]) if E['Q'].shape[1] == 4 else E['P']; tr = tr[(tr.max(1) > 0)]
r = np.random.default_rng(0); pts = []
for _ in range(6):
    w = r.dirichlet([1, 1, 1], len(tr)); pts.append((EV[tr] * w[:, :, None]).sum(1))
KT = cKDTree(np.concatenate(pts + [EV[np.unique(tr)]]))
def vis(Hh, v, hair):
    ht, hfi = cpu8.tris(Hh['F']); fa = np.array([Hh['A'][[i for i in f if i >= 0]].mean() for f in Hh['F']]); ht = ht[fa[hfi] > 0.3] if hair else ht[:0]
    Vv = np.concatenate([D['pV'], D['jV'], D['tV'], Hh['V']]); n1, n2, n3 = len(D['pV']), len(D['jV']), len(D['tV'])
    Tt = np.concatenate([D['pT'], D['jT'] + n1, D['tT'] + n1 + n2, ht + n1 + n2 + n3]); cls = np.concatenate([np.where(et, 4, 1), np.full(len(D['jT']) + len(D['tT']), 2), np.full(len(ht), 3)])
    R = 2048; p = np.ascontiguousarray(proj(cam('head_' + v), Vv, R), np.float32); t = np.ascontiguousarray(Tt, np.int32); dep = np.zeros(R * R, np.float32); ids = np.zeros(R * R, np.int32); ba = np.zeros(2 * R * R, np.float32)
    cpu8._r(R, R, len(t), *[ctypes.c_void_p(q.ctypes.data) for q in (p, t, dep, ids, ba)]); return int((np.where(ids >= 0, cls[np.maximum(ids, 0)], 0) == 4).sum())
for T in sys.argv[1:]:
    Hh = np.load(f'{H3}/out/{T}_hair.npz'); o = []
    for v in ['profile_l', 'profile_r', 'q34_l', 'q34_r', 'front']: o.append('%s %.3f' % (v, vis(Hh, v, True) / max(vis(Hh, v, False), 1)))
    vt = np.zeros(len(Hh['V']), int)
    for k in range(Hh['F'].shape[1]): m = Hh['F'][:, k] >= 0; vt[Hh['F'][m, k]] = Hh['TG'][m]
    s = (Hh['A'] > 0.5) & (vt != 6) & (Hh['V'][:, 2] > 1.40) & (Hh['V'][:, 2] < 1.50); d = KT.query(Hh['V'][s])[0] * 1000
    print('EAR10', T, 'visible', ' '.join(o), '| solid hair to ear mm: min %.1f, n<3mm %d, n<5mm %d' % (d.min(), (d < 3).sum(), (d < 5).sum()))
