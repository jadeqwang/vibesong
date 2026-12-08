# xmgf: fit guitar placement INCLUDING uniform scale to the drawing (body_guitar.png), front figure absolute + q34 figure relative
# (differences to the horn button, camera yaw 24). Units: fraction of figure height. usage: xmgf_fit.py BUILD PLACE_IN PLACE_OUT [scale=free|1.0]
import sys, os, json, numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmg_rig import Rig; import xmg_guitar as G, xmg_place as PL
DT, DH, DX = 38, 939, 441
F = lambda x, y: ((x - DX) / DH, (y - DT) / DH)
FRONT = dict(horn=F(492, 355), tail=F(299, 507), nut=F(638, 325), tip=F(730, 305), bottom=(None, F(0, 567)[1]), left=(F(297, 0)[0], None))
Q = dict(horn=(1084, 359), tail=(883, 508), nut=(1243, 330), tip=(1332, 310), bottom=(None, 569), left=(879, None))
CAMYAW = 24.0
_P = {q['name']: q['V'][::3] for q in G.parts() if q['name'] in ('GuitarBody', 'GuitarNeck')}
def feats(p):
    T = PL.T_of(p); B = PL.apply(T, _P['GuitarBody']); tipL = _P['GuitarNeck'][np.argmax(_P['GuitarNeck'][:, 0])]
    return dict(horn=PL.apply(T, G.FEAT['btn_horn'][None])[0], tail=PL.apply(T, G.FEAT['btn_tail'][None])[0], nut=PL.apply(T, np.array([[0.561, 0, 0.044]]))[0],
                tip=PL.apply(T, tipL[None])[0], body=B)
def proj(X, yaw, top, h):
    a = np.radians(yaw); x = X[..., 0] * np.cos(a) + X[..., 2] * np.sin(a); return x / h, (top - X[..., 1]) / h
def resid(p, top, h, detail=False):
    f = feats(p); out = {}
    for k, (dx, dy) in FRONT.items():
        if k in ('bottom', 'left'):
            x, y = proj(f['body'], 0, top, h); m = (None, y.max()) if k == 'bottom' else (x.min(), None)
        else: m = proj(f[k], 0, top, h)
        if dx is not None: out['F_' + k + '_x'] = (m[0] - dx) * 100
        if dy is not None: out['F_' + k + '_y'] = (m[1] - dy) * 100
    hx, hy = proj(f['horn'], CAMYAW, top, h); bx, by = proj(f['body'], CAMYAW, top, h)
    for k, (qx, qy) in Q.items():
        if k == 'horn': continue
        if k == 'bottom': m = (None, by.max())
        elif k == 'left': m = (bx.min(), None)
        else: m = proj(f[k], CAMYAW, top, h)
        if qx is not None: out['Q_' + k + '_x'] = ((m[0] - hx) - (qx - Q['horn'][0]) / DH) * 100
        if qy is not None: out['Q_' + k + '_y'] = ((m[1] - hy) - (qy - Q['horn'][1]) / DH) * 100
    return out
if __name__ == '__main__':
    r = Rig(sys.argv[1], meshes=('JadeHair', 'MaxShoes')); top = r.M['JadeHair']['P'][:, 1].max(); h = top - r.M['MaxShoes']['P'][:, 1].min()
    p0 = json.load(open(sys.argv[2])); kw = dict(a.split('=') for a in sys.argv[4:] if '=' in a); fs = kw.get('scale', 'free')
    def mk(x): return dict(C=[x[0], x[1], p0['C'][2]], elev=x[2], yaw=x[3], tilt=float(kw.get('tilt', p0['tilt'])), scale=(x[4] if fs == 'free' else float(fs)))
    x0 = [p0['C'][0], p0['C'][1], p0['elev'], p0['yaw'], p0.get('scale', 1.0)]
    print('BEFORE', {k: round(v, 2) for k, v in resid(mk(x0) if fs != 'free' else dict(p0, scale=p0.get('scale', 1.0)), top, h).items()})
    s = least_squares(lambda x: list(resid(mk(x), top, h).values()), x0, diff_step=1e-3)
    p = mk(s.x); print('AFTER ', {k: round(v, 2) for k, v in resid(p, top, h).items()}, 'rms', round(float(np.sqrt(np.mean(s.fun ** 2))), 2))
    p = {k: ([float(v) for v in vv] if k == 'C' else float(vv)) for k, vv in p.items()}; json.dump(p, open(sys.argv[3], 'w')); print('PLACE', sys.argv[3], p)
