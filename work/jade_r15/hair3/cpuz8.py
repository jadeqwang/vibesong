# cpuz8.py OUT.png VIEW cx cy half TAG [TAG...] : CPU zoom (id colours; ear = orange, skin = peach, cloth = white, hair = dark with depth shading) around pixel (cx, cy) of the 1024 view, +-half px, 3x supersampled
import sys, ctypes, cv2, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/hair3'); from lib import *
import cpu8
D = cpu8.D; out, v, cx, cy, hf = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]); K = 3; tiles = []
for T in sys.argv[6:]:
    Hh = np.load(f'{H3}/out/{T}_hair.npz'); ht, hfi = cpu8.tris(Hh['F']); fa = np.array([Hh['A'][[i for i in f if i >= 0]].mean() for f in Hh['F']]); k = fa[hfi] > 0.5; ht = ht[k]
    Vv = np.concatenate([D['pV'], D['jV'], D['tV'], Hh['V']]); n1, n2, n3 = len(D['pV']), len(D['jV']), len(D['tV'])
    et = (D['bG_ears'][D['pT']] > 0.5).all(1)
    Tt = np.concatenate([D['pT'], D['jT'] + n1, D['tT'] + n1 + n2, ht + n1 + n2 + n3]); cls = np.concatenate([np.where(et, 4, 1), np.full(len(D['jT']) + len(D['tT']), 2), np.full(len(ht), 3)])
    p = proj(cam('head_' + v), Vv, 1024); p[:, 0] = (p[:, 0] - (cx - hf)) * K; p[:, 1] = (p[:, 1] - (cy - hf)) * K; R = int(2 * hf * K)
    p = np.ascontiguousarray(p, np.float32); t = np.ascontiguousarray(Tt, np.int32); dep = np.zeros(R * R, np.float32); ids = np.zeros(R * R, np.int32); ba = np.zeros(2 * R * R, np.float32)
    cpu8._r(R, R, len(t), *[ctypes.c_void_p(q.ctypes.data) for q in (p, t, dep, ids, ba)]); ids = ids.reshape(R, R); c = np.where(ids >= 0, cls[np.maximum(ids, 0)], 0)
    im = np.array([[205, 205, 205], [150, 180, 235], [245, 245, 245], [40, 36, 36], [90, 140, 240]], np.float32)[c]
    d = dep.reshape(R, R); gx = cv2.Sobel(d, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(d, cv2.CV_32F, 0, 1, ksize=3); sh = np.clip(1 - 60 * np.hypot(gx, gy), 0.35, 1.0); sh[c == 0] = 1   # cheap slope shading so layers read
    im = (im * (0.55 + 0.45 * sh[..., None]) + (c == 3)[..., None] * 60 * (1 - sh[..., None])).clip(0, 255).astype(np.uint8); cv2.putText(im, T, (8, 28), 0, 0.8, (0, 255, 255), 2); tiles.append(im)
cv2.imwrite(out, np.hstack(tiles))
