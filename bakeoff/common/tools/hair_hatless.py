"""hair_hatless.py -- Charlie's hatless hair (2026-11-27, engine/checkpoints/charlie_hair.md): a second skinned mesh `hair_hatless` in
charlie.glb that the runtimes (bakeoff/godot/scripts/hero.gd, engine cast_gltf_guitar.js) show only while the cap is off; the source
scan has no hair under the cap. Blender coords: Z up, character faces -Y, LEFT = +X.

mode 'graft' (default): the hair of a hatless Hunyuan3D v3.1 head (_raw/bakeoff_3d/charlie_hatless_fb_hy31: nano-banana edit of the
  A-pose render without the cap, front + back views) is similarity-ICP-aligned to Charlie's face, cut above the rim of the cap hole
  (plus its dark hair down to the nape at the sides/back, plus its own skin where it must patch the old hair region), the front band
  wrapped just outside the forehead, the other cut edges tucked into the body, texture baked to 2048 and colour-matched.
  Node extras `hide_body_verts` (glTF-space bind positions * 5000, rounded) list the body vertices the runtimes hide with the cap
  besides the cap faces (any vertex >= 0.5 Spring_Cap1): the cap-edge ring, cap-coloured shards and the old flat black hair the
  graft covers. Skin: Head, back/nape blended to Spring_HairBack1/2 like cfg/charlie.json's regions.
mode 'proc' (fallback, looked like a helmet): procedural curl clumps/ringlets/fringe, voxel-union, cavity-shaded bake.

usage (standalone, re-exports the glb from the rig blend; body/skeleton unchanged):
  blender -b --python hair_hatless.py -- cfg/charlie.json [--preview out_prefix]
or from rig.py when cfg has "hatless_hair": {...} (overrides of GDEF / DEF).
"""
import bpy, bmesh, sys, json, math, os, time
_T0 = time.time()
def _tk(m): print('HAIR t=%.1fs %s' % (time.time() - _T0, m), flush=True)
import numpy as np
from mathutils import Vector as V3, Matrix

DEF = dict(seed=7, c=[0.0, 0.012, 1.488], rad=[0.097, 0.108, 0.094], voxel=0.0020, tris=30000, tex=1024,
           n_dirs=420, lift=0.011, curl_share=0.28, n_fringe=8, brow_z=1.500,
           hair_rgb=None)   # hair_rgb None -> sampled from the body texture


def _hairline_z(az):
    """lowest z of the new hair around the head; az = atan2(x, -y): 0 front, +-pi back"""
    a = abs(az)
    pts = [(0.0, 1.528), (0.55, 1.522), (0.95, 1.495), (1.45, 1.462), (2.2, 1.448), (math.pi, 1.440)]
    for (a0, z0), (a1, z1) in zip(pts, pts[1:]):
        if a <= a1: return z0 + (z1 - z0) * (a - a0) / (a1 - a0)
    return pts[-1][1]


_TPL = {}
def _sphere_bm(bm, M, segs=10, rings=7):
    """append a transformed unit UV sphere to the element list bm (dict of arrays; bmesh ops are O(mesh) per call -> too slow)"""
    key = (segs, rings)
    if key not in _TPL:
        b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=segs, v_segments=rings, radius=1.0); b.verts.index_update()
        V = np.array([v.co[:] for v in b.verts])
        T = [[v.index for v in f.verts] for f in b.faces if len(f.verts) == 3]
        Q = [[v.index for v in f.verts] for f in b.faces if len(f.verts) == 4]
        F = np.array(T + [[q[0], q[1], q[2]] for q in Q] + [[q[0], q[2], q[3]] for q in Q])
        b.free(); _TPL[key] = (V, F)
    V, F = _TPL[key]; M = np.array(M)
    bm['V'].append(V @ M[:3, :3].T + M[:3, 3]); bm['F'].append(F + bm['n']); bm['n'] += len(V)


def _frame(n):
    n = V3(n).normalized(); up = V3((0, 0, 1)) if abs(n.z) < 0.9 else V3((0, 1, 0))
    t = up.cross(n).normalized(); b = n.cross(t).normalized(); return t, b, n


def _chain(bm, pts, rads, step=0.45):
    """sphere sweep along a polyline (closed volume pieces for the voxel union)"""
    pts = [V3(p) for p in pts]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; ra, rb = rads[i], rads[i + 1]; L = (b - a).length
        n = max(1, int(L / (step * min(ra, rb)))) if L > 0 else 1
        for k in range(n):
            u = k / n; p = a.lerp(b, u); r = ra + (rb - ra) * u
            _sphere_bm(bm, Matrix.Translation(p) @ Matrix.Scale(r, 4), 8, 6)
    _sphere_bm(bm, Matrix.Translation(pts[-1]) @ Matrix.Scale(rads[-1], 4), 8, 6)


def _helix(c, axis, R, r, turns, length, ph=0.0, n=28, taper=0.55):
    t, b, a = _frame(axis); pts, rads = [], []
    for i in range(n + 1):
        u = i / n; th = ph + turns * 2 * math.pi * u
        pts.append(c + a * (length * (u - 0.5)) + (t * math.cos(th) + b * math.sin(th)) * R * (1 - 0.25 * u))
        rads.append(r * (1 - taper * u))
    return pts, rads


def _bezier(p0, p1, p2, p3, n=16):
    out = []
    for i in range(n + 1):
        u = i / n; v = 1 - u
        out.append(p0 * v ** 3 + p1 * 3 * v * v * u + p2 * 3 * v * u * u + p3 * u ** 3)
    return out


def _palette(body):
    """hair texels (dark, on the head below the cap) and forehead-ish skin texels, sRGB 0-255"""
    m = body.data; img = None
    mat = m.materials[0]
    for nd in mat.node_tree.nodes:
        if nd.type == 'TEX_IMAGE' and nd.image: img = nd.image; break
    P = np.array([v.co[:] for v in m.vertices])
    li = np.zeros(len(m.loops), int); m.loops.foreach_get('vertex_index', li)
    luv = np.zeros(len(m.loops) * 2); m.uv_layers.active.data.foreach_get('uv', luv); vuv = np.zeros((len(P), 2)); vuv[li] = luv.reshape(-1, 2)
    W, H = img.size; px = np.zeros(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)
    xi = np.clip((vuv[:, 0] % 1) * W, 0, W - 1).astype(int); yi = np.clip((vuv[:, 1] % 1) * H, 0, H - 1).astype(int)
    rgb = px[yi, xi, :3] * 255
    sel = (P[:, 2] > 1.40) & (P[:, 2] < 1.47) & (rgb.mean(1) < 80) & ((P[:, 1] > 0.02) | (np.abs(P[:, 0]) > 0.085))
    q = rgb[sel]; lum = q.mean(1)
    sk = (P[:, 2] > 1.44) & (P[:, 2] < 1.475) & (np.abs(P[:, 0]) < 0.05) & (P[:, 1] < -0.085) & (rgb.mean(1) > 120)
    return dict(img=img.name, n=int(sel.sum()), med=np.median(q, 0).round(1).tolist(),
                hi=q[lum >= np.percentile(lum, 90)].mean(0).round(1).tolist(),
                lo=q[lum <= np.percentile(lum, 10)].mean(0).round(1).tolist(),
                skin=np.median(rgb[sk], 0).round(1).tolist(), nskin=int(sk.sum()))


