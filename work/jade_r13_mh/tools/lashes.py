"""Upper lash line as real geometry: a ribbon built on the upper lid margin loop (edge between lid skin and the eye bag),
rebuilt for every shape key from the Body's key coordinates, so it keeps its thickness when the lid stretches (blink)."""
import numpy as np, bmesh
import stylize
def build(bpy, arm, P=None):
    q = dict(t_in=0.0016, t_mid=0.0036, t_out=0.0045, wing=0.0065, wing_up=0.0030, lift=0.0007, over=0.0008)
    if P: q.update(P)
    body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices)
    gi = {g.name: g.index for g in body.vertex_groups}
    bag = np.zeros(n, bool)
    for v in me.vertices:
        for g in v.groups:
            if g.group == gi['eyebag']: bag[v.index] = True
    nb = [set() for _ in range(n)]
    for e in me.edges: a, b = e.vertices; nb[a].add(b); nb[b].add(a)
    _, c1 = stylize.eye_centres()
    def co_of(kb):
        a = np.empty(n * 3, 'f'); kb.data.foreach_get('co', a); return a.reshape(-1, 3).astype('d')
    kbs = me.shape_keys.key_blocks; B = co_of(kbs[0])
    margin = np.array([i for i in range(n) if not bag[i] and any(bag[j] for j in nb[i])])
    strips = []
    for ei in range(2):
        c = c1[ei]; sgn = 1 if c[0] > 0 else -1
        mv = margin[np.sign(B[margin, 0]) == sgn]
        mv = mv[np.linalg.norm(B[mv] - c, axis=1) < stylize.P['eye_r'] * stylize.P['eye_ball'] * 1.6]
        x = (B[mv, 0] - c[0]) * sgn; z = B[mv, 2] - c[2]           # x: + = outer side
        i_in = mv[np.argmin(x)]; i_out = mv[np.argmax(x)]
        zi = B[i_in, 2] - c[2]; zo = B[i_out, 2] - c[2]; xi = x.min(); xo = x.max()
        line = zi + (zo - zi) * (x - xi) / (xo - xi)
        up = mv[z > line + 0.0008]; ux = (B[up, 0] - c[0]) * sgn
        order = [i_in] + list(up[np.argsort(ux)]) + [i_out]
        # lid-side neighbour set per margin vertex (non-bag, non-margin, above)
        ms = set(mv.tolist()); lid = []
        for v in order:
            cand = [j for j in nb[v] if not bag[j] and j not in ms]
            if not cand: cand = [j for j in nb[v] if not bag[j]]
            lid.append(cand)
        strips.append((ei, sgn, order, lid))
    K = 30; U = np.linspace(q.get('u0', 0.05), 1.0, K)
    samp = []
    for ei, sgn, order, lid in strips:
        pts = B[order]; seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); sarc = np.concatenate([[0], np.cumsum(seg)]); sarc /= sarc[-1]
        j = np.clip(np.searchsorted(sarc, U) - 1, 0, len(order) - 2); f = (U - sarc[j]) / (sarc[j + 1] - sarc[j])
        samp.append((j, f))
    def ribbon(C):
        V = []
        for (ei, sgn, order, lid), (j, f) in zip(strips, samp):
            c = c1[ei]; pts = C[order]; m = len(order)
            O = []
            for k, v in enumerate(order):
                o = np.mean(C[lid[k]], axis=0) - pts[k]; nrm = pts[k] - c; nrm /= np.linalg.norm(nrm)
                o -= nrm * min(o @ nrm, 0.0); L = np.linalg.norm(o)
                O.append(o / L if L > 1e-7 else np.array([0, 0, 1.0]))
            O = np.array(O); O[0] = O[1]; O[-1] = O[-2]
            for _ in range(3): O[1:-1] = (O[:-2] + 2 * O[1:-1] + O[2:]) / 4
            for _ in range(2): pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4
            Ps = pts[j] * (1 - f[:, None]) + pts[j + 1] * f[:, None]; Os = O[j] * (1 - f[:, None]) + O[j + 1] * f[:, None]
            Os /= np.linalg.norm(Os, axis=1)[:, None]
            Ns = Ps - c; Ns /= np.linalg.norm(Ns, axis=1)[:, None]
            th = np.interp(U, [0, 0.10, 0.25, 0.60, 0.9, 1.0], [0.0, q['t_in'] * 0.3, q['t_in'], q['t_mid'], q['t_out'], q['t_out'] * 0.95])
            inner = list(Ps - Os * q['over'] + Ns * q['lift']); outer = list(Ps + Os * th[:, None] + Ns * (q['lift'] + 0.0003))
            tang = np.array([sgn * 0.85, 0.35, 0.25]); tang /= np.linalg.norm(tang); upv = Os[-1]
            for fw, tf in ((0.35, 0.75), (0.7, 0.4), (1.0, 0.0)):
                base = Ps[-1] + tang * q['wing'] * fw + upv * q['wing_up'] * fw ** 1.5 + Ns[-1] * q['lift']
                inner.append(base - upv * q['t_out'] * tf * 0.30); outer.append(base + upv * q['t_out'] * tf * 0.80)
            V.append((np.array(inner), np.array(outer)))
        return V
    def flat(V): return np.concatenate([np.concatenate([a, b]) for a, b in V])
    V0 = ribbon(B); verts = flat(V0); faces = []; off = 0
    for a, b in V0:
        m = len(a)
        for k in range(m - 1): faces.append((off + k, off + k + 1, off + m + k + 1, off + m + k))
        off += 2 * m
    mesh = bpy.data.meshes.new('LashLine'); mesh.from_pydata([tuple(v) for v in verts], [], faces); mesh.update()
    ob = bpy.data.objects.new('LashLine', mesh); bpy.context.scene.collection.objects.link(ob)
    ob.shape_key_add(name='Basis'); nk = 0
    for kb in kbs[1:]:
        C = co_of(kb); vk = flat(ribbon(C))
        if np.abs(vk - verts).max() < 2e-5: continue
        k2 = ob.shape_key_add(name=kb.name); k2.data.foreach_set('co', vk.ravel()); nk += 1
    g = ob.vertex_groups.new(name='Head'); g.add(list(range(len(verts))), 1.0, 'REPLACE')
    ob.parent = arm; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    m = bpy.data.materials.new('MH_LashLine'); m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.012, 0.008, 0.008, 1); m.use_backface_culling = False
    mesh.materials.append(m)
    for p in mesh.polygons: p.use_smooth = True
    print('LASHLINE verts', len(verts), 'keys', nk)
