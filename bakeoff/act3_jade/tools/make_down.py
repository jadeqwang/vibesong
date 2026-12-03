"""make_down.py (Blender 4.5 headless): Jade hair-DOWN variant glb (no bun, no bun pencils, long loose hair from a hair-down scan).

blender -b --python make_down.py -- CFG.json [--stage graft|full]
  graft: align + cut + bake the hair only, save CFG.out_blend (preview)
  full : graft + delete bun/bun pencils from the body + spring chains + skin + export CFG.out

The body/armature come from CFG.rig_blend (the blend that exported characters/jade.glb, byte-identical skeleton); the shared bones
keep their names and rest transforms, new bones are only added (Spring_* chains for the loose hair).
Blender coords: Z up, character faces -Y, character LEFT = +X.
"""
import bpy, bmesh, sys, json, math, os, time
import numpy as np
from mathutils import Vector as V3, Matrix
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree

T0 = time.time()
def tk(m): print('DOWN t=%.1fs %s' % (time.time() - T0, m), flush=True)
a = sys.argv[sys.argv.index('--') + 1:]
CFG_P = os.path.abspath(a[0]); CD = os.path.dirname(CFG_P)
cfg = json.load(open(CFG_P))
stage = a[a.index('--stage') + 1] if '--stage' in a else 'full'
def P_(p): return p if os.path.isabs(p) else os.path.normpath(os.path.join(CD, p))
log = {}

bpy.ops.wm.open_mainfile(filepath=P_(cfg['rig_blend']))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
body = bpy.data.objects['body']


def img_px(img):
    W, H = img.size; px = np.zeros(W * H * 4, np.float32); img.pixels.foreach_get(px); return px.reshape(H, W, 4), W, H


def vert_rgb(ob):
    m = ob.data; img = None
    for mat in m.materials:
        if mat and mat.use_nodes:
            for nd in mat.node_tree.nodes:
                if nd.type == 'TEX_IMAGE' and nd.image: img = nd.image; break
        if img: break
    li = np.zeros(len(m.loops), int); m.loops.foreach_get('vertex_index', li)
    luv = np.zeros(len(m.loops) * 2); m.uv_layers.active.data.foreach_get('uv', luv); vuv = np.zeros((len(m.vertices), 2)); vuv[li] = luv.reshape(-1, 2)
    px, W, H = img_px(img)
    xi = np.clip((vuv[:, 0] % 1) * W, 0, W - 1).astype(int); yi = np.clip((vuv[:, 1] % 1) * H, 0, H - 1).astype(int)
    return px[yi, xi, :3] * 255, img


def umeyama(A, B):
    ma, mb = A.mean(0), B.mean(0); A0, B0 = A - ma, B - mb
    U, S, Vt = np.linalg.svd(B0.T @ A0 / len(A)); D = np.eye(3); D[2, 2] = np.sign(np.linalg.det(U @ Vt))
    R = U @ D @ Vt; s = np.trace(np.diag(S) @ D) / (A0 ** 2).sum(1).mean(); return s, R, mb - s * R @ ma


def vgroup_w(ob, name):
    w = np.zeros(len(ob.data.vertices))
    if name not in ob.vertex_groups: return w
    gi = ob.vertex_groups[name].index
    for v in ob.data.vertices:
        for g in v.groups:
            if g.group == gi: w[v.index] = g.weight
    return w


