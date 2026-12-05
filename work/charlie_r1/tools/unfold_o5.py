# unfold_o5.py (Opus cover 5, 2026-12-05): blender -b build/SRC.blend -P tools/unfold_o5.py -- OUT [box=x0,x1,y0,y1,z0,z1] [ang=100] [it=10] [lam=.5] [ring=1] [absx=1] [noexport=0]
# Finds folded (pleated) Body skin edges (dihedral > ang deg) inside the box (|x| if absx), takes their verts + ring-neighbourhood,
# and Laplacian-smooths those vertex positions (Basis); the same per-vertex delta is added to every shape key so expressions keep working.
# Use: neck 'scratch lines' = 170-deg pleats at the neck/jaw junction (x +-.035, y -.02, z 1.38-1.41); chin-underside crease.
import bpy, sys, numpy as np, pathlib
root = pathlib.Path('/home/jade/Documents/vibesong/work/charlie_r1')
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; o = dict(a.split('=') for a in argv[1:])
bx = [float(x) for x in o.get('box', '.01,.045,-.04,0,1.37,1.42').split(',')]; ANG = float(o.get('ang', 100)); IT = int(o.get('it', 10)); LAM = float(o.get('lam', .5)); RING = int(o.get('ring', 1))
ob = bpy.data.objects['Body']; me = ob.data
V = np.array([v.co[:] for v in me.vertices]); nV = len(V)
me.calc_loop_triangles()
def inbox(p):
    x = abs(p[0]) if o.get('absx', '1') == '1' else p[0]
    return bx[0] <= x <= bx[1] and bx[2] <= p[1] <= bx[3] and bx[4] <= p[2] <= bx[5]
# face normals per polygon
pn = np.array([p.normal[:] for p in me.polygons]); ef = {}
for p in me.polygons:
    for ek in p.edge_keys: ef.setdefault(ek, []).append(p.index)
seed = set()
for ek, fs in ef.items():
    if len(fs) != 2: continue
    a = np.degrees(np.arccos(np.clip(pn[fs[0]] @ pn[fs[1]], -1, 1)))
    if a > ANG and inbox((V[ek[0]] + V[ek[1]]) / 2): seed.update(ek)
nb = [[] for _ in range(nV)]
for e in me.edges: a, b = e.vertices; nb[a].append(b); nb[b].append(a)
sel = set(seed)
for _ in range(RING): sel |= {j for i in list(sel) for j in nb[i]}
sel = sorted(sel); print('UNFOLD seed', len(seed), 'smoothed', len(sel), flush=True)
P = V.copy()
inner = set(seed) | ({j for i in seed for j in nb[i]} if RING > 1 else set())
for _ in range(IT):
    Q = P.copy()
    for i in sel:
        w = 1.0 if i in seed else 0.5
        Q[i] = P[i] + LAM * w * (P[nb[i]].mean(0) - P[i])
    P = Q
D = P - V; mv = np.linalg.norm(D, axis=1); print('UNFOLD top movers', [(int(i), round(float(mv[i]*1000), 1), V[i].round(3).tolist()) for i in np.argsort(-mv)[:5]]); print('UNFOLD max move mm', round(float(np.linalg.norm(D, axis=1).max() * 1000), 2), flush=True)
if me.shape_keys:
    for kb in me.shape_keys.key_blocks:
        for i in sel: kb.data[i].co = (np.array(kb.data[i].co[:]) + D[i]).tolist()
for i in sel: me.vertices[i].co = P[i].tolist()
me.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root / f'build/{out}.blend'))
if o.get('noexport', '0') != '1':
    bpy.ops.export_scene.gltf(filepath=str(root / f'build/{out}.glb'), export_morph=True, export_morph_normal=False, export_animations=False, export_skins=True, export_def_bones=False)
