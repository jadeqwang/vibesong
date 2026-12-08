# Guitar vs clothed torso clearance for a pose file {pose, place}: signed distance of guitar verts to MaxShirt/MaxJeans/MaxBody
# (closest point + the garment's own outward vertex normal, within 6 cm). usage: xmg_contact.py POSE.json
import sys, os, json, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmg_rig import Rig; import xmg_guitar as G, xmg_place as PL
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
def garment_sd(r, pose, X, names=('MaxShirt', 'MaxJeans', 'MaxBody')):
    Ms = r.mats(pose); out = {}
    for n in names:
        V = r.skin(n, pose, Ms); m = trimesh.Trimesh(V, r.M[n]['F'], process=False)
        cp, d, t = trimesh.proximity.closest_point(m, X)
        bc = trimesh.triangles.points_to_barycentric(m.triangles[t], cp); vn = (m.vertex_normals[m.faces[t]] * bc[:, :, None]).sum(1)
        s = np.sign(((X - cp) * vn).sum(1)); sd = np.where(d < 0.06, d * s, d)
        if n == 'MaxBody':
            mm = r.M[n]; dom = np.array(r.names)[mm['J'][np.arange(len(mm['J'])), np.argmax(mm['W'], 1)]]
            arm = np.array([('Arm' in b or 'Hand' in b) for b in dom])[m.faces[t]].any(1)
            out['MaxBody_arms'] = np.where(arm, sd, 1.0); out['MaxBody_torso'] = np.where(~arm, sd, 1.0)
        else: out[n] = sd
    return out
if __name__ == '__main__':
    d = json.load(open(sys.argv[1])); r = Rig(os.environ.get('XMG_BUILD', f'{D}/build/xmc70.glb')); T = PL.T_of(d['place'])
    rep = {}
    for p in G.parts():
        X = PL.apply(T, p['V'])
        if p['name'] == 'GuitarMetal': X = X[::7]
        for n, s in garment_sd(r, d['pose'], X).items():
            rep.setdefault(n, {})[p['name']] = dict(min_mm=round(float(s.min() * 1000), 1), n_in=int((s < -0.0005).sum()))
    print(json.dumps(rep))
