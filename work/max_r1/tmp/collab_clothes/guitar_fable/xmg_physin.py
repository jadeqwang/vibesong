# Export the physics scene for Rapier (phys/xmg_phys.mjs): posed clothed torso (fixed trimesh), guitar convex pieces (world, designed
# placement), strap buttons, strap chain initialised along the designed strap centreline. usage: xmg_physin.py POSE.json OUT.json
import sys, os, json, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmg_rig import Rig; import xmg_guitar as G, xmg_place as PL, xmg_strap as ST
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
d = json.load(open(sys.argv[1])); r = Rig(os.environ.get('XMG_BUILD', f'{D}/build/xmc70.glb')); T = PL.T_of(d['place'])
X, m = ST.centreline(r, d['pose'], T)
P = {p['name']: PL.apply(T, p['V']) for p in G.parts()}
neckV = np.r_[P['GuitarNeck'], P['GuitarBoard']]
pieces = [P['GuitarBody'].tolist()]
for lo, hi in ((0.15, 0.40), (0.40, 0.62), (0.62, 0.80)):       # neck + headstock in three convex chunks (local u ranges)
    loc = (neckV - T[:3, 3]) @ PL.R_of(d['place']) / d['place'].get('scale', 1.0); sel = (loc[:, 0] >= lo) & (loc[:, 0] < hi); pieces.append(neckV[sel].tolist())
# solid torso: convex hulls of the posed clothed torso (shirt + jeans + skin, arm/hand-dominated verts dropped) in 2.5 cm height slabs x 4 cm columns
Ms = r.mats(d['pose']); pts = []
for nm in ('MaxShirt', 'MaxJeans', 'MaxBody'):
    mm = r.M[nm]; V = r.skin(nm, d['pose'], Ms); dom = np.array(r.names)[mm['J'][np.arange(len(mm['J'])), np.argmax(mm['W'], 1)]]
    keep = np.array([not any(t in b for t in ('ForeArm', 'Hand', 'Head', 'Eye', 'Leg', 'Foot', 'Toe')) for b in dom])
    keep &= ~np.array([b.endswith('Arm') for b in dom]) | (np.abs(V[:, 0]) < 0.19)
    F = mm['F'][keep[mm['F']].all(1)]; tm = trimesh.Trimesh(V, F, process=False)
    S_, _ = trimesh.sample.sample_surface_even(tm, 60000, seed=1) if len(F) else (np.zeros((0, 3)), None)
    S_ = np.r_[S_, V[keep]]; pts.append(S_[(S_[:, 1] > 0.70) & (S_[:, 1] < 1.45)])
pts = np.concatenate(pts); cells = []
for y0 in np.arange(0.70, 1.45, 0.025):
    for x0 in np.arange(-0.30, 0.30, 0.04):
        c = pts[(pts[:, 1] >= y0 - 0.004) & (pts[:, 1] < y0 + 0.029) & (pts[:, 0] >= x0 - 0.004) & (pts[:, 0] < x0 + 0.044)]
        if len(c) >= 8 and np.ptp(c, 0).min() > 0.004: cells.append(c.tolist())
hands = []          # fixed hand/forearm pieces (one convex hull per bone) for the 'hands on' case
mm = r.M['MaxBody']; VB = r.skin('MaxBody', d['pose'], Ms); dom = np.array(r.names)[mm['J'][np.arange(len(mm['J'])), np.argmax(mm['W'], 1)]]
for b in sorted(set(dom)):
    if b.startswith('LeftHand') or b.startswith('RightHand') or b == 'RightForeArm':
        c = VB[dom == b]
        if len(c) >= 8: hands.append(c.tolist())
out = dict(hands=hands, torso=dict(V=m.vertices.tolist(), F=m.faces.tolist()), cells=cells, pieces=pieces, mass=3.6,
           horn=PL.apply(T, G.FEAT['btn_horn'][None])[0].tolist(), tail=PL.apply(T, G.FEAT['btn_tail'][None])[0].tolist(),
           origin=T[:3, 3].tolist(), head=PL.apply(T, np.array([[0.75, 0, 0.03]]))[0].tolist(), chain=X[::int(os.environ.get('XMG_CHAIN_STEP', 4))].tolist() + ([X[-1].tolist()] if (len(X) - 1) % int(os.environ.get('XMG_CHAIN_STEP', 4)) else []))
json.dump(out, open(sys.argv[2], 'w')); print('PHYSIN', sys.argv[2], 'chain pts', len(out['chain']), 'strap length', round(float(np.linalg.norm(np.diff(np.array(out['chain']), axis=0), axis=1).sum()), 3))
