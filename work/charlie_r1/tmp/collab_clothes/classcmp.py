"""Garment fit metric (xcc): per-class IoU between a debug-colour render (tee red, jeans green, boots blue) at the solved body cameras
and the drawing's classes (seg_body_turn: 2 shirt, 3 jeans, 4 boots). usage: classcmp.py CAMJSON RENDERDIR [OUT.jpg]"""
import sys, json, numpy as np, cv2
cam = json.load(open(sys.argv[1])); rd = sys.argv[2]
seg = np.load('seg_body_turn.npz')['cls']
res = {}; viz = []
for r in cam:
    x0, x1 = r['crop']; R = cv2.imread(f"{rd}/{r['shot']['name']}.png")[:, :, ::-1].astype(int)
    S = seg[:, x0:x1]
    rr, gg, bb = R[..., 0], R[..., 1], R[..., 2]
    m = {2: (rr > 90) & (rr > 2*gg) & (rr > 2*bb), 3: (gg > 90) & (gg > 1.6*rr) & (gg > 1.6*bb), 4: (bb > 90) & (bb > 1.6*rr) & (bb > 1.6*gg)}
    out = {}
    for c, nm in ((2, 'tee'), (3, 'jeans'), (4, 'boots')):
        a, d = m[c], S == c
        out[nm] = round(float((a & d).sum()/max((a | d).sum(), 1)), 3)
    res[r['panel']] = out
    v = np.zeros(S.shape+(3,), np.uint8)
    for c, col in ((2, (0, 0, 255)), (3, (0, 255, 0)), (4, (255, 0, 0))):
        v[(S == c) & ~m[c]] = np.array(col)//2; v[m[c] & ~(S == c)] = 255; v[m[c] & (S == c)] = col
    viz.append(v)
tot = {k: round(float(np.mean([res[p][k] for p in res])), 3) for k in ('tee', 'jeans', 'boots')}
print(json.dumps(dict(panels=res, mean=tot)))
if len(sys.argv) > 3: cv2.imwrite(sys.argv[3], cv2.resize(np.concatenate(viz, 1), None, fx=.5, fy=.5))
