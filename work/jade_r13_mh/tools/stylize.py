"""Stylisation of the MakeHuman head, defined in FINAL space (after the head similarity SIM): x lateral, -y front, z up.
All maps are smooth spatial warps applied to every shape key, so expressions stay consistent."""
import numpy as np, json, os
S = 1.14
J_MH = np.array([0.0, -0.023, 1.235]); J_FIN = np.array([0.0, 0.017, 1.404])
def SIM(p): return J_FIN + S * (p - J_MH)
P = dict(
    chin=1.3818, crown=1.6006, eye_z=1.4913, eye_x=0.0308, eye_y=-0.0768, eye_r=0.0163,  # final-space landmarks of the MH base (cfg0)
    feat_down=0.016,        # facial features slide down (taller forehead, shorter lower face); chin + crown fixed
    sx_chin=0.92, sx_jaw=0.94, sx_cheek=0.92, sx_eye=1.07, sx_top=1.06,   # lateral scale profile
    sy_top=1.03,            # cranium depth
    eye_s=1.3, eye_hw=0.0175, eye_hh=0.0065, eye_in=0.001, eye_far=0.088, eye_dn=0.012, eye_up=0.017,   # eye similarity scale, falloff radii, outward shift, extra vertical opening
    eye_ball=1.7, eye_back=0.85,          # eyeball scale
    nose_s=0.90, nose_sy=0.85, nose_c=(0.0, -0.118, 1.448), nose_r0=0.010, nose_r1=0.030, nose_depth=0.016,
    mouth_c=(0.0, -0.11, 1.41), muz_r0=0.008, muz_r1=0.030, muz_depth=0.012, muz_sy=0.62,
    neck_s=0.82, tuck=-0.09, tuck_z=0.020, tuck_h=0.024, chin_up=0.006, smile=0.15, teeth_s=(0.86, 0.88, 0.86), teeth_d=(0.0, 0.0075, -0.0012), tongue_dn=0.004, tongue_back=0.012, neck_z0=1.33, neck_z1=1.385,
)
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def W_global(p, q=P):
    p = p.copy(); z = p[:, 2]
    head = sstep(q['chin'] - 0.035, q['chin'] + 0.01, z)          # 0 below the jaw
    # 1. features down: cos^2 bump centred on the eye line
    lo = q['eye_z'] - q['chin']; hi = q['crown'] - q['eye_z']
    t = np.where(z < q['eye_z'], (z - q['eye_z']) / lo, (z - q['eye_z']) / hi)
    bump = np.where(np.abs(t) < 1, np.cos(np.clip(t, -1, 1) * np.pi / 2) ** 2, 0.0)
    z2 = z - q['feat_down'] * bump
    # 2. lateral profile (piecewise smooth in z)
    zc, zk, ze, zt = q['chin'], q['chin'] + 0.055, q['eye_z'] - q['feat_down'], q['crown']
    kx = [zc - 0.03, zc, zc + 0.022, zk, ze, zt]; ky = [1.0, q['sx_chin'], q['sx_jaw'], q['sx_cheek'], q['sx_eye'], q['sx_top']]
    sx = pchip(z2, kx, ky)
    # smooth the piecewise-linear profile a little by blending with a wider sample
    sxa = np.interp(z2 + 0.012, kx, ky)
    sxb = np.interp(z2 - 0.012, kx, ky)
    sx = (sx * 2 + sxa + sxb) / 4
    p[:, 0] *= sx
    # jaw-angle tuck: pull the outer contour in around mouth height so the cheek runs to the chin in one curve (heart shape)
    ax = np.abs(p[:, 0]); zj = q['chin'] + q['tuck_z']
    wz = np.exp(-((z2 - zj) / q['tuck_h']) ** 2) * (p[:, 1] < 0.03)
    p[:, 0] *= 1 - q['tuck'] * wz * sstep(0.028, 0.062, ax)
    p[:, 2] = z2 + q['chin_up'] * np.exp(-((z2 - q['chin']) / 0.022) ** 2) * sstep(0.03, -0.03, p[:, 1])
    # 3. cranium depth
    yc = -0.014
    sy = 1 + (q['sy_top'] - 1) * sstep(q['eye_z'], q['crown'] - 0.03, z2)
    p[:, 1] = yc + (p[:, 1] - yc) * sy
    # neck slimmer
    nk = sstep(q['neck_z0'] - 0.05, q['neck_z0'], z) * (1 - sstep(q['neck_z1'] - 0.02, q['neck_z1'] + 0.01, z)) * (p[:, 1] > -0.075) * (np.abs(p[:, 0]) < 0.1)
    na = np.array([0.0, 0.012])
    p[:, 0] *= 1 + (q['neck_s'] - 1) * nk
    return p
