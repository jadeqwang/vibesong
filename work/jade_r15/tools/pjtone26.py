# pjtone26.py : r23 lead3. PROFILE-gated under-jaw / neck shadow (paint_skin pj_*; mask = 1 - COLOR.a of the Body vertex colour 'o24'; default off = q8 bit for bit).
# Why: in profile the model's outline is on the drawn outline, but the drawings shade everything below one diagonal chin -> earlobe line (soft jaw line, shadowed under-jaw, half-lit
# neck) while the camera-following light leaves the under-jaw lit: jaw + under-jaw read as one heavy, long lower face with a low jaw corner. The front / 3/4 views get their neck
# shadow from the neck_* term (gated off towards profile), so this one is gated ON towards profile only (yaw0..yaw1 from the face axis): front and 3/4 renders do not change.
#   .venv/bin/python tools/pjtone26.py solve SRC [out=build/pjtone26_SRC.npz sig=7 cap=0.9 yup=0.014]   (needs build/SRC_base.npz, build/SRC_fit.npz, metric/out/SRC/head_profile_{l,r}.png)
#       per profile view: L = log(lowpass(render) / lowpass(drawing)) in linear light over pixels that are skin in both; sampled at the visible Body vertices of that side inside the
#       zone (below the drawn jaw line + yup, above the collar, not ear); luminance darkening d >= 0 per vertex, unseen zone vertices filled by graph diffusion; a second pass (SRC already
#       carrying the term) refines: out = old + new. Frozen file: pos (model frame), d, rgb (per-channel ratio), line.
#   blender -b build/TAG.blend -P tools/pjtone26.py -- apply TAG FILE [amt=1 yaw0=50 yaw1=78 r=6]   (after sock24, before normsmooth24 / export_base)
#       Body vertices take d by inverse-distance interpolation from the frozen cloud (radius r mm; robust to small geometry moves), written as alpha = 1 - d of 'o24' (created white if
#       missing); look keys paint.pj_amount / pj_r / pj_g / pj_b / pj_yaw0 / pj_yaw1 written to build/TAG_look.json; glb re-exported with the sock24 options.
import sys, os, json, numpy as np
W = '/home/jade/Documents/vibesong/work/jade_r15'
if 'solve' in sys.argv:
    sys.path.insert(0, W + '/tools'); 
    from fitlib import *
    import nvdiffrast.torch as dr, jawline26, scipy.sparse as sp
    i = sys.argv.index('solve'); SRC = sys.argv[i + 1]; Q = dict(x.split('=') for x in sys.argv[i + 2:] if '=' in x); fa = lambda k, d: float(Q.get(k, d)); out = Q.get('out', f'{W}/build/pjtone26_{SRC}.npz')
    st = dict(np.load(f'{W}/build/{SRC}_fit.npz')); B_ = np.load(f'{W}/build/{SRC}_base.npz', allow_pickle=True); V = B_['Body/V'].astype(np.float64); tri = B_['Body/tri'].astype(np.int64); ears = B_['Body/w_ears'] > 0.3
    a, b, info = jawline26.drawn_line(st); print('PJTONE26 line y = %.4f + %.3f z |' % (a, b), ' | '.join(info), flush=True)
    fn = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, tri[:, k], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    sstep = lambda a_, b_, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a_) / (b_ - a_), 0, 1))
    lips = B_['Body/w_lips'] > 0.3; zone = sstep(fa('ytop', 1.49), fa('ytop', 1.49) - 0.02, V[:, 1]) * sstep(1.30, 1.325, V[:, 1]) * sstep(-0.075, -0.045, V[:, 2]) * sstep(0.118, 0.100, V[:, 2]) * ~ears * ~lips * (np.abs(V[:, 0]) > 0.004)   # side skin below the eye line: lower cheek, jaw, under-jaw, neck side
    lin = lambda im: (im[..., ::-1].astype(np.float32) / 255.0) ** 2.2; sig = fa('sig', 7)
    def lp(im, m): return cv2.GaussianBlur(im * m[..., None], (0, 0), sig) / (cv2.GaussianBlur(m, (0, 0), sig)[..., None] + 1e-6)
    acc = np.zeros((len(V), 3)); cnt = np.zeros(len(V)); tt = torch.tensor(tri, dtype=torch.int32, device='cuda')
    for v in ('head_profile_l', 'head_profile_r'):
        t = target(v); D = lin(t['raw']); R = lin(cv2.imread(f'{W}/metric/out/{SRC}/{v}.png')[..., :3]); side = 1.0 if 'profile_l' in v else -1.0
        p = T(st['cam_' + v]); Bc = cam_basis(p[0], p[1], p[2]); tg = T(st['camt_' + v]) + p[4] * Bc[0] + p[5] * Bc[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tg)
        clip, pix, _ = project(T(V), cam, 1024); c = clip.clone(); c[:, 1] = -c[:, 1]; rast, _ = dr.rasterize(ctx(), c[None], tt, (1024, 1024)); tid = rast[0, ..., 3].long().cpu().numpy() - 1; pix = pix.cpu().numpy()
        Bn = Bc.cpu().numpy(); q = pix.round().astype(int).clip(0, 1023); vis = np.zeros(len(V), bool); hit = tid[q[:, 1], q[:, 0]]
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                h = tid[(q[:, 1] + dy).clip(0, 1023), (q[:, 0] + dx).clip(0, 1023)]; vis |= (h >= 0) & (tri[np.clip(h, 0, len(tri) - 1)] == np.arange(len(V))[:, None]).any(1)
        sgn = np.sign((N[vis] @ Bn[2]).mean()); facing = (N @ Bn[2]) * sgn
        if 'side' not in Q: side = np.sign(np.median(V[vis & (np.abs(V[:, 0]) > 0.03), 0]))
        hsv = cv2.cvtColor(cv2.imread(f'{W}/metric/out/{SRC}/{v}.png')[..., :3], cv2.COLOR_BGR2HSV); Rb = cv2.imread(f'{W}/metric/out/{SRC}/{v}.png')[..., :3].astype(int)
        rskin = (Rb[..., 2] > Rb[..., 1] + 12) & (Rb[..., 1] > Rb[..., 0] + 6) & (hsv[..., 2] > 70) & (tid >= 0)
        m = cv2.erode((rskin & t['face']).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32); L = np.log((lp(R, m) + 1e-4) / (lp(D, m) + 1e-4)); ok = cv2.GaussianBlur(m, (0, 0), sig) > 0.35
        s = vis & (facing > 0.2) & (V[:, 0] * side > 0.004) & (zone > 0.02) & ok[q[:, 1], q[:, 0]]; acc[s] += L[q[s, 1], q[s, 0]]; cnt[s] += 1
        print(f'PJTONE26 {v[5:]} side {side:+.0f} zone verts seen {int(s.sum())} of {int(((zone > 0.02) & (V[:, 0] * side > 0.004)).sum())} | mean log(render/drawing) rgb', np.round(L[q[s, 1], q[s, 0]].mean(0), 3), flush=True)
    seen = cnt > 0; Lv = np.zeros((len(V), 3)); Lv[seen] = acc[seen] / cnt[seen][:, None]
    e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]); As = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V),) * 2).tocsr(); As = ((As + As.T) > 0).astype(np.float64); deg = np.maximum(np.asarray(As.sum(1)).ravel(), 1)
    X = Lv.copy(); zz = zone > 0.02
    for _ in range(300): Xn = (As @ X) / deg[:, None]; X = np.where(seen[:, None], Lv, Xn) * zz[:, None]   # fill unseen zone verts from seen ones
    lum = X @ np.array([0.3, 0.6, 0.1]); cap = fa('cap', 0.45); d = np.clip(lum, -cap, cap) * zone
    for _ in range(3): d = 0.5 * d + 0.5 * (As @ d) / deg
    w = zone > 0.5; rgb = np.clip((X[w] * lum[w, None]).sum(0) / max((lum[w] ** 2).sum(), 1e-9), 0.7, 1.4)
    if os.path.exists(f'{W}/build/{SRC}_pjtone.npz') and 'fresh' not in sys.argv:
        O = np.load(f'{W}/build/{SRC}_pjtone.npz'); d = np.clip(O['d'] + d * fa('damp', 0.8), -cap, cap); print('PJTONE26 refine pass on top of', SRC)
    k = zone > 0.02; np.savez(out, pos=V[k].astype(np.float32), d=d[k].astype(np.float32), rgb=rgb, line=np.array([a, b]))
    yl = a + b * V[:, 2]; up = w & (V[:, 1] > yl + 0.004) & (V[:, 1] < yl + 0.03); dn = w & (V[:, 1] < yl - 0.004) & (V[:, 1] > yl - 0.03)
    print(f'PJTONE26 solve {SRC}: verts {int(k.sum())} | d (log darkening wanted) p10 {np.percentile(d[w], 10):+.2f} p50 {np.median(d[w]):+.2f} p90 {np.percentile(d[w], 90):+.2f} | 4-30 mm above the drawn jaw line {d[up].mean():+.3f}, below {d[dn].mean():+.3f} | rgb {np.round(rgb, 3)} -> {out}')
