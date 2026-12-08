"""oj_cuff: wrist skin poking through the ribbed jacket cuffs (aj12 back view, her right wrist).
For JadeBody vertices on the forearm inside the sleeve (above the cuff opening), cast a ray from the forearm axis
outward through the vertex; the first sleeve hit is the cloth radius. Any vertex closer than CLEAR to it (or outside)
is pulled radially to CLEAR inside. Only JadeBody POSITION changes (rest pose; it is skinned to the same forearm bones).
usage: oj_cuff.py IN.glb OUT.glb [clear_mm=3]"""
import sys, numpy as np, trimesh
sys.path.insert(0, 'tools')
from jbglb import xs
from splice import Splice
IN, OUT = sys.argv[1:3]; CLEAR = (float(sys.argv[3]) if len(sys.argv) > 3 else 3.0) / 1000
s = Splice(IN)
P = s.attr('JadeBody', 'POSITION'); F = s.attr('JadeBody', 'indices')
JV = s.attr('JadeJacket2', 'POSITION'); JF = s.attr('JadeJacket2', 'indices')
jm = trimesh.Trimesh(JV, JF, process=False)
G = xs.node_globals(s.J); N = {n.get('name'): i for i, n in enumerate(s.J['nodes'])}
used = np.zeros(len(P), bool); used[F.ravel()] = True
Pn = P.copy(); rep = {}
for side in ('Left', 'Right'):
    e = G[N[side + 'ForeArm']][:3, 3]; w = G[N[side + 'Hand']][:3, 3]
    ax = (e - w) / np.linalg.norm(e - w)          # wrist -> elbow
    t = (P - w) @ ax                               # position along the forearm
    foot = w + t[:, None] * ax; rad = P - foot; r = np.linalg.norm(rad, axis=1)
    # the cuff opening: lowest sleeve vertices near this wrist along the axis
    near = np.linalg.norm(np.cross(JV - w, ax), axis=1) < .08
    tj = (JV[near] - w) @ ax
    t_open = np.percentile(tj[tj > -.05], 1)
    sel = used & (t > t_open + .004) & (t < .12) & (r < .06) & (r > 1e-4)
    i = np.nonzero(sel)[0]; d = rad[i] / r[i, None]
    loc, ri, _ = jm.ray.intersects_location(foot[i], d)
    hit = np.full(len(i), np.inf)
    dist = np.linalg.norm(loc - foot[i][ri], axis=1)
    np.minimum.at(hit, ri, dist)                  # first cloth hit along the ray
    bad = np.isfinite(hit) & (r[i] > hit - CLEAR)
    k = i[bad]; newr = hit[bad] - CLEAR
    Pn[k] = foot[k] + d[bad] * newr[:, None]
    rep[side] = dict(checked=int(len(i)), no_hit=int((~np.isfinite(hit)).sum()), moved=int(bad.sum()),
                     worst_outside_mm=round(float((r[i] - hit)[bad].max() * 1000), 2) if bad.any() else 0,
                     max_move_mm=round(float(np.linalg.norm(Pn[k] - P[k], axis=1).max() * 1000), 2) if bad.any() else 0)
s.put_attr('JadeBody', 'POSITION', Pn)
s.save(OUT)
print(rep)