def build_proc(body, arm, hc=None, log=None):
    hc = {**DEF, **(hc or {})}; log = log if log is not None else {}
    rng = np.random.default_rng(hc['seed'])
    old = bpy.data.objects.get('hair_hatless')
    if old: bpy.data.objects.remove(old, do_unlink=True)
    C = V3(hc['c']); RX, RY, RZ = hc['rad']

    def on_ell(d):   # direction (unit, ellipsoid-param) -> surface point, outward normal
        p = V3((d[0] * RX, d[1] * RY, d[2] * RZ)); nrm = V3((d[0] / RX, d[1] / RY, d[2] / RZ)).normalized()
        return C + p, nrm

    bm = {'V': [], 'F': [], 'n': 0}
    # 1. scalp/base volume; its front is the new forehead (skin-coloured below the hairline, see colours)
    _sphere_bm(bm, Matrix.Translation(C) @ Matrix.Diagonal((RX, RY, RZ, 1)), 36, 24)
    # 2. wavy curl clumps: elongated along the hair flow (crown -> down/out), lying on the scalp; bigger on top (volume)
    N = hc['n_dirs']; ga = math.pi * (3 - math.sqrt(5)); clumps = []
    for i in range(N):
        zf = 1 - 2 * (i + 0.5) / N; rr = math.sqrt(max(0.0, 1 - zf * zf)); th = ga * i
        d = (rr * math.cos(th), rr * math.sin(th), zf); p, nrm = on_ell(d)
        az = math.atan2(p.x, -(p.y - C.y)); hz = _hairline_z(az)
        if p.z < hz - 0.002: continue
        front = max(0.0, -nrm.y); top = max(0.0, nrm.z)
        edge = min(1.0, (p.z - hz) / 0.035)
        r = (0.013 + 0.006 * top + 0.004 * rng.random()) * (0.7 + 0.3 * edge)
        lift = hc['lift'] * (0.5 + 0.5 * top) * (0.4 + 0.6 * edge) + 0.002 * rng.random()
        if front > 0.55: lift *= 0.5
        cc = p + nrm * lift
        flow = (V3((0, 0, -1)) + nrm * nrm.z).normalized() if abs(nrm.z) < 0.97 else V3((0, -1, 0))
        flow = (flow + V3(rng.normal(0, 0.35, 3)) - nrm * 0.0).normalized(); flow = (flow - nrm * flow.dot(nrm)).normalized()
        side = flow.cross(nrm).normalized()
        L = r * (1.6 + 0.6 * rng.random())
        M = Matrix((side * r * (0.85 + 0.25 * rng.random()), flow * L, nrm * r * 0.62)).transposed()
        _sphere_bm(bm, Matrix.Translation(cc) @ M.to_4x4(), 12, 8); clumps.append((cc, nrm, flow, r, edge))
    # 3. loose curls (big, open helices: 0.6-1.0 turn) on a share of the clumps
    nring = 0
    for (cc, nrm, flow, r, edge) in clumps:
        if rng.random() > hc['curl_share']: continue
        R = r * (0.62 + 0.2 * rng.random()); tr = r * (0.44 + 0.06 * rng.random())
        ax = (flow * 0.9 + V3(rng.normal(0, 0.3, 3))).normalized()
        pts, rads = _helix(cc + nrm * r * 0.15 + flow * r * 0.9, ax, R, tr, 0.6 + 0.45 * rng.random(), r * 1.6, ph=rng.random() * 6.28, n=16, taper=0.5)
        _chain(bm, pts, rads, 0.5); nring += 1
    # 4. fringe: curly locks fall from the front hairline over the forehead, tips just above the brows (z >= 1.505)
    nfr = 0; xs = np.linspace(-0.066, 0.068, hc['n_fringe'])
    for k, x0 in enumerate(xs):
        x0 += rng.normal(0, 0.003); sgn = 1 if x0 >= 0.004 else -1
        zr = 1.560 - 12 * x0 * x0                                           # root on the hairline arc
        yr = C.y - RY * math.sqrt(max(0.0, 1 - (x0 / RX) ** 2 - ((zr - C.z) / RZ) ** 2)) - 0.004
        p0 = V3((x0, yr, zr))
        tip_z = 1.506 + 0.010 * (abs(x0) / 0.068) ** 2 + 0.005 * rng.random()
        yt = C.y - RY * math.sqrt(max(0.0, 1 - (x0 / RX) ** 2 - ((tip_z - C.z) / RZ) ** 2)) - 0.007
        p3 = V3((x0 + sgn * (0.008 + 0.008 * rng.random()), yt, tip_z))
        p1 = p0 + V3((0, -0.016, 0.006)); p2 = p3 + V3((-sgn * 0.002, -0.012, 0.018))
        pts = _bezier(p0, p1, p2, p3, 12)
        hk = [p3 + V3((sgn * 0.0065 * math.sin(a), -0.003 * math.sin(a), 0.0075 * (1 - math.cos(a)))) for a in np.linspace(0.5, 3.4, 6)]
        rr0 = 0.0100 + 0.002 * rng.random()
        _chain(bm, pts + hk, list(np.linspace(rr0, 0.0042, len(pts) + len(hk))), 0.45); nfr += 1
    # 5. loose C-locks at the temples/above the ears (cover the jagged top of the existing side hair) + nape
    nlk = 0
    for sgn in (1, -1):
        for (az, zt, ln) in ((0.95, 1.512, 0.030), (1.25, 1.495, 0.036), (1.6, 1.482, 0.034), (2.1, 1.47, 0.03)):
            d = V3((sgn * math.sin(az), -math.cos(az), 0.25)).normalized()
            p0, nrm = on_ell((d.x, d.y, d.z)); p0 = V3((p0.x, p0.y, max(p0.z, zt + 0.02)))
            out = V3((nrm.x, nrm.y, 0)).normalized()
            p3 = p0 + out * 0.010 + V3((0, 0, -ln))
            pts = _bezier(p0, p0 + out * 0.016, p3 + out * 0.016 + V3((0, 0, 0.012)), p3, 10)
            hk = [p3 + out * (-0.006 * (1 - math.cos(a))) + V3((0, 0, 0.007 * math.sin(a))) for a in np.linspace(0.5, 3.3, 5)]
            _chain(bm, pts + hk, list(np.linspace(0.0085, 0.0045, len(pts) + len(hk))), 0.45); nlk += 1
    for (x0, y0) in ((0.022, 0.015), (-0.028, 0.045)):   # two springy locks on the crown
        p0 = V3((x0, y0, C.z + RZ * 0.93)); ax = V3((rng.normal(0, 0.4), rng.normal(0, 0.4), 1)).normalized()
        pts, rads = _helix(p0 + ax * 0.012, ax, 0.009, 0.0048, 0.9, 0.018, ph=rng.random() * 6.28, n=16, taper=0.4)
        _chain(bm, pts, rads, 0.5); nlk += 1

    _tk('elements done')
    VV = np.vstack(bm['V']); FF = np.vstack(bm['F']); print('HAIR elements verts', len(VV), flush=True)
    me = bpy.data.meshes.new('hair_hatless'); me.vertices.add(len(VV)); me.vertices.foreach_set('co', VV.ravel())
    me.loops.add(FF.size); me.loops.foreach_set('vertex_index', FF.ravel()); me.polygons.add(len(FF))
    me.polygons.foreach_set('loop_start', np.arange(0, FF.size, 3)); me.update(calc_edges=True)
    ob = bpy.data.objects.new('hair_hatless', me); bpy.context.scene.collection.objects.link(ob)
    for o in bpy.context.scene.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    rm = ob.modifiers.new('rm', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = hc['voxel']; rm.adaptivity = 0
    bpy.ops.object.modifier_apply(modifier='rm')
    _tk('remeshed')
    sm = ob.modifiers.new('sm', 'SMOOTH'); sm.factor = 0.5; sm.iterations = 3; bpy.ops.object.modifier_apply(modifier='sm')
    nf0 = len(ob.data.polygons)
    dc = ob.modifiers.new('dc', 'DECIMATE'); dc.ratio = min(1.0, hc['tris'] / max(1, 2 * nf0)); bpy.ops.object.modifier_apply(modifier='dc')
    _tk('decimated')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris()
    bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    # drop the part of the volume that lies deep inside the head (never visible; keeps the mesh light) -> it stays closed? no:
    # we keep the whole closed surface (mesh QA: 0 open loops).
    me = ob.data; nv = len(me.vertices)
    P = np.zeros(nv * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
    # tuck the base volume into the head wherever the cap-less body still has surface (face, ears, the existing side/back hair):
    # below the rim of the cap hole, base-shell vertices (and anything over skin, except the fringe) go just inside the body
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    bmb = bmesh.new(); bmb.from_mesh(body.data); dl = bmb.verts.layers.deform.active; gi = body.vertex_groups['Spring_Cap1'].index
    bmesh.ops.delete(bmb, geom=[f for f in bmb.faces if any(v[dl].get(gi, 0) >= 0.5 for v in f.verts)], context='FACES_ONLY')
    bmesh.ops.delete(bmb, geom=[v for v in bmb.verts if v.co.z < 1.30], context='VERTS')
    rim = np.array([v.co[:] for v in bmb.verts if v.is_boundary and v.co.z > 1.40])
    raz = np.arctan2(rim[:, 0], -(rim[:, 1] - C.y)); nb = 36; zr = np.full(nb, 1.47)
    for k in range(nb):
        m = np.abs(((raz - (-math.pi + (k + 0.5) * 2 * math.pi / nb)) + math.pi) % (2 * math.pi) - math.pi) < 2 * math.pi / nb
        if m.any(): zr[k] = np.percentile(rim[m, 2], 10)
    log['rim_z'] = zr.round(3).tolist()
    bvh = BVHTree.FromBMesh(bmb)
    q = (P - np.array(C)) / np.array([RX, RY, RZ]); de0 = (np.linalg.norm(q, axis=1) - 1) * min(RX, RY, RZ)
    az = np.arctan2(P[:, 0], -(P[:, 1] - C.y)); kb = np.clip(((az + math.pi) / (2 * math.pi) * nb).astype(int), 0, nb - 1)
    below = P[:, 2] < zr[kb] - 0.002
    fringe = (np.abs(P[:, 0]) < 0.08) & (P[:, 1] < -0.06) & (P[:, 2] > hc['brow_z'])
    npush = 0
    for i in np.where(below & ~fringe)[0]:
        co, nrm_, fi, dist = bvh.find_nearest(V3(P[i]))
        if co is None or dist > 0.03: continue
        out = (V3(P[i]) - co).dot(nrm_) > -0.002
        if out and (de0[i] < 0.004 or P[i, 2] < zr[kb[i]] - 0.012):
            P[i] = np.array(co - nrm_ * 0.004); npush += 1
    bmb.free(); log['pushed'] = npush
    me.vertices.foreach_set('co', P.ravel()); me.update()
    me.update(); NR = np.zeros(nv * 3); me.vertices.foreach_get('normal', NR); NR = NR.reshape(-1, 3)
    _tk('tris')
    # ---- cavity (crest/crevice) from a Laplacian-smoothed copy
    E = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2)
    deg = np.bincount(E.ravel(), minlength=nv).astype(float); S = P.copy()
    for _ in range(12):
        acc = np.zeros_like(S); np.add.at(acc, E[:, 0], S[E[:, 1]]); np.add.at(acc, E[:, 1], S[E[:, 0]])
        S = 0.5 * S + 0.5 * acc / np.maximum(deg, 1)[:, None]
    cav = ((P - S) * NR).sum(1); cav = np.clip(cav / (np.percentile(np.abs(cav), 95) + 1e-9), -1, 1)
    # ---- palette
    pal = _palette(body); log['palette'] = pal
    med = np.array(hc['hair_rgb'] or pal['med']) / 255; hi = np.array(pal['hi']) / 255; lo = np.array(pal['lo']) / 255
    hi = np.clip(np.maximum(hi, med * 1.9), 0, 1); lo = np.minimum(lo, med * 0.5)
    noise = rng.random(nv) * 0.22
    u = np.clip(cav * 0.55 + 0.5 + (noise - 0.11), 0, 1)[:, None]
    col = np.where(u > 0.5, med + (hi - med) * (u - 0.5) * 2, lo + (med - lo) * u * 2)
    top = np.clip((NR[:, 2] - 0.2) / 0.8, 0, 1)[:, None]; col = col * (1 + 0.2 * top)
    # forehead skin: vertices on the bare base ellipsoid (not lifted by clumps/locks), front, below the hairline arc
    q = (P - np.array(C)) / np.array([RX, RY, RZ]); de = (np.linalg.norm(q, axis=1) - 1) * min(RX, RY, RZ)
    hl = 1.556 - 12 * P[:, 0] ** 2
    sk = np.clip((0.0025 - de) / 0.002, 0, 1) * np.clip((hl - P[:, 2]) / 0.006, 0, 1) * np.clip((-NR[:, 1] - 0.35) / 0.2, 0, 1)
    skin = np.array(pal['skin']) / 255 * (0.92 + 0.08 * np.clip((P[:, 2] - 1.50) / 0.04, 0, 1))[:, None]
    col = col * (1 - sk[:, None]) + skin * sk[:, None]
    col = np.clip(col, 0, 1) ** 2.2    # sRGB -> linear for the colour attribute
    ca = me.color_attributes.new('hc', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', np.c_[col, np.ones(nv)].ravel().astype(np.float32))
    _tk('colours')
    # ---- UVs + bake the colour attribute to a texture
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004); bpy.ops.object.mode_set(mode='OBJECT')
    _tk('uv done')
    img = bpy.data.images.new('hair_hatless_tex', hc['tex'], hc['tex'], alpha=False)
    mat = bpy.data.materials.new('hair_hatless'); mat.use_nodes = True; nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']; bsdf.inputs['Roughness'].default_value = 0.62
    at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'hc'
    em = nt.nodes.new('ShaderNodeEmission'); out = nt.nodes['Material Output']
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; nt.nodes.active = tx
    nt.links.new(at.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
    me.materials.clear(); me.materials.append(mat)
    sc = bpy.context.scene; eng = sc.render.engine; sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.device = 'CPU'
    sc.render.bake.margin = 6
    for o in sc.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type='EMIT')
    _tk('baked')
    sc.render.engine = eng
    img.pack()
    for nd in (at, em): nt.nodes.remove(nd)
    nt.links.new(tx.outputs['Color'], bsdf.inputs['Base Color']); nt.links.new(bsdf.outputs[0], out.inputs['Surface'])
    me.color_attributes.remove(me.color_attributes['hc'])
    # ---- skin: Head; back/nape like the body's cfg regions (Spring_HairBack1/2), so it moves with the existing back hair
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    w1 = np.where((y > 0.035) & (z < 1.51), np.clip((y - 0.035) / 0.03, 0, 1) * 0.6 * np.clip((1.51 - z) / 0.03, 0, 1), 0)
    w2 = np.where((y > 0.035) & (z < 1.45), np.clip((y - 0.035) / 0.03, 0, 1) * np.clip((1.46 - z) / 0.04, 0, 1) * 0.8, 0)
    w2 = np.minimum(w2, 1 - w1); wh = 1 - w1 - w2
    for nm, w in (('Head', wh), ('Spring_HairBack1', w1), ('Spring_HairBack2', w2)):
        if nm not in arm.data.bones: continue
        g = ob.vertex_groups.new(name=nm)
        for i in np.where(w > 1e-4)[0]: g.add([int(i)], float(w[i]), 'REPLACE')
    ob.parent = arm; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    # ---- report
    bad = int(((z < 1.503) & (y < -0.085) & (np.abs(x) < 0.075)).sum())     # anything hanging over the eyes
    log['hair_hatless'] = dict(verts=nv, tris=len(me.polygons), clumps=len(clumps), ringlets=nring, fringe=nfr, locks=nlk,
                               bbox=[P.min(0).round(4).tolist(), P.max(0).round(4).tolist()], over_eyes_verts=bad)
    print('HAIR', json.dumps(log['hair_hatless']), 'palette', json.dumps(pal))
    return ob


# =====================================================================================================================
# graft mode (default since 2026-11-27): hair of a hatless Hunyuan3D head (from a nano-banana edit of the A-pose image)
# =====================================================================================================================
RAW = '/home/jade/Documents/vibesong/bakeoff/common/_raw'
GDEF = dict(mode='graft', src=RAW + '/bakeoff_3d/charlie_hatless_fb_hy31/model_glb.glb', tris=40000, tex=2048,
            nape_z=1.36, front_az=0.9, hair_target=[24, 19, 15], near=0.03, temple_y=0.01, min_old=200, patch_d=0.02, patch_clear=0.004, patch_z=1.33, front_overlap=0.006, front_band=0.012, eye_floor=1.498, wrap_off=0.001, tuck=0.004, min_island=300, head_c=[0.0, 0.0, 1.47], color_match=True)


def _img_px(img):
    W, H = img.size; px = np.zeros(W * H * 4, np.float32); img.pixels.foreach_get(px); return px.reshape(H, W, 4), W, H


def _vert_rgb(ob, uvname=None):
    m = ob.data; img = None
    for mat in m.materials:
        if mat and mat.use_nodes:
            for nd in mat.node_tree.nodes:
                if nd.type == 'TEX_IMAGE' and nd.image: img = nd.image; break
        if img: break
    li = np.zeros(len(m.loops), int); m.loops.foreach_get('vertex_index', li)
    uvl = m.uv_layers[uvname] if uvname else m.uv_layers.active
    luv = np.zeros(len(m.loops) * 2); uvl.data.foreach_get('uv', luv); vuv = np.zeros((len(m.vertices), 2)); vuv[li] = luv.reshape(-1, 2)
    px, W, H = _img_px(img)
    xi = np.clip((vuv[:, 0] % 1) * W, 0, W - 1).astype(int); yi = np.clip((vuv[:, 1] % 1) * H, 0, H - 1).astype(int)
    return px[yi, xi, :3] * 255, img


QK = 5000.0   # hide-list quantisation (1/QK m) of glTF-space bind positions; runtimes use the same Math.round(v * 5000)


def _hide_mask(body):
    """body vertices to hide with the cap, besides the cap itself (faces with a vertex >= 0.5 Spring_Cap1, which the runtimes split
    off anyway): the cap-edge ring (0 < cap weight, outside the face/brow zone) and the leftover cap-coloured shards that carry no
    cap weight (beige texels above the ears/nape, outside the forehead and ear zones)"""
    m = body.data; gi = body.vertex_groups['Spring_Cap1'].index
    P = np.array([v.co[:] for v in m.vertices]); cw = np.zeros(len(P))
    for v in m.vertices:
        for g in v.groups:
            if g.group == gi: cw[v.index] = g.weight
    rgb, _ = _vert_rgb(body); L = rgb.mean(1); x, y, z = P[:, 0], P[:, 1], P[:, 2]
    facez = (y < -0.06) & (z < 1.505)
    ear = (np.abs(x) > 0.065) & (np.abs(y) < 0.05) & (z < 1.49)
    ring = (cw > 0) & (cw < 0.5) & ~facez
    beige = (L > 95) & (rgb[:, 0] - rgb[:, 2] > 20) & (z > 1.45) & ~facez & ~ear & (np.hypot(x, y) > 0.05) & ((y > 0.0) | (z > 1.50))
    # the old (flat, black) hair below the cap: replaced by the grafted hair down to the nape; in front only above the eyes
    # the old (flat, black) hair below the cap at the sides/back: hidden where the graft covers it (build_graft); the old fringe
    # under the brim stays (it reads as the fringe tips under the graft's fringe)
    oldhair = (L < 80) & (z > 1.37) & (np.hypot(x, y) < 0.17) & (y > -0.06)
    return ring | beige, cw, P, oldhair


def _hide_keys(P, mask):
    """flat int list [qx, qy, qz, ...] of glTF-space (x, z, -y) positions"""
    G = np.c_[P[:, 0], P[:, 2], -P[:, 1]].astype(np.float32).astype(np.float64)
    K = np.unique(np.round(G[mask] * QK).astype(np.int64), axis=0)
    return K.ravel().tolist()


def _nocap_bm(body, hide=None):
    """the body as the runtimes show it while the cap is off"""
    bmb = bmesh.new(); bmb.from_mesh(body.data); dl = bmb.verts.layers.deform.active; gi = body.vertex_groups['Spring_Cap1'].index
    bmb.verts.ensure_lookup_table()
    hide = hide if hide is not None else np.zeros(len(bmb.verts), bool)
    bmesh.ops.delete(bmb, geom=[f for f in bmb.faces if any(v[dl].get(gi, 0) >= 0.5 or hide[v.index] for v in f.verts)], context='FACES_ONLY')
    bmesh.ops.delete(bmb, geom=[v for v in bmb.verts if v.co.z < 1.25], context='VERTS')
    return bmb


def _rim_bins(bmb, cy, nb=36):
    rim = np.array([v.co[:] for v in bmb.verts if v.is_boundary and v.co.z > 1.40])
    raz = np.arctan2(rim[:, 0], -(rim[:, 1] - cy)); zr = np.full(nb, 1.47)
    for k in range(nb):
        m = np.abs(((raz - (-math.pi + (k + 0.5) * 2 * math.pi / nb)) + math.pi) % (2 * math.pi) - math.pi) < 2 * math.pi / nb
        if m.any(): zr[k] = np.percentile(rim[m, 2], 10)
    return zr


def _umeyama(A, B):
    """similarity s, R, t minimising |s R A + t - B|"""
    ma, mb = A.mean(0), B.mean(0); A0, B0 = A - ma, B - mb
    U, S, Vt = np.linalg.svd(B0.T @ A0 / len(A)); D = np.eye(3); D[2, 2] = np.sign(np.linalg.det(U @ Vt))
    R = U @ D @ Vt; s = np.trace(np.diag(S) @ D) / (A0 ** 2).sum(1).mean(); return s, R, mb - s * R @ ma


def build_graft(body, arm, hc, log):
    from mathutils.kdtree import KDTree
    from mathutils.bvhtree import BVHTree
    old = bpy.data.objects.get('hair_hatless')
    if old: bpy.data.objects.remove(old, do_unlink=True)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=hc['src'])
    new = [o for o in bpy.data.objects if o not in before]; ms = [o for o in new if o.type == 'MESH']
    for o in bpy.context.scene.objects: o.select_set(False)
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    G = bpy.context.view_layer.objects.active
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in new:
        if o != G and o.name in bpy.data.objects: bpy.data.objects.remove(o, do_unlink=True)
    G.name = 'hair_hatless'; G.data.name = 'hair_hatless'
    bm = bmesh.new(); bm.from_mesh(G.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(G.data); bm.free(); G.data.update()
    _tk('imported %d verts' % len(G.data.vertices))
    # ---- align G (raw units) to the body by the face/neck skin: moments, then similarity ICP on the face
    PG = np.array([v.co[:] for v in G.data.vertices]); RG, gimg = _vert_rgb(G)
    PB = np.array([v.co[:] for v in body.data.vertices]); RB, _ = _vert_rgb(body)
    def skin(rgb): return (rgb.mean(1) > 105) & (rgb[:, 0] > rgb[:, 2] + 15)
    zg0, zg1 = PG[:, 2].min(), PG[:, 2].max()
    gs = skin(RG) & (PG[:, 2] > zg0 + 0.45 * (zg1 - zg0)) & (np.abs(PG[:, 0] - np.median(PG[:, 0])) < 0.35 * (PG[:, 0].ptp()))
    bs = skin(RB) & (PB[:, 2] > 1.33) & (PB[:, 2] < 1.50) & (np.abs(PB[:, 0]) < 0.085)
    A, Bp = PG[gs], PB[bs]
    s0 = np.sqrt(((Bp - Bp.mean(0)) ** 2).sum(1).mean() / ((A - A.mean(0)) ** 2).sum(1).mean())
    s, R, t = s0, np.eye(3), Bp.mean(0) - s0 * A.mean(0)
    face_b = Bp[(Bp[:, 2] > 1.36) & (Bp[:, 1] < -0.02)]
    kd = KDTree(len(face_b))
    for i, p in enumerate(face_b): kd.insert(p, i)
    kd.balance()
    for it in range(40):
        X = (s * (R @ A.T)).T + t
        sel = (X[:, 2] > 1.36) & (X[:, 2] < 1.50) & (X[:, 1] < -0.02)
        pairs = [(i, kd.find(X[i])) for i in np.where(sel)[0][::3]]
        lim = 0.03 if it < 10 else 0.012
        src = np.array([A[i] for i, (co, j, d) in pairs if d < lim]); dst = np.array([face_b[j] for i, (co, j, d) in pairs if d < lim])
        if len(src) < 50: break
        s, R, t = _umeyama(src, dst)
    X = (s * (R @ A.T)).T + t; sel = (X[:, 2] > 1.36) & (X[:, 2] < 1.50) & (X[:, 1] < -0.02)
    rms = float(np.sqrt(np.mean([kd.find(X[i])[2] ** 2 for i in np.where(sel)[0][::5]])))
    log['graft_align'] = dict(scale=float(s), t=t.round(4).tolist(), face_rms_m=round(rms, 4), pairs=int(len(src)))
    _tk('aligned rms %.4f s %.4f' % (rms, s))
    M = np.eye(4); M[:3, :3] = s * R; M[:3, 3] = t
    G.data.transform(Matrix(M.tolist())); G.data.update()
    # ---- cut: everything above the rim of the cap hole; dark (hair) faces a little below it at the sides/back
    P = np.array([v.co[:] for v in G.data.vertices]); lum = RG.mean(1)
    hide, _, PB0, oldhair = _hide_mask(body)
    bmb = _nocap_bm(body, hide); cy = hc['head_c'][1]; zr = _rim_bins(bmb, cy); nbins = len(zr); log['rim_z'] = zr.round(3).tolist()
    OH = PB0[oldhair & ~hide]; kdo = KDTree(len(OH))     # the old hair region: the graft also patches it with its own skin
    for i, p in enumerate(OH): kdo.insert(p, i)
    kdo.balance()
    bms = _nocap_bm(body, hide | oldhair); bvs = BVHTree.FromBMesh(bms)
    bm = bmesh.new(); bm.from_mesh(G.data); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
    kill = []
    for f in bm.faces:
        idx = [v.index for v in f.verts]; c = P[idx].mean(0)
        az = math.atan2(c[0], -(c[1] - cy)); k = min(nbins - 1, int((az + math.pi) / (2 * math.pi) * nbins))
        dark = lum[idx].mean() < 70
        side = abs(az) > hc['front_az'] and c[2] > hc['patch_z']
        front = c[1] < -0.06 and abs(az) < hc['front_az']
        keep = c[2] > zr[k] + 0.001 or (front and c[2] > max(zr[k] - hc['front_overlap'], hc['eye_floor'])) or (side and ((dark and c[2] > hc['nape_z']) or kdo.find(V3(c))[2] < hc['patch_d']))
        if keep and side and not dark and c[2] < zr[k] and c[2] > 1.42 and bvs.find_nearest(V3(c))[3] < hc['patch_clear']: keep = False   # G's ears etc.
        if c[2] < hc['patch_z'] or np.hypot(c[0], c[1] - cy) > 0.2: keep = False
        if not keep: kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # drop small islands
    seen = set(); isl = []
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; comp = []; seen.add(f.index)
        while st:
            g = st.pop(); comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); st.append(h)
        isl.append(comp)
    small = [f for c in isl if len(c) < hc['min_island'] for f in c]
    bmesh.ops.delete(bm, geom=small, context='FACES_ONLY'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(G.data); bm.free(); G.data.update()
    log['graft_cut'] = dict(islands=len(isl), dropped_small=len(small), faces=len(G.data.polygons))
    _tk('cut %d faces' % len(G.data.polygons))
    for o in bpy.context.scene.objects: o.select_set(False)
    G.select_set(True); bpy.context.view_layer.objects.active = G
    nf = len(G.data.polygons)
    if nf > hc['tris']:
        dc = G.modifiers.new('dc', 'DECIMATE'); dc.ratio = hc['tris'] / nf; bpy.ops.object.modifier_apply(modifier='dc')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
    # ---- tuck the open cut edge (and two rings in from it) just inside the cap-less body, so no edge/lip shows
    bmb.free(); bmb = _nocap_bm(body, hide | oldhair)     # tuck against the body as it shows once the old hair is gone
    bvh = BVHTree.FromBMesh(bmb)
    bm = bmesh.new(); bm.from_mesh(G.data); bm.verts.ensure_lookup_table()
    ring = {v.index: 0 for v in bm.verts if v.is_boundary}; front = list(ring)
    for r in (1, 2):
        nxt = []
        for i in front:
            for e in bm.verts[i].link_edges:
                j = e.other_vert(bm.verts[i]).index
                if j not in ring: ring[j] = r; nxt.append(j)
        front = nxt
    wr = {0: 1.0, 1: 0.6, 2: 0.25}; ntuck = 0; nwrap = 0
    # front: the graft's lowest forehead band lies just OUTSIDE the face (covers the jagged brim edge) instead of tucking in
    for v in bm.verts:
        az = math.atan2(v.co.x, -(v.co.y - cy))
        if abs(az) >= hc['front_az'] or v.co.y > -0.04: continue
        k = min(nbins - 1, int((az + math.pi) / (2 * math.pi) * nbins)); w = (zr[k] + hc['front_band'] - v.co.z) / hc['front_band']
        if w <= 0: continue
        co, n, fi, d = bvh.find_nearest(v.co, 0.03)
        if co is None: continue
        if (v.co - co).dot(n) < hc['wrap_off']: v.co = v.co.lerp(co + n * hc['wrap_off'], min(1.0, w * 1.5)); nwrap += 1
    for i, r in ring.items():
        v = bm.verts[i]; co, n, fi, d = bvh.find_nearest(v.co)
        if co is None or d > 0.03: continue
        if abs(math.atan2(v.co.x, -(v.co.y - cy))) < hc['front_az'] and v.co.y < -0.04: continue
        tgt = co - n * hc['tuck']
        if (v.co - tgt).dot(n) > 0: v.co = v.co.lerp(tgt, wr[r]); ntuck += 1
    bm.to_mesh(G.data); bm.free(); bmb.free(); G.data.update()
    log['graft_tuck'] = dict(tucked=ntuck, front_wrapped=nwrap)
    # old black hair: hidden where the grafted hair is near (within hc['near'], either side); small leftover old-hair islands too
    bmg = bmesh.new(); bmg.from_mesh(G.data); bvg = BVHTree.FromBMesh(bmg)
    cov = np.zeros(len(PB0), bool)
    NB = np.zeros(len(body.data.vertices) * 3); body.data.vertices.foreach_get('normal', NB); NB = NB.reshape(-1, 3)
    for i in np.where(oldhair & ~hide)[0]:
        if PB0[i, 1] < hc['temple_y']:      # temples/sideburns: only where the graft really lies over it (no see-through holes)
            n = V3(NB[i]); co = bvg.ray_cast(V3(PB0[i]) + n * 0.001, n, 0.03)[0]
        else:
            co, n_, fi, d = bvg.find_nearest(V3(PB0[i]), hc['near'])
        if co is not None: cov[i] = True
    bmo = bmesh.new(); bmo.from_mesh(body.data); bmo.verts.ensure_lookup_table()
    keep_old = oldhair & ~hide & ~cov; seen = np.zeros(len(PB0), bool); nsmall = 0
    for i in np.where(keep_old)[0]:
        if seen[i]: continue
        st = [i]; comp = []; seen[i] = True
        while st:
            j = st.pop(); comp.append(j)
            for e in bmo.verts[j].link_edges:
                k = e.other_vert(bmo.verts[j]).index
                if keep_old[k] and not seen[k]: seen[k] = True; st.append(k)
        if len(comp) < hc['min_old']: cov[comp] = True; nsmall += len(comp)
    bmo.free()
    bmg.free(); hide = hide | cov
    G['hide_body_verts'] = _hide_keys(PB0, hide)   # -> glTF node extras (export_extras)
    log['hide_verts'] = dict(total=int(hide.sum()), old_hair_covered=int(cov.sum()), old_hair=int(oldhair.sum()), small_islands=nsmall)
    # ---- texture: new UVs, bake the source texture to tex x tex, colour-match hair/skin to the body's texture
    me = G.data; src_uv = me.uv_layers.active.name
    nuv = me.uv_layers.new(name='bake'); me.uv_layers.active = nuv
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.002); bpy.ops.object.mode_set(mode='OBJECT')
    img = bpy.data.images.new('hair_hatless_tex', hc['tex'], hc['tex'], alpha=False)
    mat = bpy.data.materials.new('hair_hatless'); mat.use_nodes = True; nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']; bsdf.inputs['Roughness'].default_value = 0.7; out = nt.nodes['Material Output']
    stx = nt.nodes.new('ShaderNodeTexImage'); stx.image = gimg; uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = src_uv
    em = nt.nodes.new('ShaderNodeEmission'); tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; nt.nodes.active = tx
    nt.links.new(uvn.outputs['UV'], stx.inputs['Vector']); nt.links.new(stx.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
    me.materials.clear(); me.materials.append(mat)
    sc = bpy.context.scene; eng = sc.render.engine; sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.device = 'CPU'; sc.render.bake.margin = 8
    bpy.ops.object.bake(type='EMIT'); sc.render.engine = eng
    for nd in (stx, uvn, em): nt.nodes.remove(nd)
    nt.links.new(tx.outputs['Color'], bsdf.inputs['Base Color']); nt.links.new(bsdf.outputs[0], out.inputs['Surface'])
    me.uv_layers.remove(me.uv_layers[src_uv]); me.uv_layers['bake'].name = 'UVMap'
    _tk('baked')
    if hc['color_match']:
        px, W, H = _img_px(img); rgb = px[:, :, :3] * 255; L = rgb.mean(2)
        RB_h = RB[(PB[:, 2] > 1.40) & (PB[:, 2] < 1.47) & (RB.mean(1) < 80) & ((PB[:, 1] > 0.02) | (np.abs(PB[:, 0]) > 0.085))]
        RB_s = RB[skin(RB) & (PB[:, 2] > 1.44) & (PB[:, 2] < 1.49) & (np.abs(PB[:, 0]) < 0.05) & (PB[:, 1] < -0.08)]
        valid = L > 1
        chroma = rgb[:, :, 0] - rgb[:, :, 2]
        ss = valid & (L > 110) & (chroma > 15); hs = valid & ~((L > 85) & (chroma > 12))
        gh = np.array(hc['hair_target'], float) / np.maximum(np.median(rgb[hs], 0), 1) if hs.any() else np.ones(3)
        gk = np.median(RB_s, 0) / np.maximum(np.median(rgb[ss], 0), 1) if ss.any() and len(RB_s) else np.ones(3)
        gh = np.clip(gh, 0.2, 1.6); gk = np.clip(gk, 0.8, 1.25)
        w = (np.clip((L - 85) / 30, 0, 1) * np.clip((chroma - 12) / 12, 0, 1))[:, :, None]     # 0 hair .. 1 skin
        rgb = rgb * ((1 - w) * gh + w * gk)
        px[:, :, :3] = np.clip(rgb / 255, 0, 1); img.pixels.foreach_set(px.ravel())
        log['graft_color_gain'] = dict(hair=gh.round(3).tolist(), skin=gk.round(3).tolist())
    img.pack()
    if gimg.users == 0: bpy.data.images.remove(gimg)
    for o in bpy.context.scene.objects: o.select_set(False)
    return G


def _skin_hair(ob, arm):
    """Head; back/nape like the body's cfg regions (Spring_HairBack1/2), so it moves with the existing back hair"""
    me = ob.data; P = np.array([v.co[:] for v in me.vertices]); x, y, z = P[:, 0], P[:, 1], P[:, 2]
    w1 = np.where((y > 0.035) & (z < 1.51), np.clip((y - 0.035) / 0.03, 0, 1) * 0.6 * np.clip((1.51 - z) / 0.03, 0, 1), 0)
    w2 = np.where((y > 0.035) & (z < 1.45), np.clip((y - 0.035) / 0.03, 0, 1) * np.clip((1.46 - z) / 0.04, 0, 1) * 0.8, 0)
    w2 = np.minimum(w2, 1 - w1); wh = 1 - w1 - w2
    for g in list(ob.vertex_groups): ob.vertex_groups.remove(g)
    for nm, w in (('Head', wh), ('Spring_HairBack1', w1), ('Spring_HairBack2', w2)):
        if nm not in arm.data.bones: continue
        g = ob.vertex_groups.new(name=nm)
        for i in np.where(w > 1e-4)[0]: g.add([int(i)], float(w[i]), 'REPLACE')
    for m in list(ob.modifiers): ob.modifiers.remove(m)
    ob.parent = arm; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    return P



# =====================================================================================================================
# trims (2026-11-27 charlie_hair_trim; engine/checkpoints/charlie_hair_trim.md): Jade "not that poofy" -> shorter variants as extra
# nodes hair_hatless_T1/T2/T3 (cfg hatless_hair.trims), each with its own hide_body_verts. Per variant: (a) scalp shell = copy of every
# body face the runtimes drop while hatless (cap + faces touching the variant's hide list: ring, shards, ALL old flat hair incl. the
# front fringe down to the brows, temples, nape, ear-top shards), relaxed + projected onto a skull superellipsoid, painted (skin /
# short hair above hl(az) / brows; seam verts keep the body texture); same weights as the body (cap -> Head) so its edge meets the
# body exactly. (b) curls = the graft G (hair texels only) cut at cut(az) and radially compressed toward the shell.
# T1 matches the reference photos (inputs/rna_band2/3.png: close-cropped, ears free, short sideburns + nape).
# =====================================================================================================================
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
V3_ = V3
TDEF = dict(
    ell_c=[0.0, 0.010, 1.484], ell_r=[0.100, 0.112, 0.094], ell_ry=[0.117, 0.102], ell_n=2.6, brow_z=1.477, brow_t=0.0065, nape_lo=1.330, brow_rgb=[38, 27, 21], relax=150, merge=0.0, cut_noise=0.004, streak=[700.0, 90.0, 0.45], fringe_noise=0.007,     # skull: superellipsoid (rho^n + |dz/rz|^n)^(1/n) = 1
    tex=2048, skin_rgb=None, hair_rgb=[40, 31, 26], fade=0.008, seam=0.005, noise=0.18,
    tlen=0.026, detail=0.7, dclip=0.009, env_iter=60, tuck=0.002, tris=36000, gain=[1.25, 1.12, 1.05],
    # hairlines (z by azimuth: 0 front .. pi back): painted short hair (shell) / where the curl layer is cut
    hl=[(0.0, 1.546), (0.45, 1.540), (0.62, 1.515), (0.75, 1.480), (0.88, 1.452), (1.0, 1.446), (1.12, 1.456), (1.25, 1.462), (1.6, 1.462), (1.85, 1.440), (2.3, 1.400), (math.pi, 1.385)],
    cut=[(0.0, 1.522), (0.5, 1.518), (0.85, 1.495), (1.15, 1.462), (1.45, 1.455), (1.75, 1.450), (2.3, 1.425), (math.pi, 1.405)],
)
VAR = {
    # T1 = the reference photos (inputs/rna_band2/3.png): close-cropped, slight wave on top, ears + short sideburns exposed, short nape
    'T1': dict(tlen=0.010, dclip=0.005, detail=0.55, fade=0.011, fringe_noise=0.004,
               cut=[(0.0, 1.546), (0.5, 1.542), (0.85, 1.522), (1.15, 1.508), (1.45, 1.512), (1.75, 1.505), (2.3, 1.480), (math.pi, 1.462)],
               hl=[(0.0, 1.548), (0.45, 1.542), (0.62, 1.518), (0.75, 1.484), (0.88, 1.458), (1.0, 1.452), (1.12, 1.462), (1.25, 1.466),
                   (1.6, 1.466), (1.85, 1.448), (2.3, 1.418), (2.7, 1.402), (math.pi, 1.396)]),
    # T2: a little longer (short curls on top, sides above the ears)
    'T2': dict(tlen=0.016, dclip=0.007,
               cut=[(0.0, 1.538), (0.5, 1.535), (0.85, 1.515), (1.15, 1.495), (1.45, 1.495), (1.75, 1.490), (2.3, 1.468), (math.pi, 1.445)]),
    # T3: short-to-medium curls (sides just over the upper ears, fringe to mid-forehead)
    'T3': dict(tlen=0.026),
    # P13 (2026-11-27 charlie_hair_p13): the 2013 interview photo (inputs/charlie_youtube_interview.png, hair reference only): dark
    # brown, straight/slightly wavy, ~6 cm tousled top pushed up/back (loose side-swept quiff), sides swept back over the ear tops,
    # fuller back tapered to the nape. Own graft source (nano-banana-pro edits of the T1 renders + photo -> hy31 pro 4 views), NOT
    # compressed (compress=False: the source is already the right length); scalp painted dark only under the hair (cover paint);
    # scan brows repainted (browfix box hidden + texel-painted natural brows); ear-rim dark texels repainted (earfix).
    'P13': dict(src=RAW + '/bakeoff_3d/charlie_p13_4v_hy31/model_glb.glb', compress=False, cover=True,
                cut=[(0.0, 1.497), (0.6, 1.490), (0.9, 1.475), (1.05, 1.458), (1.25, 1.456), (1.5, 1.458), (1.75, 1.446), (2.0, 1.418),
                     (2.3, 1.398), (math.pi, 1.394)],
                cut_noise=0.003, fringe_noise=0.0, browfix=[1.464, 1.489, 0.077], earfix=True, forehead_fit=[1.466, 0.03], skin_diffuse=True, cover_smooth=12, cover_lo=0.6,
                brow_tex=dict(rgb=[62, 45, 36], a=0.88, zc=1.4745, t=0.0050, x0=0.011, x1=0.060, arch=0.0022, tilt=-0.0010),
                graft=dict(hair_target=[50, 39, 31]), hair_rgb=[36, 27, 22],
                # (P13c cleanup 2026-11-27 mc_wings_p13): ear edge, ear tips, quiff spikes, fringe fleck, cheek patch, darker tone
                edge_clean=dict(az=0.70, zmax=1.50, erode=4, smooth=12), tip_blunt=[1.525, 0.0008, 60], island_min=600, ear_tuck=[1.425, 1.452, 0.75], spike=[0.010, 0.35, 1.53],
                front_notuck=1.515, gain=[0.40, 0.29, 0.26], shell_matte=[0.25, 0.8],   # darker, less olive: the photo's dark brown (Godot read light/warm)
                cheekfix=[0.060, -0.060, 0.006, 1.385, 1.455], cheek_relax=0, shell_cuts=3, skin_seed_min=80, skin_gain=0.94,
                side_hl=[(0.0, 1.50), (0.8, 1.478), (1.05, 1.462), (1.25, 1.452), (1.5, 1.450), (1.75, 1.440), (2.0, 1.412), (2.3, 1.392),
                         (math.pi, 1.386)],
                # (charlie_hair_color 2026-11-28) Jade: some hair beige -> the scalp shell's temple / sideburn / above+behind-ear / nape
                # band painted hair (texel pass after the bake; geometry + face untouched). (y, z) side-view polygons, both sides.
                hairzone=dict(rgb=[38, 29, 24], streak=0.10, soft=0.0012, wobble=0.0006, strand=[0.0006, 0.0015], ax=[0.040, 0.055], dy_l=0.0, dy_r=0.0,
                              sb_y=-0.022, sb_z=1.418, soft_sb=0.003,
                              poly=[(-0.090, 1.60), (-0.090, 1.515), (-0.078, 1.506), (-0.064, 1.482), (-0.052, 1.462), (-0.044, 1.446),
                                    (-0.040, 1.430), (-0.034, 1.405), (-0.021, 1.405), (-0.021, 1.420), (0.018, 1.412), (0.035, 1.398),
                                    (0.070, 1.392), (0.140, 1.388), (0.140, 1.60)],
                              ear=[(-0.022, 1.398), (-0.022, 1.441), (-0.013, 1.448), (0.004, 1.450), (0.016, 1.444), (0.019, 1.430),
                                   (0.018, 1.410), (0.007, 1.397), (-0.012, 1.395)],
                              # (round 2, 2026-11-28) Jade: 'still a little beige, straight on': front hairline + fringe-lock texels
                              front=dict(hl=[(0.0, 1.5185), (0.02, 1.5185), (0.035, 1.5165), (0.05, 1.5115), (0.06, 1.5065), (0.07, 1.4995),
                                             (0.08, 1.490), (0.095, 1.478)], soft=0.0010, wobble=0.0008, strand=[0.0006, 0.0018], y=[-0.045, -0.030], zmin=1.476),
                              graft_fix=dict(lmax=55, warm=6, ymax=-0.04),
                              # (round 3, 2026-12-02) Jade: 'skin continuous with his skin = skin, the hair protrudes'. GEOMETRIC lift-off
                              # line: per azimuth (deg from the front, about (0, cy)) the base z of the outward ledge (10-15 mm radial step
                              # over 3 mm z) where the scan's old temple/sideburn hair volume stands off the face skin; (az, z_base, r_base from the
                              # head axis (0, cy)); measured from the
                              # shell+body surface by _work/haircolor/r3/ledge_fit2.py (cylinder map from relief.py on a dump.py npz). Shell above it = hair, below = skin (unchanged).
                              # a = [full, gone] |az| at the front (brow end: edge rises into the front hairline) and the back (ear).
                              ledge=dict(cy=0.010, dz=0.0006, soft=0.0005, rise=0.03, shelf=[0.005, 0.0015], a_front=[38.0, 46.0], a_back=[68.0, 72.0],
                                         l=[(36, 1.4695, 0.0998), (38, 1.4682, 0.0981), (40, 1.4660, 0.0968), (42, 1.4607, 0.0956), (44, 1.4544, 0.0941),
                                           (46, 1.4501, 0.0920), (48, 1.4468, 0.0896), (50, 1.4431, 0.0873), (52, 1.4391, 0.0849), (54, 1.4357, 0.0825),
                                           (56, 1.4333, 0.0806), (58, 1.4317, 0.0793), (60, 1.4306, 0.0787), (62, 1.4299, 0.0790), (64, 1.4295, 0.0803),
                                           (66, 1.4295, 0.0812), (68, 1.4299, 0.0813), (70, 1.4303, 0.0804), (72, 1.4305, 0.0779), (74, 1.4305, 0.0739),
                                           (76, 1.4305, 0.0712)],
                                         r=[(36, 1.4701, 0.1010), (38, 1.4687, 0.0988), (40, 1.4668, 0.0963), (42, 1.4649, 0.0940), (44, 1.4626, 0.0926),
                                           (46, 1.4561, 0.0918), (48, 1.4465, 0.0902), (50, 1.4413, 0.0878), (52, 1.4392, 0.0856), (54, 1.4367, 0.0842),
                                           (56, 1.4336, 0.0823), (58, 1.4311, 0.0795), (60, 1.4299, 0.0777), (62, 1.4295, 0.0771), (64, 1.4295, 0.0773),
                                           (66, 1.4295, 0.0776), (68, 1.4297, 0.0771), (70, 1.4301, 0.0752), (72, 1.4305, 0.0731), (74, 1.4305, 0.0720),
                                           (76, 1.4306, 0.0715)]))),
}


def _pl(pts, a):
    a = abs(a)
    for (a0, z0), (a1, z1) in zip(pts, pts[1:]):
        if a <= a1: return z0 + (z1 - z0) * (a - a0) / (a1 - a0)
    return pts[-1][1]


def _cutn(az, x, hc):
    """irregular cut line: low-frequency wobble around the head, longer/shorter locks in the fringe"""
    a = hc['cut_noise']; fr = max(0.0, 1 - abs(az) / 0.8)
    return a * (0.6 * math.sin(7 * az + 1.3) + 0.4 * math.sin(13 * az + 0.4)) + hc['fringe_noise'] * fr * (0.6 * math.sin(x * 210 + 0.7) + 0.4 * math.sin(x * 470 + 2.1))


def _ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


def ell_e(P, hc):
    C = np.array(hc['ell_c']); n = hc['ell_n']; Q = (P - C)
    Q = Q / np.c_[np.full(len(Q), hc['ell_r'][0]), np.where(Q[:, 1] < 0, hc['ell_ry'][0], hc['ell_ry'][1]), np.full(len(Q), hc['ell_r'][2])]
    rho = np.hypot(Q[:, 0], Q[:, 1]); return (rho ** n + np.abs(Q[:, 2]) ** n) ** (1 / n)


def trim_hide(body, hc):
    """body verts hidden for the trims: cap ring, cap shards, ALL old flat hair (incl. the front fringe under the brim)"""
    hide, cw, P, oldhair = _hide_mask(body)
    rgb, _ = _vert_rgb(body); L = rgb.mean(1); x, y, z = P.T
    fringe = (y < -0.06) & (L < 75) & (z > hc['brow_z']) & (cw < 0.5)
    temple = (np.abs(x) > 0.055) & (y < -0.02) & (L < 75) & ((z > hc['brow_z']) | ((np.abs(x) > 0.068) & (z > 1.45)))
    allold = (L < 80) & (z > 1.37) & (np.hypot(x, y) < 0.17) & (y > -0.06)
    nape = (y > 0.0) & (z > hc['nape_lo']) & (z < 1.42) & (np.hypot(x, y) < 0.17) & ((z > 1.348) | (L > 70))   # down to the collar (not the black shirt)
    # everything on the scalp above the painted hairline (any texel colour), except the ears and the face
    az = np.arctan2(x, -(y - hc['ell_c'][1])); zhl = np.array([_pl(hc['hl'], a) for a in az])
    ear = (np.abs(x) > 0.080) & (y > -0.05) & (y < 0.035) & (z < 1.458)
    face = (y < -0.06) & (z < hc['brow_z'])
    front = (y < -0.035) & (z > hc['brow_z']) & (np.abs(x) < 0.09)    # forehead + brim leftovers: all repainted
    scalp = (z > zhl - 0.004) & (np.hypot(x, y) < 0.17) & (z > 1.37) & ~ear & ~face
    earjunk = ear & (z > 1.43) & ~((L > 110) & (rgb[:, 0] - rgb[:, 2] > 25))     # hair/cap shards on the ear tops
    extra = np.zeros(len(P), bool)
    if hc.get('browfix'):   # (P13) the scan's heavy black brows: hidden + repainted on the shell (geometry kept, see build_shell)
        z0, z1, xm = hc['browfix']
        extra |= (y < -0.05) & (np.abs(x) < xm) & (z > z0 + 0.003 * _ss(0.05, 0.065, np.abs(x))) & (z < z1)
    if hc.get('earfix'):    # (P13) dark scan texels on the ear rims (old hair shards): repainted skin
        earb = (np.abs(x) > 0.072) & (y > -0.045) & (y < 0.03) & (z > 1.40) & (z < 1.49)
        tmpl = (np.abs(x) > 0.066) & (y > -0.065) & (y < 0.0) & (z > 1.43) & (z < 1.49) & (L < 95)    # old sideburn/temple shards
        extra |= (earb & (L < 95)) | earjunk | tmpl     # ear-top shards too: repainted in place, not projected onto the skull
    if hc.get('cheekfix'):  # (P13c) the scan's pale speckled patch on the cheek in front of the ear: hidden + repainted (skin_diffuse)
        x0, y0, y1, z0, z1 = hc['cheekfix']
        ck = (np.abs(x) > x0) & (y > y0) & (y < y1) & (z > z0) & (z < z1) & ~((np.hypot(x, y - hc['ell_c'][1]) > 0.088) & (y > -0.035))     # not the ear
        extra |= ck; TRIM_CHEEK[:] = [ck]
    if hc.get('ear_tuck'):  # (P13c) ear tops (pointed scan tips poke through the hair, elf-like from behind): copied into the shell,
        zt0 = hc['ear_tuck'][0]   # pressed toward the skull there (build_shell)
        extra |= (np.abs(x) > 0.07) & (y > -0.045) & (y < 0.055) & (z > zt0) & (z < 1.49)
    TRIM_FIX[:] = [extra & ~(hide | allold | fringe | temple | nape | scalp | front)]
    return hide | allold | fringe | temple | nape | scalp | front | earjunk | extra, cw, P, rgb


TRIM_FIX = [None]   # body verts hidden only to be repainted (brows, ear rims): the shell keeps their geometry
TRIM_CHEEK = [None]  # (P13c) cheekfix verts: also relaxed in the shell (the scan's folded slivers there caught light)


def build_shell(body, arm, hc, hide, cw, P, rgb, log):
    """scalp shell = the body faces the runtimes drop while hatless (cap + everything touching a hidden vertex), cap part moved onto
    the skull superellipsoid; same vertex weights as the body (cap weight -> Head) so its edge meets the body exactly"""
    bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
    dl = bm.verts.layers.deform.active; gi = body.vertex_groups['Spring_Cap1'].index; hi_ = body.vertex_groups['Head'].index
    keepf = [f for f in bm.faces if any(cw[v.index] >= 0.5 or hide[v.index] for v in f.verts)]
    ks = set(keepf)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in ks], context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.verts.ensure_lookup_table()
    src = np.array([v.index for v in bm.verts])     # body index per shell vertex (before any change: indices are preserved order?)
    # bmesh delete keeps the original order of the survivors -> recover body index by position match
    Ps = np.array([v.co[:] for v in bm.verts])
    kd = KDTree(len(P))
    for i, p in enumerate(P): kd.insert(p, i)
    kd.balance()
    bidx = np.array([kd.find(V3(p))[1] for p in Ps])
    log['shell'] = dict(faces=len(bm.faces), verts=len(bm.verts))
    C = np.array(hc['ell_c'])
    seam = ~hide[bidx] & (cw[bidx] < 0.5)
    kdsm = KDTree(int(seam.sum()) or 1)
    for k, i in enumerate(np.where(seam)[0]): kdsm.insert(Ps[i], k)
    kdsm.balance()
    dsm = np.array([kdsm.find(V3(p))[2] for p in Ps]) if seam.any() else np.ones(len(Ps))
    e0 = ell_e(Ps, hc)
    w = np.where(cw[bidx] >= 0.5, 1.0, _ss(0.002, 0.015, dsm) * _ss(1.43, 1.46, Ps[:, 2]) * (e0 > 1))
    w = np.maximum(w, np.clip(cw[bidx] * 2.2, 0, 1) * _ss(0.0, 0.006, dsm))
    fixv = TRIM_FIX[0][bidx] if TRIM_FIX[0] is not None else np.zeros(len(Ps), bool)    # (P13) repaint-only verts keep their place
    w = np.where(fixv, 0.0, w); seam = seam | fixv
    # hidden old-hair/fringe verts sit a few mm above the skull; leave them (they meet the visible body)
    e = ell_e(Ps, hc); proj = C + (Ps - C) / e[:, None]
    Pn = Ps * (1 - w[:, None]) + proj * w[:, None]
    # relax the dome (cap part) and re-project: removes the folded brim
    E = np.array([[e_.verts[0].index, e_.verts[1].index] for e_ in bm.edges]); nv = len(Pn)
    deg = np.bincount(E.ravel(), minlength=nv).astype(float); mv = ~seam     # membrane: every non-seam vertex relaxes
    capv = cw[bidx] >= 0.5
    for it in range(hc['relax']):
        acc = np.zeros_like(Pn); np.add.at(acc, E[:, 0], Pn[E[:, 1]]); np.add.at(acc, E[:, 1], Pn[E[:, 0]])
        S = acc / np.maximum(deg, 1)[:, None]
        Pn[mv] = Pn[mv] * 0.4 + S[mv] * 0.6
        e = ell_e(Pn, hc); pr = C + (Pn - C) / e[:, None]
        wp = np.where(capv, 1.0, _ss(0.002, 0.015, dsm) * _ss(1.43, 1.46, Pn[:, 2])) * mv
        Pn = Pn * (1 - wp[:, None]) + pr * wp[:, None]
    cv = np.zeros(len(Pn), bool)
    if hc.get('cheek_relax') and TRIM_CHEEK[0] is not None:   # (P13c, optional; off: relaxing shrank the patch -> ridge) relax the cheek patch (seam verts fixed): no folded slivers
        cv = TRIM_CHEEK[0][bidx] & fixv & ~(~hide[bidx] & (cw[bidx] < 0.5))
        for it in range(hc.get('cheek_relax', 25)):
            acc = np.zeros_like(Pn); np.add.at(acc, E[:, 0], Pn[E[:, 1]]); np.add.at(acc, E[:, 1], Pn[E[:, 0]])
            S = acc / np.maximum(deg, 1)[:, None]; Pn[cv] = Pn[cv] * 0.5 + S[cv] * 0.5
        log['cheek_relax'] = int(cv.sum())
    if hc.get('ear_tuck'):   # (P13c) ear tops: protrusion beyond the skull fades out with height -> rounded ear top under the hair
        zt0, zt1, sq = hc['ear_tuck']; Pe = Pn
        et = fixv & (np.abs(Pe[:, 0]) > 0.07) & (Pe[:, 1] > -0.045) & (Pe[:, 1] < 0.055) & (Pe[:, 2] > zt0)
        eP = ell_e(Pe, hc); R = np.linalg.norm(Pe - C, axis=1); rsk = R / eP
        f = 1 - _ss(zt0, zt1, Pe[:, 2]); Rn = rsk + np.maximum(R - rsk, 0) * f + np.minimum(R - rsk, 0)
        Q = C + (Pe - C) / R[:, None] * Rn[:, None]
        Q[:, 2] = np.where(Q[:, 2] > zt0, zt0 + (Q[:, 2] - zt0) * sq, Q[:, 2])     # squash the tip height a little
        Pn = np.where(et[:, None], Q, Pn); log['ear_tuck'] = int(et.sum())
    if hc.get('forehead_fit'):
        # (P13) the forehead is visible under the quiff: the scan's folded brim/fringe layers there (dotted crease lines, bumpy ledge)
        # -> every free front vertex goes radially onto one smooth surface: the skull superellipsoid scaled per x to meet the brow
        # seam (fixed brow-box verts), blending to the plain skull 3 cm above the brows. Fold layers collapse onto it (the inverted
        # underside faces then face inward -> culled).
        zb0, zb1 = hc['forehead_fit']
        eP = ell_e(Pn, hc); x = Pn[:, 0]
        ref = (~mv) & (Pn[:, 1] < -0.05) & (Pn[:, 2] > zb0) & (Pn[:, 2] < hc['brow_z'] + 0.002)
        xb = np.linspace(-0.09, 0.09, 19); eb = np.ones(len(xb))
        for k, xc in enumerate(xb):
            mm = ref & (np.abs(x - xc) < 0.012)
            if mm.sum() >= 3: eb[k] = np.median(eP[mm])
        es = np.interp(x, xb, eb)
        fr = mv & (Pn[:, 1] < -0.03) & (Pn[:, 2] > hc['brow_z'] - 0.004) & (np.abs(x) < 0.085)
        t = _ss(hc['brow_z'], hc['brow_z'] + zb1, Pn[:, 2])
        et = es * (1 - t) + t * 1.0
        Pn[fr] = C + (Pn[fr] - C) / eP[fr, None] * et[fr, None]
        for it in range(hc.get('forehead_relax', 120)):    # untangle the fold slivers: relax on the fitted surface
            acc = np.zeros_like(Pn); np.add.at(acc, E[:, 0], Pn[E[:, 1]]); np.add.at(acc, E[:, 1], Pn[E[:, 0]])
            S = acc / np.maximum(deg, 1)[:, None]; Pn[fr] = Pn[fr] * 0.3 + S[fr] * 0.7
            eP = ell_e(Pn, hc); t = _ss(hc['brow_z'], hc['brow_z'] + zb1, Pn[:, 2]); es = np.interp(Pn[:, 0], xb, eb)
            et = es * (1 - t) + t; Pn[fr] = C + (Pn[fr] - C) / eP[fr, None] * et[fr, None]
        # harmonic radial field between the fixed brow/seam verts and the plain skull above: no ledge at the brow line
        eP = ell_e(Pn, hc); ef = eP.copy(); t = _ss(hc['brow_z'], hc['brow_z'] + zb1, Pn[:, 2])
        free = fr & (t < 0.999); ef[fr & ~free] = 1.0
        for it in range(800):
            acc = np.zeros(len(ef)); np.add.at(acc, E[:, 0], ef[E[:, 1]]); np.add.at(acc, E[:, 1], ef[E[:, 0]])
            ef[free] = (acc / np.maximum(deg, 1))[free]
        Pn[fr] = C + (Pn[fr] - C) / eP[fr, None] * ef[fr, None]
        log['forehead_fit'] = dict(n=int(fr.sum()), e_brow=np.round(eb, 3).tolist())
    log['shell_move_mm'] = np.percentile(np.linalg.norm(Pn - Ps, axis=1) * 1000, [50, 95, 100]).round(1).tolist()
    for i, v in enumerate(bm.verts):
        v.co = V3(Pn[i])
        g = v[dl]; c = g.get(gi, 0.0)
        if c > 0:
            del g[gi]; g[hi_] = g.get(hi_, 0.0) + c
    if hc.get('forehead_fit'):     # (P13) drop the inward-facing (underside) fold layers on the fitted forehead
        Cv = V3(C); frs = set(np.where(fr | (cv if hc.get('cheek_relax') and TRIM_CHEEK[0] is not None else False))[0].tolist()); inw = []
        for f in bm.faces:
            if sum(v.index in frs for v in f.verts) * 2 >= len(f.verts):
                f.normal_update()
                if f.normal.dot(f.calc_center_median() - Cv) < 0: inw.append(f)
        bmesh.ops.delete(bm, geom=inw, context='FACES_ONLY'); log['forehead_inward_dropped'] = len(inw)
    # folded brim layers (top + underside now on the same skull patch): merge near-coincident free verts, drop degenerate faces
    if hc['merge'] > 0:
        bm.verts.ensure_lookup_table(); fv = [bm.verts[i] for i in np.where(mv)[0]]
        bmesh.ops.remove_doubles(bm, verts=fv, dist=hc['merge'])
        bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:])
        log['shell_after_merge'] = dict(verts=len(bm.verts), faces=len(bm.faces))
    # subdivide once for paint resolution (deform weights + UVs interpolate)
    if hc.get('forehead_fit'):     # (P13) per-vertex 'unmoved' amount (survives the subdivision) -> keep the scan normals there
        um = bm.verts.layers.float.new('unmoved'); mvd = np.linalg.norm(Pn - Ps, axis=1)
        kk = 1 - _ss(0.0005, 0.003, mvd)     # unmoved verts keep the scan normals (meets the body's shading)
        if hc.get('cheek_relax') and TRIM_CHEEK[0] is not None:   # (P13c) relaxed cheek patch: smooth auto normals except at the seam
            kk = np.where(cv, np.minimum(kk, 1 - _ss(0.001, 0.006, dsm)), kk)
        for i, v in enumerate(bm.verts): v[um] = float(kk[i])
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=hc.get('shell_cuts', 1), use_grid_fill=True)   # (P13c: 3 = sharper painted hairline)
    me = bpy.data.meshes.new('scalp'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('scalp', me); bpy.context.scene.collection.objects.link(ob)
    if hc.get('forehead_fit') and me.has_custom_normals:
        # (P13) the scan's custom normals keep the old fold creases on moved verts: auto normals there, scan normals where unmoved
        nv_ = len(me.vertices); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
        cn = np.array([c.vector[:] for c in me.corner_normals]); scan = np.zeros((nv_, 3)); np.add.at(scan, li, cn)
        k = np.zeros(nv_); me.attributes['unmoved'].data.foreach_get('value', k)
        for o in bpy.context.scene.objects: o.select_set(False)
        ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.mesh.customdata_custom_splitnormals_clear()
        auto = np.array([v.normal[:] for v in me.vertices])
        scan /= np.maximum(np.linalg.norm(scan, axis=1), 1e-9)[:, None]
        n = auto * (1 - k[:, None]) + scan * k[:, None]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        me.normals_split_custom_set_from_vertices([tuple(r) for r in n])
        me.attributes.remove(me.attributes['unmoved'])
        log['shell_normals'] = dict(unmoved=int((k > 0.5).sum()), verts=nv_)
    for g in body.vertex_groups: ob.vertex_groups.new(name=g.name)
    for m in body.data.materials: me.materials.append(m)
    return ob


def _cover(sh, G, hc):
    """(P13) per shell vertex 0..1: is the hair layer G above it (ray outward from the skull centre, within 6 cm), smoothed/eroded"""
    me = sh.data; nv = len(me.vertices); Q = np.zeros(nv * 3); me.vertices.foreach_get('co', Q); Q = Q.reshape(-1, 3)
    bmg = bmesh.new(); bmg.from_mesh(G.data); bvg = BVHTree.FromBMesh(bmg)
    C = np.array(hc['ell_c']); cov = np.zeros(nv)
    for i in range(nv):
        d = V3(Q[i] - C).normalized(); co = bvg.ray_cast(V3(Q[i]) - d * 0.002, d, 0.06)[0]
        cov[i] = 1.0 if co is not None else 0.0
    bmg.free()
    E = np.array([[e.vertices[0], e.vertices[1]] for e in me.edges]); deg = np.bincount(E.ravel(), minlength=nv).astype(float)
    for it in range(hc.get('cover_smooth', 6)):
        acc = np.zeros(nv); np.add.at(acc, E[:, 0], cov[E[:, 1]]); np.add.at(acc, E[:, 1], cov[E[:, 0]])
        cov = 0.5 * cov + 0.5 * acc / np.maximum(deg, 1)
    return _ss(hc.get('cover_lo', 0.55), hc.get('cover_hi', 0.9), cov)


def paint_shell(sh, body, hc, hide, P, rgb, log, G=None):
    """vertex colours: body texture at the seam (verts shared with visible faces), skin below the painted hairline, short dark hair
    above it, soft fade between"""
    me = sh.data; nv = len(me.vertices)
    Q = np.zeros(nv * 3); me.vertices.foreach_get('co', Q); Q = Q.reshape(-1, 3)
    crgb, _ = _vert_rgb(sh)            # body texture through the copied UVs
    x, y, z = Q.T; cy = hc['ell_c'][1]
    az = np.arctan2(x, -(y - cy)); zhl = np.array([_pl(hc['hl'], a) for a in az])
    pal = _palette(body)
    skin = np.array(hc['skin_rgb'] or pal['skin'], float)
    hair = np.array(hc['hair_rgb'], float)
    rng = np.random.default_rng(3)
    nz = (rng.random(nv) - 0.5) * 2 * hc['noise']
    m = _ss(-hc['fade'], hc['fade'] * 0.5, z - zhl)        # 0 skin .. 1 hair
    stub = _ss(-hc['fade'] * 2.2, -hc['fade'] * 0.3, z - zhl) * 0.35    # trimmed edge: skin darkened toward the hairline
    if G is not None:      # (P13) dark only under the hair layer; a faint shadow just outside it
        m = _cover(sh, G, hc); stub = np.zeros(nv); log['cover_frac'] = round(float(m.mean()), 3)
        if hc.get('side_hl'):   # (P13c) sides/back: one smooth painted hairline (hugs the ear top) instead of the ragged cover edge
            sh_ = np.array([_pl(hc['side_hl'], a) for a in az]); sd = _ss(0.75, 0.95, np.abs(az))
            band = _ss(sh_ - 0.0015, sh_ + 0.0035, z)
            m = m * (1 - sd) + np.maximum(m * band, 0.92 * band) * sd
    sk = skin * (1 - stub[:, None] * np.array([0.55, 0.6, 0.62]))
    col = sk * (1 - m[:, None]) + hair * (1 + nz[:, None]) * m[:, None]
    ax = np.abs(x); bt = hc['brow_t'] * np.clip(1.15 - (ax - 0.012) / 0.05, 0.35, 1.0)
    bz = hc['brow_z'] - 0.0015 + 0.003 * np.sin(np.clip((ax - 0.008) / 0.055, 0, 1) * math.pi)   # arch
    brow = _ss(0.006, 0.012, ax) * (1 - _ss(0.058, 0.066, ax)) * (1 - _ss(bz + bt - 0.001, bz + bt + 0.001, z)) * _ss(1.46, 1.47, z) * (y < -0.05)
    if hc.get('brow_tex'): brow = brow * 0.0      # (P13) brows are painted per texel after the bake (_brow_tex)
    col = col * (1 - brow[:, None]) + np.array(hc['brow_rgb'])[None, :] * brow[:, None]
    # seam: verts on visible body faces keep the body texture exactly, blend over hc['seam']
    PB = P; vis = ~hide
    kd = KDTree(int(vis.sum())); idx = np.where(vis)[0]
    for k, i in enumerate(idx): kd.insert(PB[i], k)
    kd.balance()
    # boundary of the shell = verts whose nearest body vertex is visible (distance ~0)
    bnd = []
    for i in range(nv):
        co, k, d = kd.find(V3(Q[i]))
        if d < 1e-5: bnd.append(i)
    bnd = np.array(bnd, int); log['shell_seam_verts'] = int(len(bnd))
    kb = KDTree(len(bnd))
    for k, i in enumerate(bnd): kb.insert(Q[i], k)
    kb.balance()
    if hc.get('skin_diffuse'):
        # (P13) skin = the body's own skin colours at the seam diffused across the shell (no flat palette patch / colour edge)
        sb = bnd[(crgb[bnd].mean(1) > hc.get('skin_seed_min', 105)) & (crgb[bnd, 0] > crgb[bnd, 2] + 15)]   # (P13c: 80 = the seam's
        # own darker skin too, else the repainted temple/cheek read as a pale patch next to the scan's baked hair shadow)
        E = np.array([[e.vertices[0], e.vertices[1]] for e in me.edges]); deg = np.bincount(E.ravel(), minlength=nv).astype(float)
        D = np.tile(np.median(crgb[sb], 0), (nv, 1)); D[sb] = crgb[sb]
        for it in range(1500):
            acc = np.zeros((nv, 3)); np.add.at(acc, E[:, 0], D[E[:, 1]]); np.add.at(acc, E[:, 1], D[E[:, 0]])
            D = acc / np.maximum(deg, 1)[:, None]; D[sb] = crgb[sb]
        col = col + (D * hc.get('skin_gain', 1.0) - skin[None, :]) * (1 - m[:, None])
        log['skin_diffuse_seeds'] = int(len(sb))
    ws = np.zeros(nv); seamc = np.zeros((nv, 3))
    for i in range(nv):
        co, k, d = kb.find(V3(Q[i]))
        ws[i] = 1 - _ss(0, hc['seam'], np.array([d]))[0]; seamc[i] = crgb[bnd[k]]
    # only blend toward the body where the body is skin there (dark leftovers e.g. brows: keep our colour)
    ws = ws * _ss(90, 110, seamc.mean(1))     # dark body texels at the seam (brows, eye corners): keep our paint
    col = col * (1 - ws[:, None]) + seamc * ws[:, None]
    col = np.clip(col / 255, 0, 1) ** 2.2
    ca = me.color_attributes.new('hc', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', np.c_[col, m * (1 - ws)].ravel().astype(np.float32))     # alpha: painted-hair amount (streak noise in the bake)
    log['paint'] = dict(skin=skin.round(1).tolist(), hair=hair.tolist())


def curls(G, sh, hc, log):
    """G (the poofy graft, hair faces only) cut at hc['cut'] and compressed toward the scalp shell"""
    me = G.data; rgbG, _ = _vert_rgb(G); lum = rgbG.mean(1)
    P = np.array([v.co[:] for v in me.vertices]); cy = hc['ell_c'][1]
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    kill = []
    for f in bm.faces:
        idx = [v.index for v in f.verts]; c = P[idx].mean(0); l = lum[idx].mean()
        az = math.atan2(c[0], -(c[1] - cy))
        chroma = (rgbG[idx, 0] - rgbG[idx, 2]).mean()
        if (l > 85 and chroma > 12) or c[2] < _pl(hc['cut'], az) + _cutn(az, c[0], hc): kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # islands
    bm.faces.ensure_lookup_table(); seen = set(); small = []
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; comp = []; seen.add(f.index)
        while st:
            g = st.pop(); comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); st.append(h)
        if len(comp) < hc.get('island_min', 200): small += comp
    bmesh.ops.delete(bm, geom=small, context='FACES_ONLY'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    if hc.get('edge_clean'):     # (P13c) side/back hair edge: erode ragged peninsula faces, then smooth the open edge along itself
        ec = hc['edge_clean']; side = lambda co: abs(math.atan2(co[0], -(co[1] - cy))) > ec['az'] and co[2] < ec['zmax']
        top = lambda co: co[2] > ec.get('top_z', 9.0)      # quiff tips: open edges smoothed (spikes contract/round), no erosion
        ndel = 0
        for it in range(ec['erode']):
            pen = [f for f in bm.faces if sum(e.is_boundary for e in f.edges) >= 2 and side(f.calc_center_median())]
            if not pen: break
            ndel += len(pen); bmesh.ops.delete(bm, geom=pen, context='FACES_ONLY')
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bm.verts.ensure_lookup_table(); Pb = np.array([v.co[:] for v in bm.verts])
        nb = {}
        for v in bm.verts:
            if v.is_boundary and (side(v.co) or top(v.co)):
                js = [e.other_vert(v).index for e in v.link_edges if e.is_boundary]
                if len(js) == 2: nb[v.index] = js
        ii = np.array(list(nb), int); jj = np.array([nb[i] for i in ii], int).reshape(-1, 2)
        for it in range(ec['smooth']):
            if len(ii): Pb[ii] = 0.5 * Pb[ii] + 0.25 * (Pb[jj[:, 0]] + Pb[jj[:, 1]])
        for i in ii: bm.verts[i].co = V3(Pb[i])
        log['edge_clean'] = dict(eroded=ndel, smoothed=int(len(ii)))
    bm.verts.ensure_lookup_table()
    P = np.array([v.co[:] for v in bm.verts]); nv = len(P)
    E = np.array([[e.verts[0].index, e.verts[1].index] for e in bm.edges])
    # scalp radius along each vertex's ray from the skull centre
    bms = bmesh.new(); bms.from_mesh(sh.data); bvh = BVHTree.FromBMesh(bms)
    C = np.array(hc['ell_c']); U = P - C; r = np.linalg.norm(U, axis=1); U = U / r[:, None]
    rs = np.zeros(nv)
    e = ell_e(P, hc); rs_ell = r / e
    for i in range(nv):
        hit = bvh.ray_cast(V3(C + U[i] * (r[i] + 0.08)), V3(-U[i]), 0.2)[0]
        rs[i] = (hit - V3(C)).length if hit is not None else rs_ell[i]
    bms.free()
    h = r - rs
    deg = np.bincount(E.ravel(), minlength=nv).astype(float); H = h.copy()
    for it in range(hc['env_iter']):
        acc = np.zeros(nv); np.add.at(acc, E[:, 0], H[E[:, 1]]); np.add.at(acc, E[:, 1], H[E[:, 0]])
        H = 0.5 * H + 0.5 * acc / np.maximum(deg, 1)
    det = np.clip(h - H, -hc['dclip'], hc['dclip'])
    z = P[:, 2]; az = np.arctan2(P[:, 0], -(P[:, 1] - cy)); zc = np.array([_pl(hc['cut'], a) + _cutn(a, xx, hc) for a, xx in zip(az, P[:, 0])])
    zh = np.array([_pl(hc['hl'], a) for a in az])
    # thinner at the sides/back toward the hairline, full on top
    reg = 0.45 + 0.55 * _ss(0.0, 0.06, z - zh)
    T = hc['tlen'] * reg
    Hn = T * (1 - np.exp(-np.maximum(H, 0) / T))
    hn = Hn + hc['detail'] * det
    if not hc.get('compress', True): hn = h.copy()     # (P13) keep the source's own length/shape
    if hc.get('spike'):      # (P13c) sharp quiff tips: thin tips standing far above the local envelope are pulled down (soft knee)
        sk, sg, szz = hc['spike']; d = hn - H; over = np.maximum(d - sk, 0) * (z > szz)
        hn = hn - over * (1 - sg); log['spike'] = dict(n=int((over > 0).sum()), max_mm=round(float(over.max() * 1000), 1))
    ramp = _ss(0.0, 0.014, z - zc)
    if hc.get('front_notuck'):   # (P13c) fringe strand tips over the forehead: no tuck into the skin (that left a dark fleck)
        fz = hc['front_notuck']; fnt = (np.abs(az) < 0.75) & (z < fz)
        ramp = np.where(fnt, 1.0, ramp)
    hn = np.maximum(hn, 0.0015) * ramp - hc['tuck'] * (1 - ramp)
    Pn = C + U * (rs + hn)[:, None]
    # open edges + 2 rings: into the scalp
    ring = {v.index: 0 for v in bm.verts if v.is_boundary}; fr = list(ring)
    for rr in (1, 2):
        nx = []
        for i in fr:
            for ed in bm.verts[i].link_edges:
                j = ed.other_vert(bm.verts[i]).index
                if j not in ring: ring[j] = rr; nx.append(j)
        fr = nx
    wr = {0: 1.0, 1: 0.6, 2: 0.25}
    for i, rr in ring.items():
        if hc.get('front_notuck') and fnt[i]: continue
        tgt = C + U[i] * (rs[i] - hc['tuck']); Pn[i] = Pn[i] * (1 - wr[rr]) + tgt * wr[rr]
    if hc.get('tip_blunt'):    # (P13c) sharp quiff tips (closed thin flakes): verts far from their neighbours' mean retract toward it
        tz, thr, nit = hc['tip_blunt']; nmv = 0
        for it in range(nit):
            acc = np.zeros_like(Pn); np.add.at(acc, E[:, 0], Pn[E[:, 1]]); np.add.at(acc, E[:, 1], Pn[E[:, 0]])
            Lp = acc / np.maximum(deg, 1)[:, None] - Pn; mag = np.linalg.norm(Lp, axis=1)
            sel = (Pn[:, 2] > tz) & (mag > thr); nmv = max(nmv, int(sel.sum()))
            Pn[sel] += 0.6 * Lp[sel]
        log['tip_blunt'] = nmv
    for i, v in enumerate(bm.verts): v.co = V3(Pn[i])
    bm.to_mesh(me); bm.free(); me.update()
    log['curls'] = dict(verts=nv, h_pct=np.percentile(h, [5, 50, 95]).round(4).tolist(), hn_pct=np.percentile(hn, [5, 50, 95]).round(4).tolist())
    return G


def weights_from(dst, src):
    """dst vertex groups = nearest src vertex's"""
    ps = np.array([v.co[:] for v in src.data.vertices]); kd = KDTree(len(ps))
    for i, p in enumerate(ps): kd.insert(p, i)
    kd.balance()
    for g in list(dst.vertex_groups): dst.vertex_groups.remove(g)
    names = {g.index: g.name for g in src.vertex_groups}; grp = {}
    for v in dst.data.vertices:
        j = kd.find(v.co)[1]
        for ge in src.data.vertices[j].groups:
            if ge.weight < 1e-4: continue
            nm = names[ge.group]
            if nm not in grp: grp[nm] = dst.vertex_groups.new(name=nm)
            grp[nm].add([v.index], ge.weight, 'REPLACE')


def bake_joined(sh, G, hc, name):
    """join shell (vertex colours) + curls (G texture), one UV + one texture"""
    gimg = None
    for nd in G.data.materials[0].node_tree.nodes:
        if nd.type == 'TEX_IMAGE': gimg = nd.image
    # flag attribute: 1 on shell
    for ob, f in ((sh, 1.0), (G, 0.0)):
        if 'hc' not in ob.data.color_attributes:
            ca = ob.data.color_attributes.new('hc', 'FLOAT_COLOR', 'POINT')
            ca.data.foreach_set('color', np.zeros(len(ob.data.vertices) * 4, np.float32))
        fa = ob.data.attributes.new('isshell', 'FLOAT', 'POINT'); fa.data.foreach_set('value', np.full(len(ob.data.vertices), f, np.float32))
        ob.data.uv_layers.active.name = 'src'
    sh.data.materials.clear(); G.data.materials.clear()
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']; bsdf.inputs['Roughness'].default_value = 0.85; out = nt.nodes['Material Output']
    sh.data.materials.append(mat); G.data.materials.append(mat)
    for o in bpy.context.scene.objects: o.select_set(False)
    sh.select_set(True); G.select_set(True); bpy.context.view_layer.objects.active = G
    for o in (sh, G):
        for m in list(o.modifiers): o.modifiers.remove(m)
    bpy.ops.object.join(); J = bpy.context.view_layer.objects.active; J.name = name; J.data.name = name
    me = J.data; nuv = me.uv_layers.new(name='bake'); me.uv_layers.active = nuv
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.002); bpy.ops.object.mode_set(mode='OBJECT')
    img = bpy.data.images.new(name + '_tex', hc['tex'], hc['tex'], alpha=False)
    uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'src'
    stx = nt.nodes.new('ShaderNodeTexImage'); stx.image = gimg
    gain = nt.nodes.new('ShaderNodeMix'); gain.data_type = 'RGBA'; gain.blend_type = 'MULTIPLY'; gain.inputs['Factor'].default_value = 1.0
    gain.inputs[7].default_value = (*hc['gain'], 1)
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'hc'
    fl = nt.nodes.new('ShaderNodeAttribute'); fl.attribute_name = 'isshell'
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    em = nt.nodes.new('ShaderNodeEmission'); tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; nt.nodes.active = tx
    L = nt.links.new
    L(uvn.outputs['UV'], stx.inputs['Vector']); L(stx.outputs['Color'], gain.inputs[6]); L(gain.outputs[2], mx.inputs[6])
    # painted short hair: strand-like streaks (noise stretched along z, object space) scaled by the vertex alpha
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (hc['streak'][0], hc['streak'][0], hc['streak'][1])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 4.0
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
    mr.inputs['To Min'].default_value = 1 - hc['streak'][2]; mr.inputs['To Max'].default_value = 1 + hc['streak'][2]
    one = nt.nodes.new('ShaderNodeMix'); one.data_type = 'FLOAT'; one.inputs[2].default_value = 1.0
    vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'
    L(tc.outputs['Object'], mp.inputs['Vector']); L(mp.outputs['Vector'], nz.inputs['Vector']); L(nz.outputs['Fac'], mr.inputs['Value'])
    L(vc.outputs['Alpha'], one.inputs['Factor']); L(mr.outputs['Result'], one.inputs[3])
    L(vc.outputs['Color'], vm.inputs[0]); L(one.outputs[0], vm.inputs['Scale'])
    L(vm.outputs['Vector'], mx.inputs[7]); L(fl.outputs['Fac'], mx.inputs['Factor']); L(mx.outputs[2], em.inputs['Color']); L(em.outputs[0], out.inputs['Surface'])
    sc = bpy.context.scene; eng = sc.render.engine; sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.device = 'CPU'; sc.render.bake.margin = 8
    bpy.ops.object.bake(type='EMIT')
    if hc.get('brow_tex'): _brow_tex(nt, tx, img, em, tc, fl, mx, hc)
    if hc.get('hairzone'): _hairzone_tex(nt, tx, img, em, tc, fl, mx, hc, ob=J)
    sc.render.engine = eng
    for nd in (uvn, stx, gain, vc, fl, mx, em, tc, mp, nz, mr, one, vm): nt.nodes.remove(nd)
    L(tx.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], out.inputs['Surface'])
    me.uv_layers.remove(me.uv_layers['src']); me.uv_layers['bake'].name = 'UVMap'
    if hc.get('shell_matte'):     # (P13c) shell faces (skin/scalp) matte like the body (glTF specular 0, rough 1): the default
        # Principled specular made the repainted skin read as a pale patch next to the body in Godot/three; hair keeps a low sheen
        sp, rg = hc['shell_matte']; bsdf.inputs['Specular IOR Level'].default_value = sp; bsdf.inputs['Roughness'].default_value = rg
        m2 = mat.copy(); m2.name = name + '_skin'; b2 = m2.node_tree.nodes['Principled BSDF']
        b2.inputs['Specular IOR Level'].default_value = 0.0; b2.inputs['Roughness'].default_value = 1.0
        me.materials.append(m2); fl_ = np.zeros(len(me.vertices)); me.attributes['isshell'].data.foreach_get('value', fl_)
        mi = np.array([1 if fl_[list(pg.vertices)].min() > 0.5 else 0 for pg in me.polygons], np.int32)
        me.polygons.foreach_set('material_index', mi)
    me.color_attributes.remove(me.color_attributes['hc']); me.attributes.remove(me.attributes['isshell'])
    img.pack()
    return J


