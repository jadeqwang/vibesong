# Slide the guitar along its face normal so its back rests on the clothed torso with GAP mm clearance (closest back vertex to the
# posed MaxShirt/MaxJeans torso faces; arm/hand-dominated faces ignored). usage: xmg_setz.py BUILD POSE.json PLACE_IN PLACE_OUT [gap_mm=2.5]
import sys, os, json, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmg_rig import Rig; import xmg_guitar as G, xmg_place as PL
B, PJ, PI, PO = sys.argv[1:5]; gap = float(dict(a.split('=') for a in sys.argv[5:] if '=' in a).get('gap_mm', 2.5)) / 1000
r = Rig(B); pose = json.load(open(PJ))['pose']; Ms = r.mats(pose); Vs, Fs, off = [], [], 0
for n in ('MaxShirt', 'MaxJeans'):
    mm = r.M[n]; V = r.skin(n, pose, Ms); dom = np.array(r.names)[mm['J'][np.arange(len(mm['J'])), np.argmax(mm['W'], 1)]]
    arm = np.array([('Arm' in b or 'Hand' in b) for b in dom]); F = mm['F'][~arm[mm['F']].any(1)]
    Vs.append(V); Fs.append(F + off); off += len(V)
tor = trimesh.Trimesh(np.concatenate(Vs), np.concatenate(Fs), process=False)
p = json.load(open(PI)); body = [q for q in G.parts() if q['name'] == 'GuitarBody'][0]['V']; back = body[body[:, 2] < 0.006]
def gapof(t):
    q = dict(p, C=(np.array(p['C']) + t * PL.T_of(p)[:3, 2]).tolist()); X = PL.apply(PL.T_of(q), back); cp, d, tt = trimesh.proximity.closest_point(tor, X)
    inside = (((X - cp) * tor.face_normals[tt]).sum(1) < 0) & (d < 0.010)   # sign test only trusted near the surface (waistband rim gives false insides)
    return float(np.where(inside, -d, d).min()), int(inside.sum()), q
lo, hi = -0.04, 0.06                                    # bisection along the face normal (robust to thin features like button discs)
for it in range(30):
    mid = 0.5 * (lo + hi); g, n_in, q = gapof(mid)
    if n_in > 0 or g < gap: lo = mid
    else: hi = mid
g, n_in, p2 = gapof(hi); print('moved along normal mm', round(hi * 1000, 1), 'min back gap mm', round(g * 1000, 2), 'inside', n_in); p = p2
json.dump(p, open(PO, 'w')); print('PLACE', PO, p)
if os.environ.get('XMG_SETZ_DBG'):
    for t in (-0.001, -0.002, -0.003):
        q = dict(p, C=(np.array(p['C']) + t * PL.T_of(p)[:3, 2]).tolist()); X = PL.apply(PL.T_of(q), back); cp, d, tt = trimesh.proximity.closest_point(tor, X)
        sd = ((X - cp) * tor.face_normals[tt]).sum(1); ins = sd < 0
        print('t', t, 'inside', ins.sum(), 'pts', X[ins][:4].round(3), 'depth mm', (d[ins][:4] * 1000).round(1))