else:
    import bpy
    a = sys.argv[sys.argv.index('--') + 1:]; TAG, FILE = a[1], a[2]; Q = dict(x.split('=') for x in a[3:] if '=' in x); fa = lambda k, d: float(Q.get(k, d))
    body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices); D = np.load(FILE); pos, d = D['pos'].astype(np.float64), D['d'].astype(np.float64)
    co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); M = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1)
    from mathutils import kdtree
    kd = kdtree.KDTree(len(pos))
    for i_, p in enumerate(pos): kd.insert(p, i_)
    kd.balance(); r = fa('r', 6) * 1e-3; m = np.zeros(n); DMAX = 0.5
    for i_ in np.nonzero((M[:, 1] > pos[:, 1].min() - r) & (M[:, 1] < pos[:, 1].max() + r))[0]:
        nb = kd.find_n(M[i_], 4); ww = np.array([max(1 - x[2] / r, 0) ** 2 for x in nb])
        if ww.sum() > 0: m[i_] = (ww * d[[x[1] for x in nb]]).sum() / ww.sum() * min(1.0, ww.max() * 4)
    if 'o24' not in me.color_attributes:
        ca = me.color_attributes.new('o24', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.ones(n * 4, np.float32)); me.color_attributes.active_color = ca
    ca = me.color_attributes['o24']; col = np.zeros(n * 4, np.float32); ca.data.foreach_get('color', col); col = col.reshape(-1, 4); col[:, 3] = 1.0 - (0.5 + 0.5 * np.clip(m * fa('amt', 1.0) / DMAX, -1, 1)); ca.data.foreach_set('color', col.reshape(-1)); me.color_attributes.active_color = ca; me.update()
    np.savez(f'{W}/build/{TAG}_pjtone.npz', d=m.astype(np.float32))
    lp_ = f'{W}/build/{TAG}_look.json'; lk = json.load(open(lp_)); rgb = D['rgb']; lk['paint'].update(pj_amount=1.0, pj_r=float(rgb[0]) * DMAX, pj_g=float(rgb[1]) * DMAX, pj_b=float(rgb[2]) * DMAX, pj_yaw0=fa('yaw0', 50), pj_yaw1=fa('yaw1', 78)); json.dump(lk, open(lp_, 'w'), indent=1)
    print(f'PJTONE26 apply {TAG}: verts |d| > .05: {int((np.abs(m) > 0.05).sum())}, min {m.min():+.2f} max {m.max():+.2f}, look pj_* written')
    bpy.ops.wm.save_mainfile()
    for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
    bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO', export_vertex_color='ACTIVE', export_all_vertex_colors=False)
    print('PJTONE26 exported', TAG)
