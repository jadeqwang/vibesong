# blender -b build/TAG.blend -P tools/mo_mouth.py -- TAG [k=v ...] : r5 mouth branch (env MOUTH5), runs right after tools/apply_fit.py (Body polygons still in m1 order).
#  inner=1  : the MakeHuman mouth bag (m1 material MH_Inner, frozen list build/mo_inner.npz) gets its own plain material 'MH_Inner' (film_soft in Godot) instead of
#             the projected skin texture (n9: brown projection junk filled the open mouth)
#  cdeep=D  : mouth decal card (Lash verts with sink > 0): in u_mouth-open it collapses to its centroid D m behind it (apply_fit sank it 12 mm: it covered the teeth)
import bpy, sys, os, numpy as np
W = '/home/jade/Documents/vibesong/work/max_r1'; av = sys.argv[sys.argv.index('--') + 1:]; TAG = av[0]; A = dict(x.split('=') for x in av[1:] if '=' in x)
g = lambda k, d: float(A.get(k, d))
body = bpy.data.objects['Body']; me = body.data
if g('inner', 1):
    z = np.load(f'{W}/build/mo_inner.npz'); assert len(me.polygons) == int(z['npoly']), 'run right after apply_fit'
    col = [float(x) for x in A.get('innercol', '0.10,0.025,0.025').split(',')] + [1.0]
    m = bpy.data.materials.new('MH_Inner'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = col; bs.inputs['Roughness'].default_value = 0.7
    m.diffuse_color = col; me.materials.append(m); k = len(me.materials) - 1
    GD = g('grad', 0.0)   # grad=D : the bag gets a depth ramp texture instead: lip tone (gfront) at the lip front -> innercol D m behind it (folded / culled lip tris show the bag behind them)
    if GD > 0:
        fr = [float(x) for x in A.get('gfront', '0.75,0.47,0.40').split(',')]; dk = [float(x) for x in A.get('gdeep', '0.24,0.06,0.06').split(',')]; NW = 64
        im = bpy.data.images.new('MO_bagramp', NW, 4); t_ = np.linspace(0, 1, NW); t_ = np.clip((t_ - g('g0', 0.25)) / (1 - g('g0', 0.25)), 0, 1); t_ = t_ * t_ * (3 - 2 * t_)
        row = np.stack([fr[i] + (dk[i] - fr[i]) * t_ for i in range(3)] + [np.ones(NW)], 1); im.pixels = np.tile(row[None], (4, 1, 1)).reshape(-1).tolist(); im.pack()
        tn = m.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = im; m.node_tree.links.new(tn.outputs['Color'], bs.inputs['Base Color'])
        co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); y0 = float(A.get('gy0', -0.112))
        uvd = me.uv_layers[0].data; ps = set(int(x) for x in z['polys'])
        for p in me.polygons:
            if p.index in ps:
                for li, vi in zip(p.loop_indices, p.vertices): uvd[li].uv = (float(np.clip((co[vi, 1] - y0) / GD, 0.01, 0.99)), 0.5)
        print('MO bag ramp depth', GD, 'front', fr, 'deep', dk)
    SK = g('skd', 0.0); y0_ = float(A.get('gy0', -0.112)); co_ = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co_); co_ = co_.reshape(-1, 3)
    dep = np.array([co_[list(me.polygons[int(q)].vertices), 1].mean() - y0_ for q in z['polys']]); zz_ = np.array([co_[list(me.polygons[int(q)].vertices), 2].mean() for q in z['polys']]); sel_ = z['polys'][(dep >= SK) & (zz_ >= g('skz', 0.0))]   # skd=D: bag polys shallower than D keep the skin paint (n9: they hide behind culled lip folds)
    z = dict(polys=sel_, npoly=z['npoly'], verts=z['verts']); print('MO bag polys dark', len(sel_), 'kept skin', int((dep < SK).sum()))
    mi = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); mi[z['polys']] = k; me.polygons.foreach_set('material_index', mi); me.update()
    print('MO inner polys', len(z['polys']), 'col', col[:3])