def _ec(q=P):
    c = np.array([[q['eye_x'], q['eye_y'], q['eye_z']], [-q['eye_x'], q['eye_y'], q['eye_z']]]); return c, None
def eye_centres(q=P):
    c, _ = _ec(q)
    c2 = W_eyes(W_global(c, q), q); c2[:, 1] += q['eye_r'] * (q['eye_ball'] - 1) * q['eye_back']
    return c, c2
def W_nose(p, q=P):
    """nose + muzzle: weights depend on (x, z) only, so skin and the mouth/nostril interiors behind it move together.
    In-plane shrink of the nose about its centre, and depth compression of everything in front of a base plane."""
    c = np.array(q['nose_c'])          # measured AFTER W_global (tip of the nose, final space)
    out = p.copy()
    r = np.hypot(p[:, 0] - c[0], p[:, 2] - c[2])
    w = (1 - sstep(q['nose_r0'], q['nose_r1'], r)) * (p[:, 1] < c[1] + 0.05)
    out[:, 0] = c[0] + (p[:, 0] - c[0]) * (1 + (q['nose_s'] - 1) * w)
    out[:, 2] = c[2] + (p[:, 2] - c[2]) * (1 + (q['nose_s'] - 1) * w)
    by = c[1] + q['nose_depth']
    dy = p[:, 1] - by
    out[:, 1] = by + np.where(dy < 0, dy * (1 + (q['nose_sy'] - 1) * w), dy)
    # muzzle (mouth area) flatten: compress depth in front of a plane, weights in (x, z)
    mc = np.array(q['mouth_c'])
    rm = np.hypot((out[:, 0] - mc[0]) / 1.5, out[:, 2] - mc[2])
    wm = (1 - sstep(q['muz_r0'], q['muz_r1'], rm)) * (p[:, 1] < mc[1] + 0.06)
    bym = mc[1] + q['muz_depth']
    dy = out[:, 1] - bym
    out[:, 1] = bym + np.where(dy < 0, dy * (1 + (q['muz_sy'] - 1) * wm), dy)
    return out