# ------------------------------------------------------------------ body: drop bun + bun pencils
def strip_body():
    me = body.data
    wb = np.maximum(vgroup_w(body, 'Spring_Bun1'), vgroup_w(body, 'Spring_Bun2'))
    pen_mats = {i for i, m in enumerate(me.materials) if m and m.name.startswith('mat_pencil')}
    thr = cfg.get('bun_w', 0.5)
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    kill = [f for f in bm.faces if f.material_index in pen_mats or max(wb[v.index] for v in f.verts) >= thr]
    nk = len(kill)
    bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me); bm.free(); me.update()
    # leftover Bun weights on the scalp (soft edge of the bun region) go to Head, so nothing follows a bone without geometry
    for nm in ('Spring_Bun1', 'Spring_Bun2'):
        if nm not in body.vertex_groups: continue
        w = vgroup_w(body, nm); gH = body.vertex_groups['Head']; ids = np.where(w > 0)[0]
        for i in ids: gH.add([int(i)], float(w[i]), 'ADD')
        body.vertex_groups.remove(body.vertex_groups[nm])
    # a dark hair texel for the hole patch (it sits under the grafted hair)
    RBb, _ = vert_rgb(body); PBb = np.array([v.co[:] for v in me.vertices]); Lb = RBb.mean(1)
    hm = np.where((PBb[:, 2] > 1.50) & (PBb[:, 1] > 0.0) & (Lb < 60))[0]; hv = int(hm[np.argsort(Lb[hm])[len(hm) // 2]])
    luv = {l.vertex_index: tuple(me.uv_layers.active.data[l.index].uv) for l in me.loops if l.vertex_index == hv}
    cfg.setdefault('patch_uv', list(luv[hv]))
    # loose bun remnants (faces under the weight threshold that lost their connection) -> delete small islands on the head
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    seen = np.zeros(len(bm.verts), bool); drop = []
    for v0 in bm.verts:
        if seen[v0.index] or v0.co.z < 1.30: continue
        st = [v0]; comp = []; seen[v0.index] = True
        while st:
            v = st.pop(); comp.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if not seen[w.index]: seen[w.index] = True; st.append(w)
        if len(comp) < cfg.get('min_body_island', 3000): drop += comp
    bmesh.ops.delete(bm, geom=drop, context='VERTS')
    # close the bun hole: fill each boundary loop on the back of the head, refine, lift the patch onto a sphere fitted round the hole
    edges = [e for e in bm.edges if e.is_boundary and all(v.co.z > 1.42 and v.co.y > 0.0 for v in e.verts)]
    nfill = 0
    if edges:
        loopv = {v for e in edges for v in e.verts}
        ring = np.array([v.co[:] for v in bm.verts if v.co.z > 1.44 and -0.02 < v.co.y < 0.14 and np.hypot(v.co.x, v.co.y - 0.03) < 0.11])
        A_ = np.c_[2 * ring, np.ones(len(ring))]; b_ = (ring ** 2).sum(1); sol = np.linalg.lstsq(A_, b_, rcond=None)[0]
        cc = V3(sol[:3]); rr = math.sqrt(sol[3] + float((sol[:3] ** 2).sum()))
        res = bmesh.ops.holes_fill(bm, edges=edges, sides=0); nfill = len(res['faces'])
        pf = set(bmesh.ops.triangulate(bm, faces=res['faces'])['faces']); pv = set(loopv)
        for _ in range(3):
            ed = list({e for f in pf for e in f.edges})
            r = bmesh.ops.subdivide_edges(bm, edges=ed, cuts=1, use_grid_fill=True)
            pv |= {g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)}
            pf = {f for f in bm.faces if all(v in pv for v in f.verts)}
            pf = set(bmesh.ops.triangulate(bm, faces=list(pf))['faces']) | {f for f in pf if f.is_valid}
            pf = {f for f in pf if f.is_valid}
        newv = [v for v in pv if v not in loopv and v.is_valid]
        for v in newv: v.co = cc + (v.co - cc).normalized() * rr
        pm = bpy.data.materials.new('bun_patch'); pm.use_nodes = True
        pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.011, 0.011, 0.013, 1)   # sRGB ~28,28,30 (her hair)
        pm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.7
        me.materials.append(pm); pmi = len(me.materials) - 1
        uvl = bm.loops.layers.uv.active; puv = cfg.get('patch_uv', [0.5, 0.5]); npf = 0
        for f in bm.faces:     # every face on the patch sphere inside the hole region gets the dark hair texel
            if all(abs((v.co - cc).length - rr) < 0.002 and v.co.z > 1.40 and v.co.y > 0.0 for v in f.verts) and any(v not in loopv for v in f.verts):
                npf += 1; f.material_index = pmi
                for l in f.loops: l[uvl].uv = puv
        log['bun_patch'] = dict(loop_verts=len(loopv), new_verts=len(newv), faces=len(pf), uv_faces=npf, sphere_c=[round(c, 4) for c in cc], sphere_r=round(rr, 4))
    bm.to_mesh(me); bm.free(); me.update()
    log['body_strip'] = dict(faces_deleted=nk, pencil_mats=len(pen_mats), verts_left=len(me.vertices), islands_dropped=len(drop), hole_faces=nfill)
    tk('body: deleted %d bun/pencil faces' % nk)


# ------------------------------------------------------------------ graft: the hair of the hair-down scan
def build_graft(bvb):
    G0 = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=P_(cfg['source']))
    new = [o for o in bpy.data.objects if o not in G0]; ms = [o for o in new if o.type == 'MESH']
    for o in bpy.context.scene.objects: o.select_set(False)
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    G = bpy.context.view_layer.objects.active
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in new:
        if o != G and o.name in bpy.data.objects: bpy.data.objects.remove(o, do_unlink=True)
    G.name = G.data.name = 'hair_down'
    bm = bmesh.new(); bm.from_mesh(G.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(G.data); bm.free(); G.data.update()
    tk('graft source %d verts' % len(G.data.vertices))
    PG = np.array([v.co[:] for v in G.data.vertices]); RG, gimg = vert_rgb(G)
    PB = np.array([v.co[:] for v in body.data.vertices]); RB, _ = vert_rgb(body)
    def skin(rgb): return (rgb.mean(1) > 105) & (rgb[:, 0] > rgb[:, 2] + 15)
    zg0, zg1 = PG[:, 2].min(), PG[:, 2].max()
    gs = skin(RG) & (PG[:, 2] > zg0 + 0.80 * (zg1 - zg0)) & (np.abs(PG[:, 0] - np.median(PG[:, 0])) < 0.06 * (np.ptp(PG[:, 0])))
    bs = skin(RB) & (PB[:, 2] > 1.33) & (PB[:, 2] < 1.50) & (np.abs(PB[:, 0]) < 0.085)
    s = (PB[:, 2].max() - PB[:, 2].min()) / (zg1 - zg0)
    # initial: whole-body height ratio (both are full-height scans) + centroids of the FRONT face skin (the front 5 cm of skin)
    gs &= PG[:, 1] < PG[gs, 1].min() + 0.05 / s; bs &= PB[:, 1] < PB[bs, 1].min() + 0.05
    A, Bp = PG[gs], PB[bs]
    R = np.eye(3); t = Bp.mean(0) - s * A.mean(0)
    log['graft_init'] = dict(nA=int(len(A)), nB=int(len(Bp)), s0=float(s))
    face_b = PB[skin(RB) & (PB[:, 2] > 1.36) & (PB[:, 2] < 1.52) & (PB[:, 1] < -0.02) & (np.abs(PB[:, 0]) < 0.085)]
    kd = KDTree(len(face_b))
    for i, p in enumerate(face_b): kd.insert(p, i)
    kd.balance()
    for it in range(50):
        X = (s * (R @ A.T)).T + t
        sel = (X[:, 2] > 1.36) & (X[:, 2] < 1.52) & (X[:, 1] < -0.02)
        pairs = [(i, kd.find(X[i])) for i in np.where(sel)[0][::2]]
        lim = 0.04 if it < 10 else (0.02 if it < 25 else 0.01)
        src = np.array([A[i] for i, (co, j, d) in pairs if d < lim]); dst = np.array([face_b[j] for i, (co, j, d) in pairs if d < lim])
        if len(src) < 50: break
        s, R, t = umeyama(src, dst)
    X = (s * (R @ A.T)).T + t; sel = (X[:, 2] > 1.36) & (X[:, 2] < 1.52) & (X[:, 1] < -0.02)
    rms = float(np.sqrt(np.mean([kd.find(X[i])[2] ** 2 for i in np.where(sel)[0][::5]])))
    log['graft_align'] = dict(scale=float(s), t=t.round(4).tolist(), face_rms_m=round(rms, 4), pairs=int(len(src)))
    tk('aligned rms %.4f s %.4f' % (rms, s))
    M = np.eye(4); M[:3, :3] = s * R; M[:3, 3] = t
    G.data.transform(Matrix(M.tolist())); G.data.update()
    # ---- cut: dark hair; face box out; below the jaw only what floats clear of the body; length trim
    P = np.array([v.co[:] for v in G.data.vertices]); lum = RG.mean(1); chroma = RG.max(1) - RG.min(1)
    hc = cfg['graft']
    rng = np.random.default_rng(7)
    ph = rng.uniform(0, 2 * np.pi, 4)
    def zcut(x, y):
        """length trim line: back/sides at hc.len_z, front locks at hc.front_len_z, +- strand-scale noise (layered ends)"""
        base = np.where(y < hc['front_y'], hc['front_len_z'], hc['len_z'])
        n = sum(np.sin(x * f + ph[k]) for k, f in enumerate((61.0, 137.0, 293.0))) / 3.0
        return base + hc['len_noise'] * n + hc['len_curve'] * (x / 0.12) ** 2
    bm = bmesh.new(); bm.from_mesh(G.data); bm.faces.ensure_lookup_table()
    kill = []; nout = 0
    for f in bm.faces:
        idx = [v.index for v in f.verts]; c = P[idx].mean(0)
        dark = lum[idx].mean() < hc['dark_lum'] and chroma[idx].mean() < hc['dark_chroma']
        keep = dark
        if keep and c[1] < hc['face_y'] and abs(c[0]) < hc['face_x'] and hc['face_z'][0] < c[2] < hc['face_z'][1]: keep = False
        if keep and c[2] < zcut(c[0], c[1]): keep = False
        if keep and c[2] < hc['jaw_z']:
            co, n, fi, d = bvb.find_nearest(V3(c))
            if co is None or (V3(c) - co).dot(n) < hc['clear']: keep = False; nout += 1
        if not keep: kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    seen = set(); isl = []
    bm.faces.ensure_lookup_table()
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
    log['graft_cut'] = dict(islands=len(isl), dropped_small=len(small), faces=len(G.data.polygons), below_jaw_too_close=nout)
    tk('cut -> %d faces' % len(G.data.polygons))
    for o in bpy.context.scene.objects: o.select_set(False)
    G.select_set(True); bpy.context.view_layer.objects.active = G
    nf = len(G.data.polygons)
    if nf > hc['tris']:
        dc = G.modifiers.new('dc', 'DECIMATE'); dc.ratio = hc['tris'] / nf; bpy.ops.object.modifier_apply(modifier='dc')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
    # ---- hanging hair: the scan's hair hangs off its own (slimmer, differently postured) back -> bring the inner layer of the
    # back hair to hc.back_gap off Jade's back, per height (smoothed), fading in below hc.shear_z0
    PGv = np.array([v.co[:] for v in G.data.vertices]); PBv = np.array([v.co[:] for v in body.data.vertices])
    zs = np.arange(hc['len_z'] - 0.05, hc['shear_z0'] + 0.001, 0.01); dy = np.zeros(len(zs))
    for k, z in enumerate(zs):
        mh = (np.abs(PGv[:, 2] - z) < 0.006) & (np.abs(PGv[:, 0]) < 0.07) & (PGv[:, 1] > 0.0)
        mb = (np.abs(PBv[:, 2] - z) < 0.006) & (np.abs(PBv[:, 0]) < 0.07)
        if mh.sum() > 10 and mb.sum() > 10:
            dy[k] = max(0.0, np.percentile(PGv[mh, 1], 3) - (PBv[mb, 1].max() + hc['back_gap']))
    ok = dy > 0
    if ok.any():
        dy = np.convolve(np.r_[[dy[0]] * 3, dy, [dy[-1]] * 3], np.ones(7) / 7, 'valid')
    fade = np.clip((hc['shear_z0'] - PGv[:, 2]) / hc['shear_ramp'], 0, 1)
    sh = np.interp(PGv[:, 2], zs, dy) * fade * np.clip((PGv[:, 1] + 0.02) / 0.04, 0, 1)
    for i, v in enumerate(G.data.vertices): v.co.y -= sh[i]
    G.data.update(); log['graft_shear'] = dict(max_m=round(float(sh.max()), 4), dy_profile=dict(zip([round(z, 2) for z in zs[::3]], np.round(dy[::3], 3).tolist())))
    # ---- graft normals pointing away from the head centre (hair shells are thin and may be either way round)
    bmg = bmesh.new(); bmg.from_mesh(G.data); bvg = BVHTree.FromBMesh(bmg)
    hcen = V3(hc['head_c'])
    # ---- the body's old hair under the graft sinks hc.sink below it (keeps the scan's hair shape; no flattened plates)
    # radial: each old-hair vertex moves toward the head centre until it is hc.sink inside the first graft surface on its ray;
    # the displacement is smoothed over the mesh (no crumples / spikes) and never pushes outward
    me = body.data; NV = len(me.vertices); RBo, _ = vert_rgb(body)
    PBv = np.array([v.co[:] for v in me.vertices]); disp = np.zeros(NV); cand = np.zeros(NV, bool)
    for v in me.vertices:
        c = v.co
        if c.z < 1.38: continue
        if c.y < -0.045 and abs(c.x) < 0.075 and c.z < 1.54: continue      # face + its fringe
        if RBo[v.index].mean() > 90 and c.y < 0.0: continue                  # skin (ears, temples)
        cand[v.index] = True
        d = c - hcen; r = d.length
        if r < 1e-4: continue
        hit = bvg.ray_cast(hcen, d.normalized(), r + hc['sink_reach'])
        if hit[0] is None: continue
        rh = (hit[0] - hcen).length
        if r > rh - hc['sink']: disp[v.index] = min(r - (rh - hc['sink']), hc['sink_reach'])
    adj = [[] for _ in range(NV)]
    for e in me.edges: i, j = e.vertices; adj[i].append(j); adj[j].append(i)
    for it in range(hc.get('sink_smooth', 6)):
        nd = disp.copy()
        for i in np.where(cand)[0]:
            if adj[i]: nd[i] = max(disp[i], np.mean([disp[j] for j in adj[i]]) if it % 2 else disp[i])
        disp = np.where(cand, nd, 0)
    for i in np.where(disp > 0)[0]:
        d = PBv[i] - np.array(hcen[:]); me.vertices[i].co = V3(PBv[i] - d / np.linalg.norm(d) * disp[i])
    nsink = int((disp > 0).sum())
    body.data.update(); log['body_sink'] = nsink
    # ---- whatever of the graft is still inside / too close to the body is pushed out (small, after the sink)
    bmb = bmesh.new(); bmb.from_mesh(body.data); bvb = BVHTree.FromBMesh(bmb)
    npush = 0; mpush = 0.0
    for v in G.data.vertices:
        co, n, fi, d = bvb.find_nearest(v.co, 0.05)
        if co is None: continue
        sd = (v.co - co).dot(n)
        if sd < hc['push']: mpush = max(mpush, hc['push'] - sd); v.co = co + n * hc['push']; npush += 1
    G.data.update(); log['graft_push'] = dict(n=npush, max_m=round(mpush, 4))
    tk('pushed %d verts' % npush)
    # ---- texture: own UVs, bake the source texture, colour-match the hair to the body's hair
    me = G.data; src_uv = me.uv_layers.active.name
    nuv = me.uv_layers.new(name='bake'); me.uv_layers.active = nuv
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.002); bpy.ops.object.mode_set(mode='OBJECT')
    img = bpy.data.images.new('hair_down_tex', hc['tex'], hc['tex'], alpha=False)
    mat = bpy.data.materials.new('hair_down'); mat.use_nodes = True; nt = mat.node_tree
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
    tk('baked')
    px, W, H = img_px(img); rgb = px[:, :, :3] * 255; L = rgb.mean(2); valid = L > 0.5
    PB = np.array([v.co[:] for v in body.data.vertices]); RB, _ = vert_rgb(body)
    bh = RB[(PB[:, 2] > 1.40) & (PB[:, 2] < 1.60) & (RB.mean(1) < 80) & ((PB[:, 1] > 0.02) | (np.abs(PB[:, 0]) > 0.07))]
    tgt_med = np.median(bh, 0); tgt_hi = np.percentile(bh.mean(1), 90); tgt_lo = np.percentile(bh.mean(1), 10)
    src = rgb[valid]; sl = src.mean(1); s_med = np.median(src, 0); s_hi = np.percentile(sl, 90); s_lo = np.percentile(sl, 10)
    # match median colour, and squeeze the luminance spread to the body's (the scan's glossy highlights read as plastic)
    k = (tgt_hi - tgt_lo) / max(s_hi - s_lo, 1) * hc.get('spread', 1.0)
    Ls = rgb.mean(2, keepdims=True); Lm = s_med.mean()
    chroma_part = rgb - Ls
    newL = tgt_med.mean() + (Ls - Lm) * k
    out_rgb = newL + chroma_part * 0.5 + (tgt_med - tgt_med.mean())
    rgb = np.where(valid[:, :, None], np.clip(out_rgb, 0, 255), rgb)
    px[:, :, :3] = rgb / 255; img.pixels.foreach_set(px.ravel()); img.pack()
    log['graft_color'] = dict(body_hair_med=tgt_med.round(1).tolist(), body_hair_lo_hi=[round(float(tgt_lo), 1), round(float(tgt_hi), 1)],
                              src_med=s_med.round(1).tolist(), src_lo_hi=[round(float(s_lo), 1), round(float(s_hi), 1)], spread_k=round(float(k), 3))
    if gimg.users == 0: bpy.data.images.remove(gimg)
    return G


