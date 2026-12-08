# Fit the guitar placement to the drawing (assets/concepts/max_turn_r1/body_guitar.png, left = front figure) in figure-height units:
# features picked by hand on a 3x zoom grid (top of hair 38 px, sole 977 px, h 939 px, shirt placket x 441 px):
#   horn strap button (493,355), lowest body point y 567, leftmost body point x 297, nut centre (642,318), headstock tip (728,305).
# Model: figure top = JadeHair max y, sole = MaxShoes min y, midline x = 0; ortho front projection. z is set afterwards by contact.
# usage: xmg_drawfit.py BUILD.glb PLACE_IN.json PLACE_OUT.json [tilt=..] [yaw=..]
import sys, os, json, numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmg_rig import Rig; import xmg_guitar as G, xmg_place as PL
DT, DH, DX = 38, 939, 441
DRAW = dict(horn=((493 - DX) / DH, (355 - DT) / DH), bottom=(None, (567 - DT) / DH), left=((297 - DX) / DH, None),
            nut=((642 - DX) / DH, (318 - DT) / DH), tip=((728 - DX) / DH, (305 - DT) / DH))
def feats(p, top, h):
    T = PL.T_of(p); P = {q['name']: PL.apply(T, q['V'][::3]) for q in G.parts() if q['name'] in ('GuitarBody', 'GuitarNeck')}
    loc = (P['GuitarNeck'] - T[:3, 3]) @ T[:3, :3]
    hb = PL.apply(T, G.FEAT['btn_horn'][None])[0]; nut = PL.apply(T, np.array([[0.561, 0, 0.044]]))[0]; tip = P['GuitarNeck'][np.argmax(loc[:, 0])]
    fy = lambda y: (top - y) / h
    return dict(horn=(hb[0] / h, fy(hb[1])), bottom=(None, fy(P['GuitarBody'][:, 1].min())), left=(P['GuitarBody'][:, 0].min() / h, None),
                nut=(nut[0] / h, fy(nut[1])), tip=(tip[0] / h, fy(tip[1])))
def resid(F):
    out = []
    for k, (dx, dy) in DRAW.items():
        if dx is not None: out.append((F[k][0] - dx) * 100)
        if dy is not None: out.append((F[k][1] - dy) * 100)
    return out
if __name__ == '__main__':
    r = Rig(sys.argv[1], meshes=('JadeHair', 'MaxShoes')); top = r.M['JadeHair']['P'][:, 1].max(); h = top - r.M['MaxShoes']['P'][:, 1].min()
    p0 = json.load(open(sys.argv[2])); kw = dict(a.split('=') for a in sys.argv[4:] if '=' in a)
    fix = dict(tilt=float(kw.get('tilt', p0['tilt'])), yaw=float(kw.get('yaw', p0['yaw'])))
    def mk(x): return dict(C=[x[0], x[1], p0['C'][2]], elev=x[2], yaw=fix['yaw'], tilt=fix['tilt'])
    F0 = feats(p0, top, h); print('BEFORE (model - drawing, % of figure h):', {k: [round(v, 2) for v in resid({k: F0[k]}) ] for k in DRAW for _ in [0] if True} if False else np.round(resid(F0), 2).tolist())
    s = least_squares(lambda x: resid(feats(mk(x), top, h)) + [ (x[2] - p0['elev']) * 0.05 ], [p0['C'][0], p0['C'][1], p0['elev']], diff_step=1e-3)
    p = mk(s.x); F = feats(p, top, h); print('AFTER  (model - drawing, % of figure h):', np.round(resid(F), 2).tolist(), '| h m', round(h, 3))
    print('move C mm', np.round((np.array(p['C']) - p0['C']) * 1000, 1).tolist(), 'elev', round(p['elev'], 2))
    p['C'] = [float(v) for v in p['C']]; p['elev'] = float(p['elev']); json.dump(p, open(sys.argv[3], 'w')); print('PLACE', sys.argv[3], p)
