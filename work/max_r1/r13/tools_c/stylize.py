"""Stylisation of the MakeHuman head, defined in FINAL space (after the head similarity SIM): x lateral, -y front, z up.
All maps are smooth spatial warps applied to every shape key, so expressions stay consistent."""
import numpy as np, json, os
S = 0.97   # Max: male MH head is ~17 % larger than the female base; same final head size as Jade (turnarounds share pixel anchors)
J_MH = np.array([0.0, -0.0132, 1.395]); J_FIN = np.array([0.0, 0.017, 1.404])
def SIM(p): return J_FIN + S * (p - J_MH)
P = dict(
    chin=1.3818, crown=1.6006, eye_z=1.4913, eye_x=0.0308, eye_y=-0.0768, eye_r=0.0163,  # final-space landmarks of the MH base (cfg0)
    feat_down=0.016,        # facial features slide down (taller forehead, shorter lower face); chin + crown fixed
    sx_chin=1.05, sx_jaw=0.95, sx_cheek=0.96, sx_eye=1.07, sx_top=1.06,   # lateral scale profile
    sy_top=1.03,            # cranium depth
    eye_s=1.34, eye_hw=0.0175, eye_hh=0.0065, eye_in=0.001, eye_far=0.088, eye_dn=0.009, eye_up=0.0155,   # eye similarity scale, falloff radii, outward shift, extra vertical opening
    eye_ball=1.74, eye_back=0.85,          # eyeball scale
    nose_s=1.12, nose_sy=1.0, nose_c=(0.0, -0.118, 1.448), nose_r0=0.010, nose_r1=0.030, nose_depth=0.016,
    mouth_c=(0.0, -0.11, 1.41), muz_r0=0.008, muz_r1=0.030, muz_depth=0.012, muz_sy=0.62,
    neck_s=1.0, neck_w=0.80, chin_w=0.12, mouth_wx=0.04, wrap=0.015, prof_k=1.0, neck_set=0.058, nose_sig=0.016, ear_sc=1.08, lobe_dn=0.0040, lobe_w=0.22, lobe_out=0.0015, neck_x=1.5, ear_flat=0.95, ear_xa=0.070, ear_out=0.0, top_up=0.006, neck_back=0.022, jaw_a=0.915, jaw_b=1.105, jaw_lv=0.28, jaw_n=1.63, sil_eye=0.5, neck_d=0.90, ear_dn=0.008, tuck=0.0, tuck_z=0.020, tuck_h=0.024, chin_up=0.0, d_under=0.016, d_chin=0.018, d_mouth=0.015, d_nose=0.001, smile=0.14, teeth_s=(0.70, 0.88, 0.86), teeth_d=(0.0, 0.013, 0.0040), tongue_dn=0.004, tongue_back=0.012, neck_z0=1.33, neck_z1=1.385,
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
    p[:, 0] *= 1 + q['mouth_wx'] * np.exp(-((z2 - (q['chin'] + 0.033)) / 0.011) ** 2) * sstep(-0.04, -0.07, p[:, 1]) * sstep(0.075, 0.04, np.abs(p[:, 0]))    # r13c wider mouth
    p[:, 0] *= 1 + q['chin_w'] * np.exp(-((z2 - (q['chin'] + 0.010)) / 0.020) ** 2) * sstep(-0.035, -0.07, p[:, 1])     # r13b broader chin front
    # jaw-angle tuck: pull the outer contour in around mouth height so the cheek runs to the chin in one curve (heart shape)
    ax = np.abs(p[:, 0]); zj = q['chin'] + q['tuck_z']
    wz = np.exp(-((z2 - zj) / q['tuck_h']) ** 2) * (p[:, 1] < 0.03)
    p[:, 0] *= 1 - q['tuck'] * wz * sstep(0.028, 0.062, ax)
    # r13b: lower-face length. Monotone remap of z below the eye line (chin, mouth, nose knots move down; neck base fixed -> shorter neck)
    c0 = q['chin']; zn = [c0 - 0.075, c0 - 0.03, c0, c0 + 0.03, ze - 0.045, ze - 0.012, ze + 0.025, zt, zt + 1.0]
    zm = [zn[0], zn[1] - q['d_under'], c0 - q['d_chin'], zn[3] - q['d_mouth'], zn[4] - q['d_nose'], zn[5], zn[6], zt + q['top_up'], zt + 1.0 + q['top_up']]      # top_up: slightly taller forehead/cranium (Jade 12-04)
    p[:, 2] = pchip(z2, zn, zm)
    # ears lower (concept: ear top just under the eye line)
    ax0 = np.abs(p[:, 0]); we = sstep(0.070, 0.082, ax0) * sstep(c0 + 0.02, c0 + 0.05, z2) * (1 - sstep(ze + 0.02, ze + 0.045, z2)) * (p[:, 1] > -0.03)
    p[:, 2] -= q['ear_dn'] * we
    # 3. cranium depth
    yc = -0.014
    sy = 1 + (q['sy_top'] - 1) * sstep(q['eye_z'], q['crown'] - 0.03, z2)
    p[:, 1] = yc + (p[:, 1] - yc) * sy
    # neck slimmer
    nk = sstep(q['neck_z0'] - 0.05, q['neck_z0'], z) * (1 - sstep(q['neck_z1'] - 0.02, q['neck_z1'] + 0.01, z)) * (p[:, 1] > -0.075) * (np.abs(p[:, 0]) < 0.1)
    na = np.array([0.0, 0.012])
    p[:, 0] *= 1 + (q['neck_s'] - 1) * nk
    if NECK is not None and len(p) == len(NECK[0]):       # r13b: slim the neck by its skin weight so the jaw overhangs it (jaw verts are Head-weighted)
        w = NECK[0]; yc_ = NECK[1]
        p[:, 0] *= 1 + (q['neck_w'] - 1) * w
        p[:, 1] = yc_ + (p[:, 1] - yc_) * (1 + (q['neck_d'] - 1) * w)
        p[:, 1] += q['neck_back'] * w * sstep(yc_ + 0.01, yc_ - 0.03, p[:, 1])      # neck front set back under the jaw (concept profile)
    if SIL is not None: p[:, 0] *= np.interp(p[:, 2], SIL[0], SIL[1])
    if EAR is not None and len(p) == len(EAR):          # r13b: ears pinned closer to the head
        ec_ = p[EAR].mean(0) if EAR.any() else 0; 
        for sg_ in (1, -1):
            ke_ = EAR & (p[:, 0] * sg_ > 0); c_ = p[ke_].mean(0); p[ke_, 1] = c_[1] + (p[ke_, 1] - c_[1]) * q['ear_sc']; p[ke_, 2] = c_[2] + 0.004 + (p[ke_, 2] - c_[2]) * q['ear_sc']
            # earlobe (Jade 12-04): clearly defined, free-hanging, slightly larger than average, like a textbook ear diagram
            zl_ = p[ke_, 2].min(); zh_ = p[ke_, 2].max(); tl_ = sstep(zl_ + 0.36 * (zh_ - zl_), zl_ + 0.05 * (zh_ - zl_), p[ke_, 2])
            cl_ = p[ke_][tl_ > 0.5].mean(0) if (tl_ > 0.5).any() else c_
            p[ke_, 2] -= q['lobe_dn'] * tl_; p[ke_, 1] = cl_[1] + (p[ke_, 1] - cl_[1]) * (1 + q['lobe_w'] * tl_); p[ke_, 0] += sg_ * q['lobe_out'] * tl_
        ax_ = np.abs(p[:, 0]); k_ = EAR & (ax_ > q['ear_xa'])
        p[k_, 0] = np.sign(p[k_, 0]) * (q['ear_xa'] + (ax_[k_] - q['ear_xa']) * q['ear_flat'] + q['ear_out'] * sstep(q['ear_xa'], q['ear_xa'] + 0.008, ax_[k_]))
    return p
NECK = None
SIL = None
EAR = None
def jaw_curve(z, q=P):
    """target front-view half-width of the face below the cheek level (superellipse measured on the concept portrait)."""
    a = q['jaw_a'] * q['iod_f']; b = q['jaw_b'] * q['iod_f']; lv = q['ze_f'] - q['jaw_lv'] * q['iod_f']; n = q['jaw_n']
    t = np.clip((lv - z) / b, 0, 1)
    return a * (1 - t ** n) ** (1 / n)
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
PROF = None
REFP = [(30,35),(40,32),(50,35),(60,36),(70,42),(80,52),(90,64),(100,68),(110,66),(120,57),(130,40),(140,39),(150,42),(160,44),(170,39),(180,33),(190,34),(200,26),(210,19),(220,18),(230,17),(240,15),(250,11),(260,2)]
# concept profile (assets/concepts/jade_turn_r1/head_profile_r.png): px below the eye row, px forward of the CORNEA front (x 728); eye-to-chin = 265 px
REFPOS = {}
def W_prof(p, q=P):
    """midline profile fit (broad field + narrow nose field) + throat/neck. All weights come from the REST shape (REFPOS, by vertex count) so expression keys keep their deltas."""
    if PROF is None: return p
    zs, dyb, sgb, dyn, ymid = PROF; out = p.copy(); r = REFPOS.get(len(p), p)
    db = np.interp(r[:, 2], zs, dyb, left=0, right=0); sb = np.interp(r[:, 2], zs, sgb); dn = np.interp(r[:, 2], zs, dyn, left=0, right=0); ym = np.interp(r[:, 2], zs, ymid)
    fr = sstep(0.07, 0.025, r[:, 1] - ym)
    dd = (db * np.exp(-(r[:, 0] / sb) ** 2) + dn * np.exp(-(r[:, 0] / q['nose_sig']) ** 2)) * fr
    out[:, 1] += dd
    out[:, 1] += q['wrap'] * np.clip(np.abs(r[:, 0]) / 0.07, 0, 1.25) ** 2 * sstep(0.0, -0.05, r[:, 1]) * sstep(q['chin'] - 0.01, q['chin'] + 0.035, r[:, 2])    # r13c: face wraps back toward the temples so eyes/cheeks read in profile
    zb = q['chin_bz']; ynf = q['chin_fy'] + q['neck_set']; r1 = r[:, 1] + dd
    wx = sstep(0.075, 0.045, np.abs(r[:, 0])); t = sstep(zb - 0.075, zb - 0.050, r[:, 2]); g = sstep(0.002, 0.012, zb - r[:, 2])
    push = np.maximum(0.0, ynf - r1) * t * wx * g
    out[:, 1] += push
    out[:, 0] *= 1 + (q['neck_x'] - 1) * sstep(zb + 0.004, zb - 0.012, r[:, 2]) * sstep(ynf - 0.012, ynf - 0.002, r1 + push)
    return out
def F(p, q=P):
    # r13c: head warps fade out beyond |x| 0.11-0.15 (r13b's z-remap/SIL table stretched the T-pose hands, which sit at head-warp heights)
    o = W_prof(W_nose(W_eyes(W_global(p, q), q), q), q); m = sstep(0.15, 0.11, np.abs(p[:, 0]))[:, None]
    return p + (o - p) * m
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
    global NECK
    _b = bpy.data.objects['Body']; _gi = {x.name: x.index for x in _b.vertex_groups}; _w = np.zeros(len(_b.data.vertices))
    for v in _b.data.vertices:
        for g in v.groups:
            if g.group == _gi.get('Neck', -1): _w[v.index] = g.weight
    _c = np.array([list(v.co) for v in _b.data.vertices]); _m = _w > 0.5
    global SIL
    SIL = None; _hw = np.zeros(len(_w)); _ear = np.zeros(len(_w), bool)
    for v in _b.data.vertices:
        for g in v.groups:
            if g.group == _gi.get('Head', -1): _hw[v.index] = g.weight
            if g.group == _gi.get('ears', -1) and g.weight > 0.3: _ear[v.index] = True
    NECK = None; _pw = W_global(_c.astype('d')); _e2 = W_eyes(_pw)
    _ex = np.array([[P['eye_x'], P['eye_y'], P['eye_z']]]); _exf = W_eyes(W_global(_ex))[0]
    P['iod_f'] = float(2 * _exf[0]) ; P['ze_f'] = float(_exf[2])
    _m = (_hw > 0.6) & ~_ear & (_pw[:, 1] < 0.03)
    _lv = P['ze_f'] - P['jaw_lv'] * P['iod_f']; _bb = P['jaw_b'] * P['iod_f']
    _zs = np.linspace(_lv - _bb * 0.94, P['ze_f'] + 0.012, 28); _fs = []
    for _z in _zs:
        _k = _m & (np.abs(_pw[:, 2] - _z) < 0.004); _meas = np.abs(_pw[_k, 0]).max() if _k.any() else 0
        _t = jaw_curve(_z); _f = _t / _meas if _meas > 1e-4 else 1.0
        _f = 1 + (_f - 1) * (1 - sstep(_lv - 0.016, _lv - 0.002, _z))
        _fs.append(float(np.clip(_f, 0.6, 1.4)))
    _fs = np.convolve(np.r_[_fs[0], _fs, _fs[-1]], [0.25, 0.5, 0.25], 'valid'); _fs[-1] = 1.0 + (_fs[-1] - 1) * 1.0
    _zs = np.r_[_zs[0] - 0.05, _zs[0] - 0.02, _zs, P['ze_f'] + 0.04]; _fs = np.r_[1.0, _fs[0], _fs, 1.0]
    SIL = (_zs, _fs)
    global EAR
    EAR = _ear.copy()
    global PROF
    PROF = None; _pf = F(_c.astype('d')); _mid = (np.abs(_pf[:, 0]) < 0.005) & (_hw > 0.5)
    _chin = _pf[_mid & (_pf[:, 1] < _pf[_mid, 1].min() + 0.05), 2].min(); _sc = (P['ze_f'] - _chin) / 265.0
    _ec = eye_centres()[1]; _ycor = float(_ec[0][1] - P['eye_r'] * P['eye_ball']); _rows = []
    for _dz, _dx in REFP:
        _z = P['ze_f'] - _dz * _sc; _k = _mid & (np.abs(_pf[:, 2] - _z) < 0.004)
        if not _k.any(): continue
        _y = _pf[_k, 1].min(); _rows.append((_z, (_ycor - _dx * _sc) - _y, _dz, _y))
    _rows = np.array(_rows); _nose = (_rows[:, 2] >= 66) & (_rows[:, 2] <= 128)
    _b = np.interp(_rows[:, 2], _rows[~_nose, 2], _rows[~_nose, 1]); _n = np.where(_nose, _rows[:, 1] - _b, 0.0)
    _b = np.clip(_b * P['prof_k'], -0.022, 0.022); _n = np.clip(_n * P['prof_k'], -0.016, 0.030); print('PROF nose mm', np.round(_n * 1000, 1), 'broad', np.round(_b * 1000, 1))
    _sm = lambda a: np.convolve(np.r_[a[0], a, a[-1]], [0.25, 0.5, 0.25], 'valid')
    _b = _sm(_b); _n = _sm(_n); _sg = np.interp(_rows[:, 2], [30, 60, 85, 110], [0.011, 0.018, 0.040, 0.050])
    _fade = np.clip((_rows[:, 2] - 22) / 20.0, 0, 1); _b = _b * _fade
    P['chin_bz'] = float(_chin); _o = np.argsort(_rows[:, 0])
    PROF = (_rows[_o, 0], _b[_o], _sg[_o], _n[_o], _rows[_o, 3]); print('PROF broad mm', np.round(_b * 1000, 1).tolist(), 'nose mm', np.round(_n * 1000, 1).tolist(), 'ycor', _ycor)
    REFPOS[len(_pf)] = _pf.copy(); P['chin_fy'] = -1.0; _pf2 = W_prof(_pf)
    P['chin_fy'] = float(_pf2[_mid & (np.abs(_pf2[:, 2] - _chin - 0.012) < 0.006), 1].min())
    print('SIL', np.round(_fs, 2).tolist(), 'iod', P['iod_f'], 'ze', P['ze_f'])
    _wn = _w / max(_w.max(), 1e-6); _mn = _wn > 0.6
    NECK = (np.clip(_wn * 1.15, 0, 1) ** 0.8, float(_c[_mn, 1].mean())); print('NECK verts', int(_mn.sum()), 'wmax', _w.max(), 'yc', NECK[1], 'z', _c[_mn, 2].min(), _c[_mn, 2].max())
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
            if dd > -0.0038: out[i] = np.array(loc) - np.array(nor) * 0.0038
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