# ------------------------------------------------------------------ spring chains + skinning
def add_chains(G):
    hc = cfg['chains']; PGv = np.array([v.co[:] for v in G.data.vertices])
    for o in bpy.context.scene.objects: o.select_set(False)
    arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones
    chains = []
    for ch in hc['list']:
        # joint positions: the hair's own centreline in the chain's band (median of graft verts), at the given heights
        pts = []
        for z in ch['z']:
            m = (np.abs(PGv[:, 2] - z) < 0.02) & (np.abs(PGv[:, 0] - ch['x'] * (1 + ch.get('flare', 0) * (ch['z'][0] - z) / 0.3)) < ch.get('band', 0.03))
            m &= (PGv[:, 1] > ch.get('ymin', 0.0)) if ch['side'] == 'back' else (PGv[:, 1] < 0.0)
            if m.sum() < 5: raise SystemExit('chain %s: no hair at z %.3f' % (ch['name'], z))
            q = PGv[m]; pts.append([float(np.median(q[:, 0])), float(np.median(q[:, 1])), z])
        names = ['%s%d' % (ch['name'], k + 1) for k in range(len(pts) - 1)]
        par = eb[hc.get('parent', 'Head')]
        for k, nm in enumerate(names):
            b = eb.new(nm); b.head = V3(pts[k]); b.tail = V3(pts[k + 1]); b.parent = par; b.use_connect = k > 0; b.roll = 0.0; par = b
        chains.append(dict(ch, names=names, pts=pts))
    bpy.ops.object.mode_set(mode='OBJECT')
    log['chains'] = [dict(names=c['names'], pts=np.round(c['pts'], 4).tolist()) for c in chains]
    return chains