def vnormals(P, F):
    N = np.zeros_like(P)
    for a, b, c in ((0, 1, 2), (0, 2, 3)):
        ok = F[:, c] >= 0; f = F[ok]; fn = np.cross(P[f[:, b]] - P[f[:, a]], P[f[:, c]] - P[f[:, a]])
        for j in (a, b, c): np.add.at(N, f[:, j], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
M = g('bagfix', 0.0)   # bagfix=m : mouth-bag verts that sit in front of / within m of the outer skin are pushed m behind it (per shape key; the fit moved the lips and the throat, not the bag)
if M > 0:
    from mathutils.kdtree import KDTree
    from mathutils import Vector
    z = np.load(f'{W}/build/mo_inner.npz'); bag = z['verts']; n = len(me.vertices)
    F = np.full((len(me.polygons), 4), -1, np.int64)
    for p in me.polygons: F[p.index, :len(p.vertices[:4])] = p.vertices[:4]
    isbag = np.zeros(n, bool); isbag[bag] = True
    ipol = set(int(x) for x in z['polys']); shared = set(v for p in me.polygons if p.index not in ipol for v in p.vertices)
    bag = np.array([v for v in bag if v not in shared]); print('MO bag pure verts', len(bag), 'rim verts', int(isbag.sum()) - len(bag))
    kbs = me.shape_keys.key_blocks; tot = []
    for kb in kbs:
        P = np.zeros(n * 3); kb.data.foreach_get('co', P); P = P.reshape(-1, 3); N = vnormals(P, F); c = P[bag].mean(0)
        outer = (~isbag) & (np.einsum('ij,ij->i', N, P - c) > 0.002 * 0 ) & (np.linalg.norm(P - c, axis=1) < 0.09) & (P[:, 1] < c[1] + 0.03)
        oi = np.nonzero(outer)[0]; kd = KDTree(len(oi)); mv = 0
        for i_, q_ in enumerate(P[oi]): kd.insert(Vector(q_), i_)
        kd.balance()
        for it in range(4):
            Q = P[bag]; j = np.array([[r[1] for r in kd.find_n(Vector(q_), 4)] for q_ in Q]); s_ = oi[j]; sd = np.einsum('ikj,ikj->ik', Q[:, None] - P[s_], N[s_]).max(1); jj = s_[:, 0]
            push = sd > -M
            if not push.any(): break
            P[bag[push]] -= (sd[push] + M)[:, None] * N[jj[push]]; mv = max(mv, int(push.sum()))
        kb.data.foreach_set('co', P.reshape(-1)); tot.append(mv)
        if kb == kbs[0]: me.vertices.foreach_set('co', P.reshape(-1))
    me.update(); print('MO bagfix m', M, 'pushed verts per key max', max(tot), 'basis', tot[0])

for nm, pre in (('Teeth', 't'), ('Tongue', 'g')):   # tdy/tdz, gdy/gdz: move teeth / tongue (m, Blender: -y = forward) in the basis and every key; ts: teeth scale about the incisor edge
    o = bpy.data.objects.get(nm); dy, dz, sc = g(pre + 'dy', 0.0), g(pre + 'dz', 0.0), g(pre + 's', 1.0)
    if o is None or (dy == 0 and dz == 0 and sc == 1): continue
    m2 = o.data; c0 = np.zeros(len(m2.vertices) * 3); m2.vertices.foreach_get('co', c0); c0 = c0.reshape(-1, 3); piv = np.array([0.0, c0[:, 1].min(), c0[:, 2].min()])
    f = lambda c: piv + (c - piv) * sc + np.array([0.0, dy, dz])
    for kb in m2.shape_keys.key_blocks:
        cc = np.zeros(len(c0) * 3); kb.data.foreach_get('co', cc); kb.data.foreach_set('co', f(cc.reshape(-1, 3)).reshape(-1))
    m2.vertices.foreach_set('co', f(c0).reshape(-1)); m2.update(); print('MO moved', nm, dy, dz, sc)

if g('lipuv', 0):   # lipuv=1 : inner-lip roll polys (build/mo_lipin.npz) sample the ramp strip painted by r5/mo/mo_lippaint.py (u .225 + .03 t, v .175), t = depth behind the lip contact / lipd
    zl = np.load(f'{W}/build/mo_lipin.npz'); assert len(me.polygons) == int(zl['npoly']); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    uvd = me.uv_layers[0].data; y0 = float(A.get('ly0', -0.112)); LD = g('lipd', 0.008)
    for pi in zl['polys']:
        p = me.polygons[int(pi)]
        for li, vi in zip(p.loop_indices, p.vertices): uvd[li].uv = (0.225 + 0.03 * float(np.clip((co[vi, 1] - y0) / LD, 0, 1)), 0.175)
    print('MO lipuv polys', len(zl['polys']))

if g('probe', 0):   # debug: flat colours: kept-skin bag polys green, lip-roll polys (mo_lipin) magenta, all other Body polys within 4 cm of the mouth that are NOT bag: by quadrant colours
    def fm(nm, c):
        m = bpy.data.materials.new(nm); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = c + [1.0]; me.materials.append(m); return len(me.materials) - 1
    kg, km = fm('MO_pG', [0.0, 0.8, 0.0]), fm('MO_pM', [0.9, 0.0, 0.9])
    zi = np.load(f'{W}/build/mo_inner.npz'); zl = np.load(f'{W}/build/mo_lipin.npz'); mi = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi)
    for q in zi['polys']:
        if mi[q] == 0: mi[q] = kg
    mi[zl['polys']] = km; me.polygons.foreach_set('material_index', mi); me.update()
