# Strap clearance vs the real posed clothes: designed strap ribbon verts and the Rapier-settled chain (capsule radius 3.5 mm)
# usage: xmg_physcheck.py POSE.json STRAP.npz PHYS_OUT.json
import sys, os, json, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmg_rig import Rig; import xmg_strap as ST
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
d = json.load(open(sys.argv[1])); r = Rig(os.environ.get('XMG_BUILD', f'{D}/build/xmc70.glb')); m = ST.torso(r, d['pose'])
def sd(X):
    cp, dd, t = trimesh.proximity.closest_point(m, X); bc = trimesh.triangles.points_to_barycentric(m.triangles[t], cp)
    vn = (m.vertex_normals[m.faces[t]] * bc[:, :, None]).sum(1); return dd * np.sign(((X - cp) * vn).sum(1)), dd
S = np.load(sys.argv[2]); s1, d1 = sd(S['V']); near = d1 < 0.03
o = json.load(open(sys.argv[3])); C = np.array(o['chain']); s2, d2 = sd(C); n2 = d2 < 0.03
print(json.dumps(dict(ribbon_verts_near=int(near.sum()), ribbon_min_signed_mm=round(float(s1[near].min() * 1000), 1), ribbon_inside_n=int((s1[near] < -0.0005).sum()),
                      chain_pts_near=int(n2.sum()), chain_centre_min_signed_mm=round(float(s2[n2].min() * 1000), 1),
                      chain_surface_min_mm=round(float((s2[n2].min() - 0.0035) * 1000), 1), chain_inside_n=int((s2[n2] < 0).sum()))))