def skin_graft(G, chains):
    hc = cfg['chains']; P = np.array([v.co[:] for v in G.data.vertices]); N = len(P)
    names = ['Head'] + [n for c in chains for n in c['names']]; W = np.zeros((N, len(names)))
    for ci, c in enumerate(chains):
        pts = np.array(c['pts']); z0 = pts[0, 2]; zl = pts[-1, 2]
        # lateral / front-back membership of the chain (gaussian in x, hard-ish side split in y), only below the root
        sx = hc.get('sigma_x', 0.04)
        mem = np.exp(-0.5 * ((P[:, 0] - np.interp(-P[:, 2], -pts[:, 2], pts[:, 0])) / sx) ** 2)
        ys = np.clip((P[:, 1] - hc['front_y']) / hc['side_blend'], -1, 1) * 0.5 + 0.5      # 1 behind, 0 in front
        mem *= ys if c['side'] == 'back' else (1 - ys)
        # along the chain: hinge weights between joints (linear blend between successive bones), Head above the root
        u = (z0 - P[:, 2]) / max(z0 - zl, 1e-4) * (len(pts) - 1)     # 0 at root .. nb at the end
        for k, nm in enumerate(c['names']):
            j = names.index(nm)
            w = np.clip(1 - np.abs(u - (k + 0.5)), 0, 1)
            if k == 0: w = np.where(u < 0.5, np.clip(u / 0.5, 0, 1) ** 1.5, w)
            if k == len(c['names']) - 1: w = np.where(u > k + 0.5, 1.0, w)
            W[:, j] += w * mem
    W[:, 0] = 0
    tot = W[:, 1:].sum(1)
    # Head carries the scalp; the chains take over below the root ramp (root -> root - ramp)
    zr = min(c['pts'][0][2] for c in chains)
    head_w = np.clip((P[:, 2] - (zr - hc['ramp'])) / hc['ramp'], 0, 1)
    scale = np.where(tot > 1e-6, (1 - head_w) / np.maximum(tot, 1e-6), 0)
    W[:, 1:] *= scale[:, None]; W[:, 0] = np.where(tot > 1e-6, head_w, 1.0)
    # top-4 and normalise
    o = np.argsort(-W, 1)[:, 4:]; np.put_along_axis(W, o, 0, 1); W /= W.sum(1, keepdims=True)
    for nm in names:
        if nm not in G.vertex_groups: G.vertex_groups.new(name=nm)
    for j, nm in enumerate(names):
        g = G.vertex_groups[nm]
        for i in np.where(W[:, j] > 1e-4)[0]: g.add([int(i)], float(W[i, j]), 'REPLACE')
    mod = G.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
    G.parent = arm; G.matrix_parent_inverse = arm.matrix_world.inverted()
    log['skin'] = dict(verts=N, head_only=int((W[:, 0] > 0.999).sum()), chain_verts=int((W[:, 0] < 0.999).sum()))


# ------------------------------------------------------------------ main
if stage in ('graft', 'full'):
    strip_body()
    bmb = bmesh.new(); bmb.from_mesh(body.data); bvb = BVHTree.FromBMesh(bmb)
    G = build_graft(bvb)
if stage == 'full':
    chains = add_chains(G)
    skin_graft(G, chains)
os.makedirs(os.path.dirname(P_(cfg['out_blend'])), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=P_(cfg['out_blend']))
if stage == 'full':
    for o in bpy.context.scene.objects: o.select_set(o in (arm, body, G))
    bpy.ops.export_scene.gltf(filepath=P_(cfg['out']), export_format='GLB', use_selection=True, export_animations=False,
                              export_skins=True, export_yup=True, export_apply=False, export_image_format='AUTO', export_jpeg_quality=92,
                              export_extras=False)
json.dump(log, open(P_(cfg['out_blend'])[:-6] + '_log.json', 'w'), indent=1)
tk('done ' + json.dumps(log)[:1500])