def pchip(x, xs, ys):
    """monotone cubic (Fritsch-Carlson) interpolation, clamped outside."""
    xs = np.asarray(xs, float); ys = np.asarray(ys, float); h = np.diff(xs); dl = np.diff(ys) / h
    m = np.zeros_like(xs); m[1:-1] = np.where(dl[:-1] * dl[1:] > 0, 2 * dl[:-1] * dl[1:] / (dl[:-1] + dl[1:] + 1e-30), 0.0); m[0] = dl[0]; m[-1] = dl[-1]
    xc = np.clip(x, xs[0], xs[-1]); i = np.clip(np.searchsorted(xs, xc) - 1, 0, len(xs) - 2)
    t = (xc - xs[i]) / h[i]; t2 = t * t; t3 = t2 * t
    y = (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h[i] * m[i + 1]
    return y + (x - xc)
def W_eyes(p, q=P):
    """eye enlargement as two monotone 1-D remaps (x within the eye band, z across the face width): cannot fold, and is
    independent of depth so the eye bag / interiors follow the lids."""
    c0, _ = _ec(q); cg = W_global(c0, q); cx = cg[0][0]; cz = cg[0][2]
    hw = q['eye_hw']; hh = q['eye_hh']; s = q['eye_s']
    xin = cx - hw; xout = cx + hw; far = q['eye_far']
    nx_in = xin + q['eye_in']; nx_out = nx_in + 2 * hw * s
    out = p.copy(); ax = np.abs(p[:, 0]); sg = np.sign(p[:, 0])
    X = pchip(ax, [0, 0.004, xin, xout, far, far + 0.03], [0, 0.004, nx_in, nx_out, far, far + 0.03])
    fd = 1 - sstep(cg[0][1] + 0.03, cg[0][1] + 0.075, p[:, 1])
    wz = (1 - sstep(0.022, 0.060, np.abs(p[:, 2] - cz))) * fd
    out[:, 0] = sg * (ax + (X - ax) * wz)
    a = q['eye_dn']; b = q['eye_up']
    Z = pchip(p[:, 2], [cz - 0.085, cz - 0.060, cz - hh, cz + hh, cz + 0.065, cz + 0.09], [cz - 0.085, cz - 0.060, cz - hh - a, cz + hh + b, cz + 0.065, cz + 0.09])
    wx = (1 - sstep(0.066, 0.092, ax)) * fd
    out[:, 2] = p[:, 2] + (Z - p[:, 2]) * wx
    return out
def F(p, q=P): return W_nose(W_eyes(W_global(p, q), q), q)
BAG = None
def push_out(p, q=P, ref=None):
    """keep skin outside the (scaled) eyeballs; verts that hugged the ball in ref keep hugging it."""
    c0, c1 = eye_centres(q); R = q['eye_r'] * q['eye_ball']
    out = p.copy()
    for i in range(2):
        d = out - c1[i]; r = np.linalg.norm(d, axis=1)
        m = (r < R + 0.0004) & (d[:, 1] < R * 0.35) & ~BAG
        out[m] = c1[i] + d[m] / r[m, None] * (R + 0.0004)
    return out
def measure(bpy):
    E = bpy.data.objects['Eyes']; ev = np.array([list(v.co) for v in E.data.vertices]); ev = ev[ev[:, 0] > 0]
    R = (ev[:, 0].max() - ev[:, 0].min()) / 2
    P.update(eye_r=float(R), eye_x=float((ev[:, 0].max() + ev[:, 0].min()) / 2), eye_z=float((ev[:, 2].max() + ev[:, 2].min()) / 2), eye_y=float(ev[:, 1].min() + R))
    b = bpy.data.objects['Body']; co = np.array([list(v.co) for v in b.data.vertices])
    front = co[(np.abs(co[:, 0]) < 0.006) & (co[:, 2] > P['eye_z'] - 0.16)]
    fy = front[:, 1].min(); chin = front[front[:, 1] < fy + 0.04][:, 2].min()
    P.update(chin=float(chin), crown=float(co[:, 2].max()))
    fw = W_eyes(W_global(front))
    nose = fw[np.argmin(fw[:, 1])]
    P['nose_c'] = (0.0, float(nose[1]), float(nose[2]) + 0.003)
    g = {x.name: x.index for x in b.vertex_groups}['lips']
    lv = W_eyes(W_global(np.array([list(v.co) for v in b.data.vertices if any(q.group == g and q.weight > 0.3 for q in v.groups)])))
    P['mouth_c'] = (0.0, float(lv[:, 1].min()), float((lv[:, 2].min() + lv[:, 2].max()) / 2))
    print('MEASURE', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in P.items() if k in ('eye_r', 'eye_x', 'eye_y', 'eye_z', 'chin', 'crown', 'nose_c', 'mouth_c')})
def bake_smile(bpy, amt):
    for o in bpy.data.objects:
        if o.type != 'MESH' or not o.data.shape_keys: continue
        kbs = o.data.shape_keys.key_blocks; kb = kbs.get('u_mouth-corner-puller')
        if kb is None: continue
        n = len(o.data.vertices); a0 = np.empty(n * 3, 'f'); a1 = np.empty(n * 3, 'f'); kbs[0].data.foreach_get('co', a0); kb.data.foreach_get('co', a1)
        d = (a1 - a0) * amt
        for k in kbs:
            if k.name == kb.name: continue
            a = np.empty(n * 3, 'f'); k.data.foreach_get('co', a); k.data.foreach_set('co', a + d)
        kbs[0].data.foreach_get('co', a0); o.data.vertices.foreach_set('co', a0); o.data.update()
