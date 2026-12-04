"""Materials + face UV for the MakeHuman head. Head skin gets a cylindrical UV (front of the face = centre of the texture) and
the material MH_Face; mouth/nostril interiors MH_Inner; everything else MH_Skin (flat colour). Dumps geometry for paint.py, runs it."""
import numpy as np, os, subprocess, json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import stylize
SKIN = (0.970, 0.800, 0.695)          # sRGB base skin, must equal paint.py SKIN
YC = -0.02; Z0 = 1.31; Z1 = 1.63
def srgb2lin(c): return tuple(((x / 12.92) if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)
def cyl(co):
    th = np.arctan2(co[:, 0], -(co[:, 1] - YC))
    return np.stack([0.5 + th / (2 * np.pi), (co[:, 2] - Z0) / (Z1 - Z0)], 1)
PEND = []
def setup(bpy, R, args, tag='x'):
    TX = f'{R}/tex/{tag}'; os.makedirs(TX, exist_ok=True)
    def mat(name, col, tex=None, blend=None):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
        bs = m.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (*srgb2lin(col), 1)
        bs.inputs['Roughness'].default_value = 0.8
        if tex:
            n = m.node_tree.nodes.new('ShaderNodeTexImage')
            PEND.append((n, tex))
            m.node_tree.links.new(n.outputs['Color'], bs.inputs['Base Color'])
            if blend: m.node_tree.links.new(n.outputs['Alpha'], bs.inputs['Alpha']); m.blend_method = 'BLEND'
        return m
    body = bpy.data.objects['Body']; me = body.data
    n = len(me.vertices); co = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype('d')
    gi = {g.name: g.index for g in body.vertex_groups}
    hw = np.zeros(n); lips = np.zeros(n, bool); ears = np.zeros(n, bool)
    for v in me.vertices:
        for g in v.groups:
            if g.group == gi['Head']: hw[v.index] = g.weight
            if g.group == gi.get('lips', -1) and g.weight > 0.3: lips[v.index] = True
            if g.group == gi.get('ears', -1) and g.weight > 0.3: ears[v.index] = True
    polys = [tuple(p.vertices) for p in me.polygons]
    bvh = BVHTree.FromPolygons([tuple(c) for c in co], polys)
    cen = np.array([co[list(p)].mean(0) for p in polys])
    # interior test: ray from outside toward the face centre, radially (cylinder) -- first hit must be this face
    innv = np.zeros(n, bool)
    for v in me.vertices:
        for g in v.groups:
            if g.group == gi.get('inner', -1): innv[v.index] = True
    inner = np.zeros(len(polys), bool); head = np.zeros(len(polys), bool)
    for i, p in enumerate(polys):
        c = cen[i]
        if c[2] < 1.318: continue
        if ears[list(p)].all(): continue
        head[i] = True
        inner[i] = innv[list(p)].all()
    # eye-occluded faces (inside the opening, behind the eyeball)
    c0, c1 = stylize.eye_centres(); Rb = stylize.P['eye_r'] * stylize.P['eye_ball']
    bag = np.zeros(n, bool)
    if 'eyebag' in gi:
        for v in me.vertices:
            for g in v.groups:
                if g.group == gi['eyebag']: bag[v.index] = True
    occ = np.array([bag[list(p)].all() for p in polys])
    inner &= ~occ
    me.materials.clear()
    for nm, col, tex in (('MH_Skin', SKIN, None), ('MH_Face', SKIN, f'{TX}/face.png'), ('MH_Inner', (0.42, 0.12, 0.13), None), ('MH_EyeBag', (0.90, 0.84, 0.84), None)):
        me.materials.append(mat(nm, col, tex))
    uvl = me.uv_layers.active.data
    uv = cyl(co)
    for i, p in enumerate(me.polygons):
        p.use_smooth = True
        p.material_index = 3 if occ[i] else (2 if inner[i] else (1 if head[i] else 0))
        if head[i]:
            us = [uv[v][0] for v in p.vertices]
            wrap = max(us) - min(us) > 0.5
            for li, v in zip(p.loop_indices, p.vertices):
                u = uv[v][0]
                if wrap and u < 0.5: u += 1.0
                uvl[li].uv = (u, uv[v][1])
    E = bpy.data.objects['Eyes']; em = E.data
    import bmesh
    bm = bmesh.new(); bm.from_mesh(em); uvb = bm.loops.layers.uv.active
    kill = {l.vert for f in bm.faces for l in f.loops if l[uvb].uv[0] > 0.86 and l[uvb].uv[1] < 0.14}
    bmesh.ops.delete(bm, geom=list(kill), context='VERTS'); bm.to_mesh(em); bm.free()
    # lip seam: edges between interior (mouth bag) faces and visible lip faces
    e2f = {}
    for i, p in enumerate(polys):
        for a_, b_ in zip(p, p[1:] + p[:1]): e2f.setdefault((min(a_, b_), max(a_, b_)), []).append(i)
    seam = [[uv[a_].tolist(), uv[b_].tolist()] for (a_, b_), fs in e2f.items() if len(fs) == 2 and inner[fs[0]] != inner[fs[1]] and lips[a_] and lips[b_]]
    eco = np.array([list(v.co) for v in em.vertices]); euv = np.zeros((len(em.vertices), 2))
    for l in em.loops: euv[l.vertex_index] = em.uv_layers.active.data[l.index].uv
    iris = []
    for i in range(2):
        d = eco - c1[i]; j = np.argmin(d[:, 1] + 10 * np.hypot(d[:, 0], d[:, 2])); k = np.argsort(np.abs(np.hypot(d[:, 0], d[:, 2]) - Rb * 0.5) + 10 * (d[:, 1] > 0))[:8]
        ku = np.argmin(np.abs(d[:, 0]) * 10 + np.abs(d[:, 2] - Rb * 0.5) + 10 * (d[:, 1] > 0)); kx = np.argmin(np.abs(d[:, 2]) * 10 + np.abs(d[:, 0] - Rb * 0.5) + 10 * (d[:, 1] > 0))
        iris.append(dict(c=euv[j].tolist(), r_half=float(np.linalg.norm(euv[k] - euv[j], axis=1).mean()), up=(euv[ku] - euv[j]).tolist(), px=(euv[kx] - euv[j]).tolist()))
    print('IRIS', iris)
    tris = []; tri_face = []
    me.calc_loop_triangles()
    for t in me.loop_triangles:
        if head[t.polygon_index]: tris.append([list(uvl[l].uv) for l in t.loops]); tri_face.append(t.polygon_index)
    os.makedirs(f'{R}/tex', exist_ok=True)
    import stylize as _st; json.dump({k: _st.P[k] for k in ('jaw_a','jaw_b','jaw_lv','jaw_n','iod_f','ze_f') if k in _st.P}, open(f'{TX}/jaw.json','w'))
    np.savez(f'{TX}/face_geo.npz', tris=np.array(tris), tri_face=np.array(tri_face), occ=occ, inner=inner, head=head,
             lips=np.array([lips[list(p)].all() for p in polys]), seam=np.array(seam), cen=cen, c1=c1, Rb=Rb, iris=json.dumps(iris), YC=YC, Z0=Z0, Z1=Z1,
             tri_hw=np.array([float(np.mean([hw[v] for v in t.vertices])) for t in me.loop_triangles if head[t.polygon_index]]),
             tri_co=np.array([[co[v] for v in t.vertices] for t in me.loop_triangles if head[t.polygon_index]]))
    if 'nopaint' not in args:
        r = subprocess.run(['/home/jade/Documents/vibesong/.venv/bin/python', f'{R}/tools_b/paint.py', TX], capture_output=True, text=True)
        print('PAINT', r.stdout[-600:], r.stderr[-1500:])
    U = os.path.expanduser('~/.config/blender/4.5/extensions/.user/user_default/mpfb/data')
    cols = dict(Eyes=('MH_Eye', (1, 1, 1), f'{TX}/eye.png', None), Teeth=('MH_Teeth', (0.97, 0.95, 0.92), None, None),
                Tongue=('MH_Tongue', (0.78, 0.36, 0.38), None, None), Lashes=('MH_Lash', (0.06, 0.04, 0.04), f'{R}/tex/lash.png', 1))
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name in cols:
            o.data.materials.clear(); o.data.materials.append(mat(*cols[o.name]))
            for p in o.data.polygons: p.use_smooth = True
    json.dump(iris, open(f'{TX}/iris_dbg.json', 'w'))
    for n, tex in PEND: n.image = bpy.data.images.load(tex, check_existing=True)