def _brow_tex(nt, tx, img, em, tc, fl, mx, hc):
    """(P13) natural brows painted per texel: bake object position + shell flag, draw a tapered arched brow (lighter than the
    hair, soft edge, fine stroke variation) over the baked texture"""
    W = img.size[0]; L = nt.links.new; bt = hc['brow_tex']
    def bake_to(sock):
        im = bpy.data.images.new('tmp_bake', W, W, alpha=False, float_buffer=True); tx.image = im
        for l in list(em.inputs['Color'].links): nt.links.remove(l)
        L(sock, em.inputs['Color']); bpy.ops.object.bake(type='EMIT')
        a = np.zeros(W * W * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(W, W, 4)
    off = nt.nodes.new('ShaderNodeVectorMath'); off.operation = 'ADD'; off.inputs[1].default_value = (1.0, 1.0, 0.0)
    L(tc.outputs['Object'], off.inputs[0])
    pos = bake_to(off.outputs['Vector'])[:, :, :3] - np.array([1.0, 1.0, 0.0])
    shf = bake_to(fl.outputs['Fac'])[:, :, 0]
    nt.nodes.remove(off); tx.image = img
    for l in list(em.inputs['Color'].links): nt.links.remove(l)
    L(mx.outputs[2], em.inputs['Color'])
    x, y, z = pos[:, :, 0], pos[:, :, 1], pos[:, :, 2]; ax = np.abs(x)
    u = (ax - bt['x0']) / (bt['x1'] - bt['x0']); uc = np.clip(u, 0, 1)
    zc = bt['zc'] + bt['arch'] * np.sin(np.pi * np.clip(uc * 1.15, 0, 1)) + bt['tilt'] * uc
    th = bt['t'] * (1.0 - 0.5 * uc ** 1.5) * (0.75 + 0.25 * _ss(-0.02, 0.12, u))
    d = np.abs(z - zc) - th / 2
    m = 1 - _ss(-0.0006, 0.0008, d)
    m = m * _ss(-0.04, 0.06, u) * (1 - _ss(0.9, 1.04, u)) * (y < -0.045) * (shf > 0.5)
    stroke = 0.86 + 0.14 * np.sin(z * 5200 + 2.5 * np.sin(ax * 180)) * np.sin(ax * 700 + 1.3)    # fine hair strokes along the brow
    a = (m * bt['a'] * stroke)[:, :, None]
    px = np.zeros(W * W * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(W, W, 4)
    px[:, :, :3] = px[:, :, :3] * (1 - a) + (np.array(bt['rgb']) / 255.0)[None, None, :] * a
    img.pixels.foreach_set(px.ravel()); print('BROW texels', int((m > 0.5).sum()), flush=True)


def _poly_sd(Y, Z, poly):
    """signed distance (m, + inside) of points (Y, Z) to a closed polygon [(y, z), ...]"""
    Pq = np.array(poly, float); A = Pq; B = np.roll(Pq, -1, 0)
    d = np.full(Y.shape, np.inf); inside = np.zeros(Y.shape, bool)
    for (ay, az_), (by, bz) in zip(A, B):
        ey, ez = by - ay, bz - az_; L2 = ey * ey + ez * ez
        t = np.clip(((Y - ay) * ey + (Z - az_) * ez) / max(L2, 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(Y - ay - t * ey, Z - az_ - t * ez))
        c = ((az_ > Z) != (bz > Z)) & (Y < (by - ay) * (Z - az_) / np.where(bz - az_ == 0, 1e-12, bz - az_) + ay)
        inside ^= c
    return np.where(inside, d, -d)


def hairzone_mask(pos, shf, hc):
    """(charlie_hair_color 2026-11-28) per-texel 0..1: shell scalp that is hair on the real head (inputs/charlie_youtube_interview.png,
    rna_band*.png) but was painted skin: temple, short sideburn in front of the ear, above + behind the ear, nape under the graft edge.
    The scan's old sideburn/temple hair relief (kept by earfix/cheekfix, TRIM_FIX) lies in this zone -> read as beige hair."""
    z_ = hc['hairzone']; x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]; ax = np.abs(x)
    yy = y + np.where(x > 0, z_.get('dy_l', 0.0), z_.get('dy_r', 0.0))      # per-side ear offset (asymmetric scan)
    wob = z_['wobble'] * (0.6 * np.sin(z * 2300 + 1.1) + 0.4 * np.sin(yy * 3100 + 0.3))   # fine irregular hairline, not a ruled edge
    if z_.get('strand'):    # (round 2) instead of the fine sine sawtooth: slow wander + pseudo-random hair strokes along the edge
        wob = z_['wobble'] * (0.6 * np.sin(z * 330 + 1.1) + 0.4 * np.sin(yy * 790 + 0.3))
        k = np.floor((z - 0.5 * yy + 0.2) / z_['strand'][0]); r = np.modf(np.abs(np.sin(k * 78.233 + 1.7) * 43758.5453))[0]
        wob = wob - z_['strand'][1] * r ** 2
    sd = _poly_sd(yy, z, z_['poly']) + wob
    m = _ss(-z_['soft'], z_['soft'], sd)
    # sideburn (in front of the ear, yy < sb_y): its bottom fades out over soft_sb (the polygon reaches a little lower)
    m = m * np.where(yy < z_['sb_y'], _ss(z_['sb_z'] - z_['soft_sb'], z_['sb_z'] + z_['soft_sb'], z + wob), 1.0)
    ear = _poly_sd(yy, z, z_['ear'])
    m = m * (1 - _ss(-0.0008, 0.0008, ear))                                # never on the ear
    side = np.maximum(_ss(z_['ax'][0], z_['ax'][1], ax), _ss(0.045, 0.06, yy))    # sides only (+ the back of the head)
    m = m * side
    if z_.get('front'):     # (charlie_hair_color round 2) FRONT hairline: forehead + forehead corners above a photo hairline z(|x|)
        m = np.maximum(m, front_mask(pos, z_['front']))
    if z_.get('ledge'):     # (round 3) geometric: the protruding temple/sideburn plateau above the measured ledge = hair (never the ear);
        lh, lf = ledge_mask(pos, z_['ledge'], both=True)     # the flush skin below it (round 1's painted sideburn tab) = skin
        m = np.maximum(m * (1 - lf), lh * (1 - _ss(-0.0008, 0.0008, ear)))
    return m * (shf > 0.5)


def ledge_mask(pos, lg, both=False):
    """(charlie_hair_color round 3, 2026-12-02) per-texel 0..1: shell above the geometric lift-off line lg['l'|'r'] = [(az_deg, z_base, r_base)]
    (the base of the outward ledge where the hair volume stands off the face skin, measured from the surface). The edge sits dz above
    the base (the step face itself is hair); at the front/back ends of the measured span it rises by lg['rise'] (no colour blend:
    the hairline curves up into the front hairline / stops at the ear)."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    az = np.degrees(np.arctan2(np.abs(x), -(y - lg['cy'])))
    out = np.zeros(z.shape); flush = np.zeros(z.shape)
    for side, sel in (('l', x > 0), ('r', x <= 0)):
        t = np.array(lg[side], float); zb = np.interp(az, t[:, 0], t[:, 1])
        k = _ss(lg['a_front'][0], lg['a_front'][1], az) * (1 - _ss(lg['a_back'][0], lg['a_back'][1], az))
        ze = zb + lg['dz'] + (1 - k) * lg['rise']
        m = _ss(-lg['soft'], lg['soft'], z - ze)
        if lg.get('shelf'):   # the ledge underside (a near-horizontal shelf, normal down) below z_base: hair where it stands out
            rb = np.interp(az, t[:, 0], t[:, 2]); r = np.hypot(x, y - lg['cy'])    # past the base radius (face skin below it)
            m = np.maximum(m, _ss(-lg['soft'], lg['soft'], r - rb - lg['shelf'][1]) * (z > zb - lg['shelf'][0]) * (k > 0.5))
        span = (az > t[0, 0] - 2) * (az < t[-1, 0] + 2)
        out = np.where(sel, m * span, out)
        # flush skin under the lift-off line in the full-strength span (k): continuous with the face, below the ledge
        flush = np.where(sel, (1 - m) * k * (z < zb + 0.002) * (z > zb - lg.get('flush_dz', 0.04)) * span, flush)
    return (out, flush) if both else out


def front_mask(pos, fr):
    """(charlie_hair_color round 2, 2026-11-28) per-texel 0..1 above the front hairline fr['hl'] = [(|x|, z), ...] (photo:
    brow->hairline ~0.8x brow->nose base = the graft's fringe edge at the centre, rounded down at the forehead corners into the side
    hairzone poly). Replaces the ray-cast cover edge there (a soft beige L 60-120 gradient, and skin-painted shell slivers poking out
    under the fringe). Only on the front of the head (y < fr['y'] ...), never below fr['zmin'] (brows / real forehead)."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]; ax = np.abs(x)
    hl = np.array(fr['hl'], float); zf = np.interp(ax, hl[:, 0], hl[:, 1])
    # irregular, not ruled: slow wander (~1-2 cm) + fine hair strokes (pseudo-random length per ~0.6 mm strand) reaching down
    wob = fr['wobble'] * (0.6 * np.sin(x * 330 + 0.4) + 0.4 * np.sin(x * 790 + 2.2))
    k = np.floor((x + 0.2) / fr['strand'][0]); r = np.modf(np.abs(np.sin(k * 12.9898 + 4.1) * 43758.5453))[0]
    m = _ss(-fr['soft'], fr['soft'], z - zf + wob + fr['strand'][1] * r ** 2)
    return m * (1 - _ss(fr['y'][0], fr['y'][1], y)) * (z > fr['zmin'])


def _hairzone_tex(nt, tx, img, em, tc, fl, mx, hc, ob=None):
    """(charlie_hair_color) paint the hair zone (hairzone_mask) on the baked shell texels: measured shell-hair colour + strand streaks"""
    W = img.size[0]; L = nt.links.new
    def bake_to(sock):
        im = bpy.data.images.new('tmp_bake', W, W, alpha=False, float_buffer=True); tx.image = im
        for l in list(em.inputs['Color'].links): nt.links.remove(l)
        L(sock, em.inputs['Color']); bpy.ops.object.bake(type='EMIT')
        a = np.zeros(W * W * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(W, W, 4)
    off = nt.nodes.new('ShaderNodeVectorMath'); off.operation = 'ADD'; off.inputs[1].default_value = (1.0, 1.0, 0.0)
    L(tc.outputs['Object'], off.inputs[0])
    pos = bake_to(off.outputs['Vector'])[:, :, :3] - np.array([1.0, 1.0, 0.0])
    shf = bake_to(fl.outputs['Fac'])[:, :, 0]
    nt.nodes.remove(off); tx.image = img
    for l in list(em.inputs['Color'].links): nt.links.remove(l)
    L(mx.outputs[2], em.inputs['Color'])
    px = np.zeros(W * W * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(W, W, 4)
    extra = face_ledge_mask(ob, W, pos, hc) if (ob is not None and hc['hairzone'].get('ledge')) else None
    px[:, :, :3], n = hairzone_paint(px[:, :, :3], pos, shf, hc, extra=extra)
    img.pixels.foreach_set(px.ravel()); print('HAIRZONE texels', n, flush=True)


def face_ledge_mask(ob, W, pos, hc):
    """(charlie_hair_color round 3) per-texel 0/1 from the FACES (not the one baked position per texel): the scan's folded layers share
    UV texels (an inner temple-skin layer ~14 mm under the protruding plateau maps onto the same texels as the plateau), so the
    position bake paints those texels by whichever layer baked last. Every shell triangle classified hair by ledge_mask (any of its
    corners) marks the texels its UV triangle covers, if the texel's baked position is within 25 mm (the same local fold, never a
    far-away face)."""
    me = ob.data; me.calc_loop_triangles(); nt_ = len(me.loop_triangles)
    tl = np.zeros(nt_ * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(-1, 3)
    tv = np.zeros(nt_ * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); tv = tv.reshape(-1, 3)
    nv = len(me.vertices); co = np.zeros(nv * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    uv = np.zeros(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    sh = np.ones(nv)
    if 'isshell' in me.attributes: me.attributes['isshell'].data.foreach_get('value', sh)
    else:   # (exported glb: shell = faces with the _skin material)
        ski = [i for i, m in enumerate(me.materials) if m and '_skin' in m.name]; pm = np.zeros(len(me.polygons), np.int32)
        me.polygons.foreach_get('material_index', pm); tp = np.zeros(nt_, np.int32); me.loop_triangles.foreach_get('polygon_index', tp)
        sh = None; tsh = np.isin(pm[tp], ski)
    if sh is not None: tsh = sh[tv].min(1) > 0.5
    lg = hc['hairzone']['ledge']; P = co[tv]                                  # (T, 3, 3)
    lm = ledge_mask(P.reshape(-1, 3), lg).reshape(-1, 3).max(1)
    sel = tsh & (lm > 0.5); P = P[sel]; U = uv[tl[sel]] * W - 0.5; cen = P.mean(1)
    out = np.zeros((W, W)); hit = 0
    lo = np.floor(U.min(1)).astype(int); hi = np.ceil(U.max(1)).astype(int); span = np.clip(hi - lo, 0, 8)
    for dy in range(9):
        for dx in range(9):
            ok = (dx <= span[:, 0]) & (dy <= span[:, 1]); qx = lo[:, 0] + dx; qy = lo[:, 1] + dy
            # point-in-triangle with a half-texel tolerance (barycentric in texel units)
            a, b, c = U[:, 0], U[:, 1], U[:, 2]; q = np.c_[qx, qy].astype(float)
            def ed(p0, p1):
                e = p1 - p0; n_ = np.hypot(e[:, 0], e[:, 1]) + 1e-9; return (e[:, 0] * (q[:, 1] - p0[:, 1]) - e[:, 1] * (q[:, 0] - p0[:, 0])) / n_
            s0, s1, s2 = ed(a, b), ed(b, c), ed(c, a); sg = np.sign(s0 + s1 + s2 + 1e-12)
            inside = (s0 * sg > -0.5) & (s1 * sg > -0.5) & (s2 * sg > -0.5)
            m = ok & inside & (qx >= 0) & (qx < W) & (qy >= 0) & (qy < W)
            near = np.linalg.norm(pos[qy[m], qx[m]] - cen[m], axis=1) < 0.025
            out[qy[m][near], qx[m][near]] = 1.0; hit += int(near.sum())
    print('HAIRZONE face_ledge tris', int(sel.sum()), 'texel hits', hit, 'texels', int(out.sum()), flush=True)
    return out


def hairzone_paint(rgb, pos, shf, hc, extra=None):
    """rgb: (H, W, 3) stored sRGB 0..1 texels; returns (painted rgb, #texels > .5). Hair = hc['hairzone']['rgb'] (the shell's own painted
    short hair / graft median) with fine strands running back-and-down (sideburn flow)"""
    z_ = hc['hairzone']; m = hairzone_mask(pos, shf, hc)
    if extra is not None: m = np.maximum(m, extra * (shf > 0.5))      # (round 3) face_ledge_mask: folded layers sharing texels
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    u = z * 0.85 - y * 0.5                                                 # across the strands
    st = 1 + z_['streak'] * (0.55 * np.sin(u * 2300 + 3 * np.sin(y * 260)) + 0.45 * np.sin(u * 5100 + 1.7 + 2 * np.sin(z * 410))) \
        * (0.55 + 0.45 * np.sin(y * 310 + z * 170 + 0.8))      # strand contrast varies (no regular corduroy)
    hair = (np.array(z_['rgb']) / 255.0)[None, None, :] * st[..., None]
    a = m[..., None]
    out = rgb * (1 - a) + hair * a
    if z_.get('graft_fix'):  # (round 2) the few light/warm graft texels on the fringe lock edges (L > lmax, R > B): graft median
        gf = z_['graft_fix']; L = rgb.mean(-1) * 255; warm = (rgb[..., 0] - rgb[..., 2]) * 255 > gf['warm']
        g = (shf < 0.5) & np.isfinite(pos).all(-1) & (pos[..., 2] > 1.3)
        bad = g & (L > gf['lmax']) & warm & (y < gf['ymax'])
        med = np.median(rgb[g & (L < gf['lmax'])], 0) if (g & (L < gf['lmax'])).any() else np.array(z_['rgb']) / 255.0
        out[bad] = med; print('HAIRZONE graft_fix texels', int(bad.sum()), 'median', (med * 255).round(1).tolist(), flush=True)
    return out, int((m > 0.5).sum())


def build_trim(body, arm, G0, var, hc=None, log=None):
    hc = {**TDEF, **VAR[var], **(hc or {})}; log = log if log is not None else {}
    name = 'hair_hatless_' + var
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    G = G0.copy(); G.data = G0.data.copy(); bpy.context.scene.collection.objects.link(G)
    for m in list(G.modifiers): G.modifiers.remove(m)
    G.parent = None
    hide, cw, P, rgb = trim_hide(body, hc)
    sh = build_shell(body, arm, hc, hide, cw, P, rgb, log)
    if hc.get('cover'):     # (P13) paint the scalp dark only where the hair layer covers it -> needs the curls first
        curls(G, sh, hc, log); paint_shell(sh, body, hc, hide, P, rgb, log, G)
    else:
        paint_shell(sh, body, hc, hide, P, rgb, log)
        curls(G, sh, hc, log)
    if len(G.data.polygons) > hc['tris']:
        for o in bpy.context.scene.objects: o.select_set(False)
        G.select_set(True); bpy.context.view_layer.objects.active = G
        dc = G.modifiers.new('dc', 'DECIMATE'); dc.ratio = hc['tris'] / len(G.data.polygons); bpy.ops.object.modifier_apply(modifier='dc')
    weights_from(G, sh)
    J = bake_joined(sh, G, hc, name)
    J.parent = arm; md = J.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    if 'hide_body_verts' in J: del J['hide_body_verts']
    J['hide_body_verts'] = _hide_keys(P, hide)
    log['trim_' + var] = dict(hide=int(hide.sum()), tris=len(J.data.polygons))
    print('TRIM', var, json.dumps(log), flush=True)
    return J



def build(body, arm, hc=None, log=None):
    """cfg 'hatless_hair': {} -> graft (default); {'mode': 'proc'} -> procedural curls"""
    hc = hc or {}; log = log if log is not None else {}
    if hc.get('mode', 'graft') == 'proc':
        return build_proc(body, arm, hc, log)
    hc = {**GDEF, **hc}
    ob = build_graft(body, arm, hc, log)
    P = _skin_hair(ob, arm)
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    log['hair_hatless'] = dict(mode='graft', src=os.path.relpath(hc['src'], RAW), verts=len(P), tris=len(ob.data.polygons),
                               bbox=[P.min(0).round(4).tolist(), P.max(0).round(4).tolist()],
                               over_eyes_verts=int(((z < 1.497) & (y < -0.085) & (np.abs(x) < 0.075)).sum()))
    print('HAIR', json.dumps({k: v for k, v in log.items() if k != 'rim_z'}), flush=True)
    TRIMS[:] = [build_trim(body, arm, ob, v, hc.get('trim', {}).get(v), log) for v in hc.get('trims', []) if 'src' not in VAR[v]]
    # (charlie_hair_p13) variants with their own graft source (VAR[v]['src']): graft that head the same way, then trim it
    for v in hc.get('trims', []):
        if 'src' not in VAR[v]: continue
        ob.name = 'hair_hatless__keep'
        G2 = build_graft(body, arm, {**hc, 'src': VAR[v]['src'], **VAR[v].get('graft', {}), **hc.get('trim', {}).get(v, {}).get('graft', {})}, log)
        G2.name = 'hair_src_' + v; ob.name = 'hair_hatless'; ob.data.name = 'hair_hatless'
        TRIMS.append(build_trim(body, arm, G2, v, hc.get('trim', {}).get(v), log))
        me2 = G2.data; bpy.data.objects.remove(G2, do_unlink=True); bpy.data.meshes.remove(me2)
    return ob


TRIMS = []   # trim variant objects of the last build() (exported next to hair_hatless)



def export(cfg, arm, body, hair):
    for o in bpy.context.scene.objects: o.select_set(o in (arm, body, hair) or o in TRIMS)
    bpy.ops.export_scene.gltf(filepath=cfg['out'], export_format='GLB', use_selection=True, export_animations=False,
                              export_skins=True, export_yup=True, export_apply=False, export_extras=True,
                              export_image_format='JPEG' if cfg.get('jpeg') else 'AUTO', export_jpeg_quality=92)


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    cfg = json.load(open(a[0]))
    bpy.ops.wm.open_mainfile(filepath=cfg['out_blend'])
    body = bpy.data.objects['body']; arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    log = {}
    if os.environ.get('HAIR_TRIMS') is not None:     # preview a subset, e.g. HAIR_TRIMS=P13 (never for the export)
        cfg.setdefault('hatless_hair', {})['trims'] = [t for t in os.environ['HAIR_TRIMS'].split(',') if t]
    hair = build(body, arm, cfg.get('hatless_hair', {}), log)
    if '--preview' in a:
        bpy.ops.wm.save_as_mainfile(filepath=a[a.index('--preview') + 1] + '.blend', copy=True)
    else:
        export(cfg, arm, body, hair)
        json.dump(log, open(cfg['out_blend'][:-6] + '_hair_log.json', 'w'), indent=1)
        print('DONE', cfg['out'])
