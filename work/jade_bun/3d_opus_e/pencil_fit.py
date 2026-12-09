"""Fit ONE straight 3D line per pencil to the v5 drawings (pencil pieces read by hand: work/jade_bun/v5/pencils.json).
Each pencil = cap point C (eraser top) + unit direction d (cap -> tip), length 0.194 m (the library pencil).
Residuals (px): cap point vs drawn cap; drawn tip-piece endpoints vs the projected 3D line (perpendicular).
Fit views: front, back, profile_l, profile_r (high_front + 3/4 are reported only: the 3/4 drawings shift the bun ~200 px).
Writes pencil_fit.json."""
import sys, json, numpy as np
sys.path.insert(0, '.'); from lib3d import *
from scipy.optimize import least_squares
P = json.load(open(ROOT + '/work/jade_bun/v5/pencils.json'))
# piece ownership (see LOG): which pieces belong to which pencil; 'cap' pieces start at the eraser
OWN = {'front': {'pink': [0], 'blue': [1]}, 'high_front': {'pink': [0], 'blue': [1]},
       'q34_l': {'pink': [0], 'blue': [1, 2]}, 'q34_r': {'pink': [0, 2], 'blue': [1]},
       'profile_l': {'pink': [0, 2], 'blue': [1]}, 'profile_r': {'pink': [0, 2], 'blue': [1]},
       'back': {'blue': [0, 3], 'pink': [1, 2]}}
FIT = ['front', 'back', 'profile_l', 'profile_r']
LEN = 0.194
def res(x, col, views, w_cap=1.0):
    C = x[:3]; d = x[3:]; d = d / np.linalg.norm(d); r = []
    for v in views:
        c = cams.cam('head_' + v); pcs = OWN[v][col]
        a2 = c.project(C)[0][0]; b2 = c.project(C + d * LEN)[0][0]; u = (b2 - a2) / (np.linalg.norm(b2 - a2) + 1e-9); n = np.array([-u[1], u[0]])
        for k, i in enumerate(pcs):
            x0, y0, x1, y1 = P[v][i]
            if k == 0: r += list(w_cap * (a2 - [x0, y0]))
            else: r += [((np.array([x0, y0]) - a2) @ n)]
            r += [((np.array([x1, y1]) - a2) @ n)]
    return np.array(r)
if __name__ == '__main__':
    out = {}
    prox = json.load(open(ROOT + '/assets/concepts/jade_turn_r2_bun/proxy/proxy.json'))['pencils']
    for col in ('pink', 'blue'):
        x0 = np.r_[prox[col]['cap'], -np.array(prox[col]['dir'])]   # proxy dir is tip->cap
        s = least_squares(res, x0, args=(col, FIT)); C = s.x[:3]; d = s.x[3:] / np.linalg.norm(s.x[3:])
        per = {v: float(np.sqrt(np.mean(res(s.x, col, [v]) ** 2))) for v in OWN}
        out[col] = dict(cap=C.round(4).tolist(), dir=d.round(4).tolist(), tip=(C + d * LEN).round(4).tolist(),
                        deg_from_vertical=round(float(np.degrees(np.arccos(-d[1]))), 1), rms_px=per)
        print(col, out[col])
    json.dump(out, open('pencil_fit.json', 'w'), indent=1)