def apply(bpy, arm, each_key, bones):
    bake_smile(bpy, P['smile'])
    measure(bpy)
    global BAG
    body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices)
    co = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype('d')
    nr = np.empty(n * 3, 'f'); me.vertices.foreach_get('normal', nr); nr = nr.reshape(-1, 3).astype('d')
    c0_, _ = eye_centres(); BAG = np.zeros(n, bool)
    for i in range(2):
        d = co - c0_[i]; r = np.linalg.norm(d, axis=1)
        BAG |= (r < P['eye_r'] * 1.7) & ((nr * d).sum(1) / np.maximum(r, 1e-9) < -0.15)
    g = body.vertex_groups.new(name='eyebag'); g.add([int(i) for i in np.where(BAG)[0]], 1.0, 'REPLACE')
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    polys = [tuple(pl.vertices) for pl in me.polygons]
    bvh = BVHTree.FromPolygons([tuple(c) for c in co], polys)
    INNER = np.zeros(n, bool)
    cand = np.where((co[:, 2] > P['chin'] - 0.005) & (co[:, 2] < P['eye_z'] - 0.012) & (np.abs(co[:, 0]) < 0.05) & (co[:, 1] < 0.0) & ~BAG)[0]
    for i in cand:
        c = co[i]; hit = 0
        for d in (np.array([c[0], c[1] + 0.02, 0.0]), np.array([0.0, -1.0, 0.0]), np.array([c[0] * 0.5, c[1] + 0.02, -0.03])):
            d = d / np.linalg.norm(d)
            loc, nor, idx, dist = bvh.ray_cast(Vector(c + d * 0.2), Vector(-d))
            if idx is not None and dist < 0.2 - 0.0025: hit += 1
        if hit == 3: INNER[i] = True
    g = body.vertex_groups.new(name='inner'); g.add([int(i) for i in np.where(INNER)[0]], 1.0, 'REPLACE')
    print('INNER verts', int(INNER.sum()))
    skin_polys = [pl for pl in polys if not INNER[list(pl)].any() and not BAG[list(pl)].any() and co[list(pl), 2].min() > P['chin'] - 0.03 and co[list(pl), 1].max() < 0.02]
    inner_idx = np.where(INNER)[0]
    def fix_inner(out):
        bv = BVHTree.FromPolygons([tuple(c) for c in out], skin_polys)
        for i in inner_idx:
            loc, nor, idx, dist = bv.find_nearest(Vector(out[i]))
            if loc is None or dist > 0.02: continue
            dd = (out[i] - np.array(loc)) @ np.array(nor)
            if dd > -0.0022: out[i] = np.array(loc) - np.array(nor) * 0.0022
        return out
    print('BAG verts', int(BAG.sum()))
    each_key(body, lambda p: fix_inner(push_out(F(p))))
    if 'Lashes' in bpy.data.objects: each_key(bpy.data.objects['Lashes'], F)
    TG = bpy.data.objects['Tongue']; gc = F(np.array([list(v.co) for v in TG.data.vertices])); gtop = gc[:, 2].max(); gbot = gc[:, 2].min(); gc = gc.mean(0)
    def tong(p):
        o = F(p); o[:, 2] = gbot + (o[:, 2] - gbot) * 0.55 - P['tongue_dn']; o[:, 1] += P['tongue_back']; o[:, 0] = gc[0] + (o[:, 0] - gc[0]) * 0.85
        return o
    each_key(TG, tong)
    T = bpy.data.objects['Teeth']
    kb = T.data.shape_keys.key_blocks.get('u_mouth-open') if T.data.shape_keys else None
    if kb is not None:                      # lower teeth + gum read as a white slab in open mouths: drop them (anime mouth)
        import bmesh
        nt = len(T.data.vertices); a0 = np.empty(nt * 3, 'f'); a1 = np.empty(nt * 3, 'f')
        T.data.shape_keys.key_blocks[0].data.foreach_get('co', a0); kb.data.foreach_get('co', a1)
        low = np.abs(a1 - a0).reshape(-1, 3).max(1) > 0.0008
        bm = bmesh.new(); bm.from_mesh(T.data); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[v for v, l in zip(bm.verts, low) if l], context='VERTS'); bm.to_mesh(T.data); bm.free()
        print('TEETH lower removed', int(low.sum()), 'of', nt)
    tc = F(np.array([list(v.co) for v in T.data.vertices])).mean(0)
    each_key(T, lambda p: tc + (F(p) - tc) * np.array(P['teeth_s']) + np.array(P['teeth_d']))
    c0, c1 = eye_centres()
    E = bpy.data.objects['Eyes']
    def eyef(p):
        out = p.copy()
        for i, m in enumerate((p[:, 0] > 0, p[:, 0] < 0)):
            out[m] = c1[i] + P['eye_ball'] * (p[m] - c0[i])
        return out
    each_key(E, eyef)
    def bf(p):
        i = 0 if p[0, 0] > 0 else 1
        return c1[i] + (p - c0[i])
    bones(bf, only=('LeftEye', 'RightEye'))