lo = bpy.data.objects.get('Lash')
D = g('cdeep', 0.0)
if D > 0 and lo is not None and lo.data.shape_keys:
    lz = np.load(f'{W}/build/{TAG}_lash.npz'); s = lz['sink']; lm = lo.data; n = len(lm.vertices); kb = lm.shape_keys.key_blocks.get('u_mouth-open')
    b = np.zeros(n * 3); lm.shape_keys.key_blocks[0].data.foreach_get('co', b); b = b.reshape(-1, 3); c = np.zeros(n * 3); kb.data.foreach_get('co', c); c = c.reshape(-1, 3)
    sel = s > 0; C = b[sel].mean(0) + np.array([0.0, D, 0.0]); c[sel] = (1 - s[sel, None]) * c[sel] + s[sel, None] * C; kb.data.foreach_set('co', c.reshape(-1))
    print('MO card verts', int(sel.sum()), 'collapse to', C.round(4))

if g('ocard', 0) and lo is not None:   # ocard=1 : open-mouth card (tools/mo_opencard.py, Lash verts with ocard > 0): collapsed to a point behind the mouth in the basis and every key; u_mouth-open brings it out, exact at the drawn shot's weight
    lz = np.load(f'{W}/build/{TAG}_lash.npz'); oc = lz['ocard'] > 0; lm = lo.data; n = len(lm.vertices); kbs_ = lm.shape_keys.key_blocks; ws = float(lz['ocw'])
    b = np.zeros(n * 3); kbs_[0].data.foreach_get('co', b); b = b.reshape(-1, 3); Pt = b[oc].copy(); C = Pt.mean(0) + np.array([0.0, g('ocdeep', 0.03), 0.0])
    if g('ocard', 0) == 2:   # ocard=2 (follow): the card rides the posed skin through every key (nearest 4 skin verts found on the SING-posed Body), sits OCDEP behind its drawn place
        # in the basis, and u_mouth-open pulls it forward by OCDEP/ws: mid-open poses show the drawn mouth deformed with the lips (ocard=1 scaled a whole card in and overshot)
        import json as _j
        from mathutils.kdtree import KDTree as _KD
        from mathutils import Vector as _V
        shs = {s_['name']: s_ for s_ in _j.load(open(f'{W}/build/{TAG}_expr_shots.json'))}[A.get('ocshot', 'head_front_sing')]['shapes']
        bk = me.shape_keys.key_blocks; nb = len(me.vertices); B0 = np.zeros(nb * 3); bk[0].data.foreach_get('co', B0); B0 = B0.reshape(-1, 3); KD_ = {}
        for kb in bk[1:]:
            c = np.zeros(nb * 3); kb.data.foreach_get('co', c); KD_[kb.name] = c.reshape(-1, 3) - B0
        Ps = B0 + sum(w * KD_[k] for k, w in shs.items() if k in KD_); zi = np.load(f'{W}/build/mo_inner.npz'); sk_ = np.ones(nb, bool); sk_[zi['verts']] = False
        sv = np.nonzero(sk_ & (np.linalg.norm(Ps - Pt.mean(0), axis=1) < 0.08))[0]; kd_ = _KD(len(sv))
        for i_, q_ in enumerate(Ps[sv]): kd_.insert(_V(q_), i_)
        kd_.balance(); FI_ = np.zeros((len(Pt), 4), int); FW_ = np.zeros((len(Pt), 4))
        for i_, q_ in enumerate(Pt):
            r_ = kd_.find_n(_V(q_), 4); FI_[i_] = [sv[x[1]] for x in r_]; w_ = np.array([1 / (x[2] + 1e-4) for x in r_]); FW_[i_] = w_ / w_.sum()
        fol = lambda k: (KD_[k][FI_] * FW_[:, :, None]).sum(1)
        Ds = sum(w * fol(k) for k, w in shs.items() if k in KD_); DEP = np.array([0.0, g('ocdep', 0.012), 0.0]); Pb = Pt - Ds + DEP
        for kb in kbs_:
            c = np.zeros(n * 3); kb.data.foreach_get('co', c); c = c.reshape(-1, 3)
            c[oc] = Pb if kb.name == 'Basis' else (Pb + (fol(kb.name) if kb.name in KD_ else 0) - (DEP / ws if kb.name == 'u_mouth-open' else 0))
            kb.data.foreach_set('co', c.reshape(-1))
        Bc = Pb; Pt_end = None
    else:
      for kb in kbs_:
        c = np.zeros(n * 3); kb.data.foreach_get('co', c); c = c.reshape(-1, 3)
        Bc = C + g('ocsc', 0.05) * (Pt - C)   # a small copy, not a point: degenerate basis triangles lose their (custom) normals and paint_lash fades by normal
        c[oc] = (Bc + (Pt - Bc) / ws) if kb.name == 'u_mouth-open' else Bc
        kb.data.foreach_set('co', c.reshape(-1))
    if g('ocard', 0) == 2: lm.vertices.foreach_set('co', np.where(oc[:, None], 0, b).reshape(-1) if False else (lambda bb: (bb.__setitem__(oc, Pb), bb)[1])(b.copy()).reshape(-1))
    else: lm.vertices.foreach_set('co', np.where(oc[:, None], 0, b).reshape(-1, 3).reshape(-1) if False else np.concatenate([b[:0]]) if False else (lambda bb: (bb.__setitem__(oc, C + g('ocsc', 0.05) * (Pt - C)), bb)[1])(b.copy()).reshape(-1)); lm.update(); print('MO ocard verts', int(oc.sum()), 'open weight', ws)
    # Godot quantises shape-key targets inside the BASE bounding box (r18 lesson): one fully transparent triangle spanning the open card's reach keeps the targets unclamped
    import bmesh
    Bc = C + g('ocsc', 0.05) * (Pt - C); tg = Bc + (Pt - Bc) / ws if g('ocard', 0) != 2 else np.concatenate([Pb - DEP / ws, Pb + fol('u_mouth-open') * 1.0 - DEP / ws, Pt]); lo_c, hi_c = np.minimum(tg.min(0), b.min(0)) - 0.002, np.maximum(tg.max(0), b.max(0)) + 0.002
    bm = bmesh.new(); bm.from_mesh(lm); sl = [bm.verts.layers.shape[k.name] for k in kbs_]; dl_ = bm.verts.layers.deform.verify(); gi = lo.vertex_groups['Head'].index
    vs = []
    for q in (lo_c, hi_c, np.array([lo_c[0], hi_c[1], lo_c[2]])):
        v = bm.verts.new(tuple(q))
        for L in sl: v[L] = tuple(q)
        v[dl_][gi] = 1.0; vs.append(v)
    f = bm.faces.new(vs); uvl = bm.loops.layers.uv.active
    for l in f.loops: l[uvl].uv = (0.9998, 0.0004)
    bm.to_mesh(lm); bm.free(); lm.update(); print('MO ocard bbox tri', lo_c.round(3), hi_c.round(3))
bpy.ops.wm.save_mainfile()
for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
print('MO done', TAG)
