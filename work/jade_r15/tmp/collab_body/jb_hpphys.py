# Rapier settle of the headphones: writes phys input (fixed trimesh = body/neck top/top/jacket above z 1.15, dynamic = convex hulls
# of the headphone parts, ~250 g), runs phys/hp_phys.mjs, applies the settled rigid transform. usage: jb_hpphys.py HP.npz BODY.npz TOP.npz JACKET.npz OUT.npz
import sys, os, json, subprocess, numpy as np, trimesh
from scipy.spatial.transform import Rotation as Rot
HP, BODY, TOP, JK, OUT = sys.argv[1:6]; D = os.path.dirname(os.path.abspath(__file__))
H = np.load(HP); B = np.load(BODY); T = np.load(TOP); Jk = np.load(JK)
sV, sF, off = [], [], 0
for V, F in ((B['V'], B['F']), (B['NT_V'], B['NT_F']), (T['V'], T['F']), (Jk['V'], Jk['F'])):
    keep = V[F][:, :, 2].min(1) > 1.15; f = F[keep]; u = np.unique(f); r = -np.ones(len(V), int); r[u] = np.arange(len(u))
    sV.append(V[u]); sF.append(r[f] + off); off += len(u)
sV = np.vstack(sV); sF = np.vstack(sF)
m = trimesh.Trimesh(H['V'], H['F'], process=False); m.merge_vertices()
cc = trimesh.graph.connected_components(m.face_adjacency, nodes=np.arange(len(m.faces)), min_len=1)
# convex pieces: each part split into 2 cm voxel groups (a single hull of the band arc would fill its inside = the neck)
pieces = []
for c in cc:
    fcen = m.triangles_center[c]; key = np.floor(fcen / 0.02).astype(int); _, g = np.unique(key, axis=0, return_inverse=True)
    for k in range(g.max() + 1):
        pts = m.vertices[np.unique(m.faces[np.asarray(c)[g.ravel() == k]])]
        if len(pts) >= 4 and np.linalg.matrix_rank(pts - pts.mean(0), tol=1e-6) == 3: pieces.append(pts.tolist())
print('pieces', len(pieces))
vol = sum(trimesh.convex.convex_hull(np.array(p)).volume for p in pieces)
STAT = [sV, sF]; dens = 0.25 / vol
inp = f'{D}/phys/hp_in.json'; outp = f'{D}/phys/hp_out.json'
json.dump(dict(sV=sV.tolist(), sF=sF.tolist(), pieces=pieces, density=dens, fric=0.6, T=4.0), open(inp, 'w'))
r = subprocess.run(['node', 'hp_phys.mjs', inp, outp], cwd=f'{D}/phys', capture_output=True, text=True); print(r.stdout.strip(), r.stderr[-500:])
o = json.load(open(outp)); R = Rot.from_quat(o['q']).as_matrix(); p = np.array(o['p'])
X = H['V'] @ R.T + p                                   # body frame origin = world origin at start (identity), so world = R x + p
ang = np.degrees(Rot.from_quat(o['q']).magnitude()); disp = np.linalg.norm(X - H['V'], axis=1)
# clearance of the settled headphones to the cloth/body
tm = trimesh.Trimesh(sV, sF, process=False); cp, d, tid = trimesh.proximity.closest_point(tm, X)
BV = np.r_[B['V'], B['NT_V']]; BF = np.r_[B['F'], B['NT_F'] + len(B['V'])]; tb = trimesh.Trimesh(BV, BF, process=False)   # body skin: consistent normals
cpb, db, tb_ = trimesh.proximity.closest_point(tb, X); sd = ((X - cpb) * tb.face_normals[tb_]).sum(1)
rep = dict(settle_translation_mm=(p * 1000).round(1).tolist(), settle_rotation_deg=round(float(ang), 2), max_vertex_move_mm=round(float(disp.max() * 1000), 1),
           final_speed_mm_s=round(o['v'] * 1000, 3), mass_kg=round(o['mass'], 3), min_clearance_mm=round(float(d.min() * 1000), 1), verts_inside_body=int((sd < -0.001).sum()), min_skin_clearance_mm=round(float(sd.min() * 1000), 1), cloth_contact_verts=int((d < 0.002).sum()))
print('HPPHYS', json.dumps(rep)); json.dump(rep, open(OUT.replace('.npz', '_phys.json'), 'w'), indent=1)
np.savez(OUT, V=X, F=H['F'], UV=H['UV'], cup=H['cup'])
