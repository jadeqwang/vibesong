# cpuz10.py OUT.png VIEW tx ty tz half_m AMIN TAG [TAG...] : r10 CPU zoom coloured BY LAYER TAG (no GPU): every hair face with mean alpha > AMIN, around the Godot-space target (tx, ty, tz), +- half_m metres, 4x supersampled.
# Finds which layer a thin-card artefact belongs to without hide renders. Palette printed on the tile.
import sys, ctypes, cv2, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/hair3'); from lib import *
import cpu8
D = cpu8.D; out, v = sys.argv[1], sys.argv[2]; tg = np.array([float(x) for x in sys.argv[3:6]]); hm = float(sys.argv[6]); amin = float(sys.argv[7]); K = 4; tiles = []
PAL = {1: (70, 70, 70), 2: (120, 60, 60), 3: (40, 40, 40), 4: (150, 90, 30), 5: (60, 100, 60), 6: (30, 30, 110), 7: (0, 0, 255), 8: (0, 220, 0), 9: (255, 0, 255), 10: (0, 160, 160), 11: (255, 255, 0), 12: (0, 255, 255), 13: (255, 120, 0), 14: (90, 0, 90), 15: (0, 90, 160), 16: (0, 200, 255)}
for T in sys.argv[8:]:
    Hh = np.load(f'{H3}/out/{T}_hair.npz'); ht, hfi = cpu8.tris(Hh['F']); fa = np.array([Hh['A'][[i for i in f if i >= 0]].mean() for f in Hh['F']]); k = fa[hfi] > amin; ht = ht[k]; tgs = Hh['TG'][hfi][k]
    Vv = np.concatenate([D['pV'], D['jV'], D['tV'], Hh['V']]); n1, n2, n3 = len(D['pV']), len(D['jV']), len(D['tV']); c_ = cam('head_' + v); S = c_['S']
    g = tg - c_['t']; cx = 512 + g @ c_['r'] / S * 1024; cy = 512 - g @ c_['u'] / S * 1024; hf = hm / S * 1024
    et = (D['bG_ears'][D['pT']] > 0.5).all(1)
    Tt = np.concatenate([D['pT'], D['jT'] + n1, D['tT'] + n1 + n2, ht + n1 + n2 + n3]); cls = np.concatenate([np.where(et, -4, -1), np.full(len(D['jT']) + len(D['tT']), -2), tgs])
    p = proj(c_, Vv, 1024); p[:, 0] = (p[:, 0] - (cx - hf)) * K; p[:, 1] = (p[:, 1] - (cy - hf)) * K; R = int(2 * hf * K)
    p = np.ascontiguousarray(p, np.float32); t = np.ascontiguousarray(Tt, np.int32); dep = np.zeros(R * R, np.float32); ids = np.zeros(R * R, np.int32); ba = np.zeros(2 * R * R, np.float32)
    cpu8._r(R, R, len(t), *[ctypes.c_void_p(q.ctypes.data) for q in (p, t, dep, ids, ba)]); ids = ids.reshape(R, R); c = np.where(ids >= 0, cls[np.maximum(ids, 0)], 0)
    im = np.full((R, R, 3), 205, np.float32); im[c == -1] = (150, 180, 235); im[c == -2] = 245; im[c == -4] = (90, 140, 240)
    for tgk, col in PAL.items(): im[c == tgk] = col
    d = dep.reshape(R, R); gx = cv2.Sobel(d, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(d, cv2.CV_32F, 0, 1, ksize=3); sh = np.clip(1 - 60 * np.hypot(gx, gy), 0.35, 1.0); sh[c == 0] = 1
    im = (im * (0.6 + 0.4 * sh[..., None])).clip(0, 255).astype(np.uint8); im = cv2.resize(im, (R // 2, R // 2), interpolation=cv2.INTER_AREA); cv2.putText(im, T + ' ' + v, (8, 24), 0, 0.7, (0, 255, 255), 2); tiles.append(im)
cv2.imwrite(out, np.hstack(tiles)); print('tags: 1 shell grey, 2 curtain dk-blue, 3 locks black, 4 curtain locks blue, 5 panel green, 6 cap dk-red, 7 sideburn RED, 8 flyaway GREEN, 9 wisps MAGENTA, 11 part cyan-ish, 12 hem fringe yellow, 13 root cards orange-blue, 15 fan')
