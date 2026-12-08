# Real-mesh hand/forearm vs guitar penetration: MaxBody verts (arm/hand-dominated) vs the placed guitar meshes, signed by face normal,
# sign trusted within 8 mm only. usage: xmg_handpen.py BUILD POSE.json
import sys, os, json, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmg_rig import Rig; import xmg_guitar as G, xmg_place as PL
r = Rig(sys.argv[1], meshes=('MaxBody',)); d = json.load(open(sys.argv[2])); T = PL.T_of(d['place']); V = r.skin('MaxBody', d['pose'], r.mats(d['pose']))
mm = r.M['MaxBody']; dom = np.array(r.names)[mm['J'][np.arange(len(mm['J'])), np.argmax(mm['W'], 1)]]
for gname in ('GuitarBody', 'GuitarGuard', 'GuitarNeck', 'GuitarBoard'):
    q = [p for p in G.parts() if p['name'] == gname][0]; gm = trimesh.Trimesh(PL.apply(T, q['V']), q['F'], process=False)
    for side in ('Left', 'Right'):
        sel = np.array([b.startswith(side + 'Hand') or b == side + 'ForeArm' for b in dom]); X = V[sel]
        cp, dist, t = trimesh.proximity.closest_point(gm, X); sd = ((X - cp) * gm.face_normals[t]).sum(1); ins = (sd < 0) & (dist < 0.008)
        bones = dict(zip(*np.unique(dom[sel][ins], return_counts=True)))
        print(gname, side, 'inside', int(ins.sum()), 'max mm', round(float(dist[ins].max() * 1000) if ins.any() else 0, 1), 'min gap mm', round(float(dist[~ins].min() * 1000), 1), {k: int(v) for k, v in bones.items()})
