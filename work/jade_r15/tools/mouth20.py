# mouth20.py TAG [key=val ...] : r20 open-mouth prep (run after prep19.sh, before the build). Edits build/TAG_fit.npz (Vb) and build/TAG_xkeys.npz
# (backups TAG_fit_premouth.npz / TAG_xkeys_premouth.npz; always restarts from the backups).
#  A  mouth bag (MH_Inner mouth component) rebuilt as a SOCK, in the neutral AND in every x_ key: lip-border vertices stay; ring-1 vertices go to the rim of an
#     elliptical back wall (rx x ry, `back` m behind the lips) at the angle of their lip neighbours; deeper rings fill the wall towards its centre. The tube widens
#     backwards, so teeth and tongue are never hidden by its walls. The interior skin islands of the MakeHuman mouth (gum / throat pieces, 6 small components)
#     are shrunk to a point behind the back wall. (r19 bag: heart-shaped sheet 88 mm wide whose lower point poked through the chin.)
#  B  x_sing / x_surprised: lip-zone delta smoothing (the fit masked the mouth out: inner-lip deltas were unconstrained and crumpled), then a radial 2D warp
#     in the key's own front camera that puts the model's lip opening (hole in the rasterised skin) onto the DRAWN opening (mediapipe inner-lip loop).
# debug sheet log/mouth20_TAG.jpg (drawing crop: green = drawn opening, red = model before, blue = model after)
import sys, os, json, shutil
sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from r15lib import *
TAG = sys.argv[1]; A = dict(a.split('=') for a in sys.argv[2:] if '=' in a)
BACK = float(A.get('back', 0.045)); TOP = float(A.get('top', 4.0)); R_FALL = float(A.get('fall', 60)); SM_IT = int(A.get('smooth', 8)); ITERS = int(A.get('iters', 3)); GROW = float(A.get('grow', 1.0))
if 'look' in sys.argv:   # build stage (after the texture steps, before apply_fit): dark cavity swatch for the mouth bag + paint_mouth shader for teeth / tongue
    if os.environ.get('M21_MOUTHLOOK'): A.setdefault('r0', '-0.10'); A.setdefault('rspan', '0.30')   # r21: the sock starts mostly dark at the lip border (its big first-ring triangles read as lit brown facets); the gum sheet starts further left on the ramp (fitlib M21_GUMUV)
    tp = f'{W15}/build/{TAG}_tex_final.png'; tex = cv2.imread(tp); H_, W_ = tex.shape[:2]; from fitlib import SW
    x, y = int(SW['inner'][0] * W_), int((1 - SW['inner'][1]) * H_); sc = W_ / 2048.0
    lipc = np.array([int(v) for v in A.get('lipc', '78,100,178').split(',')], np.float32); cav = np.array([int(v) for v in A.get('cav', '6,12,45').split(',')], np.float32)   # BGR
    tex[y - 40:y + 40, x - int(40 * sc):x - int(20 * sc)] = tex[y, x].copy()   # left third (nostril remnants) = the swatch colour the build had before (n0: skin tan)
    for xx in range(x - int(20 * sc), x + int(40 * sc)):   # ramp along u: lip-line colour at the lip border (u0 = centre - .006) -> cavity dark (u1 = centre + .016); left third of the swatch untouched (nostril remnants)
        t = (xx - (x - 12 * sc)) / (45 * sc); t = min(max((t - float(A.get('r0', 0.08))) / float(A.get('rspan', 0.20)), 0.0), 1.0); t = t * t * (3 - 2 * t); tex[y - 40:y + 40, xx] = lipc * (1 - t) + cav * t
    cv2.imwrite(tp, tex)
    lp = f'{W15}/build/{TAG}_look.json'; L = json.load(open(lp))
    L['MH_Teeth'] = dict(shader='paint_mouth', col=[0.86, 0.80, 0.76], dark=[0.17, 0.05, 0.03], form=0.22, form_pow=1.5, depth0=0.15, depth1=1.0, depth_amount=0.9)
    L['MH_Tongue'] = dict(shader='paint_mouth', col=[0.74, 0.39, 0.36], dark=[0.20, 0.06, 0.04], form=0.30, form_pow=1.0, depth0=0.0, depth1=1.0, depth_amount=0.85)
    if os.environ.get('M21_MOUTHLOOK'):   # r21 mouth: whiter teeth with less form shade (the drawing shows one bright band), tongue with median groove + soft sheen
        L['MH_Teeth'].update(col=[0.93, 0.90, 0.88], form=0.12); L['MH_Tongue'].update(col=[0.84, 0.47, 0.46], depth_amount=0.75, groove=float(A.get('groove', 0.22)), groove_w=0.07, sheen=float(A.get('sheen', 0.10)))
    if os.environ.get('M23_LOOK'): import ast; [L[k].update(v) for k, v in ast.literal_eval(os.environ['M23_LOOK']).items()]   # r22 open mouths (unset = m5): look overrides for the library teeth / tongue, e.g. {'MH_Teeth': {'gum_amount': 1.0}}
    json.dump(L, open(lp, 'w'), indent=1); print('MOUTH20 look', TAG, 'cavity swatch + teeth/tongue look written'); sys.exit(0)
fp = f'{W15}/build/{TAG}_fit.npz'; xp = f'{W15}/build/{TAG}_xkeys.npz'; fb = fp.replace('_fit.npz', '_fit_premouth.npz'); xb = xp.replace('_xkeys.npz', '_xkeys_premouth.npz')
if not os.path.exists(fb): shutil.copy(fp, fb); shutil.copy(xp, xb)
st = dict(np.load(fb)); xk = dict(np.load(xb)); b = np.load(f'{W15}/build/r13d_base.npz', allow_pickle=True)
tri = b['Body/tri']; mats = [str(m) for m in b['Body/mats']]; tm = b['Body/tri_mat']; inner_t = tm == mats.index('MH_Inner'); skin_t = np.isin(tm, [mats.index('MH_Skin'), mats.index('MH_Face')])
Vb = st['Vb'].astype(np.float64).copy(); N = len(Vb); wl = b['Body/w_lips']
# ---- bag component (the big one; the two 22-vertex nostril remnants are left alone)
iv = np.unique(tri[inner_t]); par = np.arange(N)
def find(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for t in tri[inner_t]:
    r = find(t[0])
    for j in t[1:]: par[find(j)] = r
root = np.array([find(i) for i in iv]); big = np.bincount(root).argmax(); bag = iv[root == big]
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
S_ = tri[skin_t]; _, sl = connected_components(sp.coo_matrix((np.ones(3 * len(S_)), (S_.reshape(-1), np.roll(S_, -1, 1).reshape(-1))), shape=(N, N)), directed=False)
sv_ = np.unique(S_); cnt = np.bincount(sl[sv_], minlength=sl.max() + 1); main = np.zeros(N, bool); main[sv_] = sl[sv_] == cnt.argmax()
isl = np.zeros(N, bool); isl[sv_] = (cnt[sl[sv_]] < 100) & (np.abs(Vb[sv_, 0]) < 0.06) & (Vb[sv_, 1] > 1.35) & (Vb[sv_, 1] < 1.46) & (Vb[sv_, 2] > -0.01)   # interior skin islands of the mouth
bd_ = bag[main[bag]]; near_ = (Vb[bd_, 2] > 0.085) & (np.abs(Vb[bd_, 1] - 1.41) < 0.017); border = bd_[near_]; chin = bd_[~near_]; isl_v = np.nonzero(isl)[0]
# the bag is also stitched to 3-4 vertices of the visible skin 2 cm below the lower lip (the 'tick under the lower lip'): the bag vertices nearer (graph) to that stitch than to
# the lips form a DEAD cluster parked inside the chin, so no sock sheet runs from the chin surface up through the lip-chin groove (brown V under open mouths)
inter = np.setdiff1d(np.setdiff1d(bag, bd_), isl_v)
# rings by BFS over the bag triangles, unit directions in the OPEN pose (premouth x_sing), propagated inwards
bt_ = tri[inner_t]; bt_ = bt_[np.isin(bt_, bag).all(1)]; BE = np.concatenate([bt_[:, [0, 1]], bt_[:, [1, 2]], bt_[:, [2, 0]]]); BE = np.concatenate([BE, BE[:, ::-1]])
def bfs(src):
    dd = np.full(N, 999); dd[src] = 0
    for k in range(1, 60):
        cur = BE[(dd[BE[:, 0]] == k - 1) & (dd[BE[:, 1]] == 999)]
        if len(cur) == 0: break
        dd[np.unique(cur[:, 1])] = k
    return dd
dead = np.zeros(0, int)
if len(chin): d_l, d_c = bfs(border), bfs(chin); dead = inter[d_c[inter] < d_l[inter]]; inter = np.setdiff1d(inter, dead)
ring = np.full(N, -1); ring[border] = 0; ring[chin] = -2; ring[dead] = -2; Vo = Vb + xk['x_sing']; co = Vo[border].mean(0); ex = np.abs(Vo[border] - co).max(0)
dirv = np.zeros((N, 2)); q_ = (Vo[border, :2] - co[:2]) / ex[:2]; dirv[border] = q_ / (np.linalg.norm(q_, axis=1, keepdims=True) + 1e-9)
for k in range(1, 60):
    cur = BE[(ring[BE[:, 0]] == k - 1) & (ring[BE[:, 1]] == -1)]
    if len(cur) == 0: break
    acc = np.zeros((N, 2)); np.add.at(acc, cur[:, 1], dirv[cur[:, 0]]); nv = np.unique(cur[:, 1]); ring[nv] = k; dirv[nv] = acc[nv] / (np.linalg.norm(acc[nv], axis=1, keepdims=True) + 1e-9)
kmax = max(int(ring[inter].max()), 2); RX, RY, RYL = float(A.get('rx', 0.020)), float(A.get('ry', 0.021)), float(A.get('ryl', 0.008))   # back wall: half-width, half-height above / below the lip centre (a deep floor or wide sides cut through the chin groove / cheeks: brown ticks)
def bag_place(V):
    c = V[border].mean(0); V = V.copy(); k = np.maximum(ring[inter], 1); rr = (1.0 - (k - 1) / (kmax - 1.0)).clip(0, 1)[:, None]
    dv = dirv[inter] * rr; V[inter] = c + np.stack([dv[:, 0] * RX, dv[:, 1] * np.where(dv[:, 1] > 0, RY, RYL), np.full(len(inter), -BACK)], 1)
    if len(dead): V[dead] = V[chin].mean(0) + np.array([0.0, -0.004, -0.03]) + 0.05 * (V[dead] - V[dead].mean(0))
    V[isl_v] = c + np.array([0.0, 0.0, -BACK - 0.02]) + 0.02 * (V[isl_v] - c); return V
old_basis = Vb.copy(); Vb = bag_place(Vb)
print(f'MOUTH20 chin stitch {len(chin)} dead cluster {len(dead)} | bag verts {len(bag)} lip border {len(border)} sock {len(inter)} (rings {kmax}) interior skin islands {len(isl_v)} verts')
# ---- lip-zone adjacency (skin triangles only)
E = np.concatenate([tri[skin_t][:, [0, 1]], tri[skin_t][:, [1, 2]], tri[skin_t][:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]])
zone_v = (Vb[:, 2] > 0.02) & (Vb[:, 1] > 1.30) & (Vb[:, 1] < 1.50) & (np.abs(Vb[:, 0]) < 0.07)
lipm = (wl > 0.3).astype(np.float64)
for _ in range(2):   # + two rings, soft
    acc = np.zeros(N); np.maximum.at(acc, E[:, 0], lipm[E[:, 1]]); lipm = np.maximum(lipm, 0.6 * acc)
lipm *= zone_v
def smooth_delta(d, it):
    d = d.copy(); deg = np.bincount(E[:, 0], minlength=N).astype(np.float64)[:, None]
    for _ in range(it):
        s = np.zeros_like(d); np.add.at(s, E[:, 0], d[E[:, 1]]); m = np.where(deg > 0, s / np.maximum(deg, 1), d); d = d + 0.5 * lipm[:, None] * (m - d)
    return d
sring = np.full(N, -1); sring[border] = 0
for k in range(1, 40):
    cur = E[(sring[E[:, 0]] == k - 1) & (sring[E[:, 1]] == -1) & main[E[:, 1]]]
    if len(cur) == 0: break
    sring[np.unique(cur[:, 1])] = k
RIN = int(A.get('rin', -1))   # default OFF: inside the warp loop it fights the warp (IoU .96 -> .63-.90, moves 15-24 mm); inr = (sring >= 0) & (sring <= RIN); Ein = E[inr[E[:, 0]]]; degin = np.bincount(Ein[:, 0], minlength=N).astype(np.float64)[:, None]
def harmonic(d, it=80):
    """the ~8 thin vertex rings packed along the lip-contact line take the harmonic extension of the delta of the lip around them: they move as one smooth rim (no crossing rings = no ragged edge)"""
    d = d.copy()
    for _ in range(it):
        s_ = np.zeros_like(d); np.add.at(s_, Ein[:, 0], d[Ein[:, 1]]); d[inr] = (s_ / np.maximum(degin, 1))[inr]
    return d
ztri = tri[skin_t]; ztri = ztri[zone_v[ztri].all(1)]
GUM21 = np.zeros((0, 3), tri.dtype)   # r21 (env M21_RIM, tools/liprim21.py): the rebuilt inner lip sheet is visible inside the opening: it counts as opening, not as lip
if os.environ.get('M21_RIM') and os.path.exists(f'{W15}/build/{TAG}_rim21.npz'): _g = np.load(f'{W15}/build/{TAG}_rim21.npz')['gum']; _z = skin_t & zone_v[tri].all(1); ztri = tri[_z & ~_g]; GUM21 = tri[_z & _g]
INLIP = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191]
SS = 4; HW = 160; TH = np.radians(np.arange(360))
def radii(mask, c):
    """star radius of a mask about c (crop px, supersampled grid) for 360 angles"""
    rr = np.arange(0, HW * SS * 1.4, 0.5); out = np.zeros(360)
    for i, th in enumerate(TH):
        x = (c[0] + rr * np.cos(th)).astype(int); y = (c[1] + rr * np.sin(th)).astype(int); ok = (x >= 0) & (y >= 0) & (x < mask.shape[1]) & (y < mask.shape[0])
        ins = np.zeros(len(rr), bool); ins[ok] = mask[y[ok], x[ok]] > 0; out[i] = rr[ins].max() if ins.any() else 0.0
    return out
def csm(a, s):   # circular gaussian smoothing
    k = np.exp(-0.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2); k /= k.sum(); return np.convolve(np.concatenate([a[-len(k):], a, a[:len(k)]]), k, 'same')[len(k):-len(k)]
shots = {s['name']: s for s in json.load(open(f'{W15}/build/{TAG}_expr_shots.json'))}; tiles = []
for xn, view in (('x_sing', 'head_front_sing'), ('x_surprised', 'head_front_surprised')):
    d = smooth_delta(xk[xn].astype(np.float64), SM_IT); cam = shot_to_cam(shots[view]); lm = np.load(f'{W15}/metric/ref/{view}_mp.npy')[:, :2]
    poly = lm[INLIP]; cd = poly.mean(0)
    if GROW != 1.0: poly = cd + (poly - cd) * GROW
    if TOP: poly = poly.copy(); up_ = poly[:, 1] < cd[1]; hh = cd[1] - poly[:, 1].min(); poly[up_, 1] -= TOP * ((cd[1] - poly[up_, 1]) / hh)   # the mediapipe inner-lip line runs through the drawn teeth: lift the top of the opening `top` px to the real lip edge
    org = cd - HW   # crop origin (full-res px)
    def proj(V): return project(T(V.astype(np.float32)), cam, 1024)[1].cpu().numpy().astype(np.float64)
    # px -> world: pseudo-inverse of the (orthographic) projection Jacobian
    p0 = proj(np.zeros((1, 3)))[0]; J = np.stack([proj(np.eye(3)[i][None])[0] - p0 for i in range(3)], 1); Jp = np.linalg.pinv(J)   # 3x2
    dm = np.zeros((2 * HW * SS, 2 * HW * SS), np.uint8); cv2.fillPoly(dm, [np.round((poly - org) * SS).astype(np.int32)], 1)
    def hole(V):
        """lip opening = pixels whose front-most front-facing surface is the mouth bag (painter's z-buffer over skin + bag triangles, like Godot's cull_back)"""
        V = bag_place(V); p = (proj(V) - org) * SS; lab_ = np.zeros((2 * HW * SS, 2 * HW * SS), np.uint8); bt = tri[inner_t]; bt = bt[np.isin(bt, bag).all(1)]; bt = np.concatenate([bt, GUM21])
        allt = np.concatenate([ztri, bt]); kind = np.concatenate([np.ones(len(ztri), np.uint8), np.full(len(bt), 2, np.uint8)])
        a_, b_, c_ = p[allt[:, 0]], p[allt[:, 1]], p[allt[:, 2]]; sa = (b_[:, 0] - a_[:, 0]) * (c_[:, 1] - a_[:, 1]) - (b_[:, 1] - a_[:, 1]) * (c_[:, 0] - a_[:, 0])
        front = sa * np.sign(np.median(sa[:len(ztri)])) > 0; dep = V[allt][:, :, 2].mean(1); o_ = np.argsort(dep)
        for i in o_:
            if front[i]: cv2.fillConvexPoly(lab_, np.round(p[allt[i]]).astype(np.int32), int(kind[i]))
        if os.environ.get('M20DBG'): cv2.imwrite(f'/home/jade/Documents/vibesong/work/jade_r15/tmp/om/cov_{xn}.png', lab_ * 120)
        n, lab, stt, cen = cv2.connectedComponentsWithStats((lab_ == 2).astype(np.uint8), connectivity=4)
        if n < 2: return np.zeros_like(lab_), (cd - org) * SS
        best = 1 + int(np.argmax(stt[1:, 4])); return (lab == best).astype(np.uint8), cen[best]
    V0 = Vb_old = old_basis + xk[xn]; m0, _ = hole(old_basis + xk[xn]); iou = lambda m: float((m & dm).sum()) / float((m | dm).sum())
    for it in range(ITERS):
        V = old_basis + d; m, cm = hole(V); cdS = (cd - org) * SS
        rm = csm(radii(m, cm), 5) / SS; rd = csm(radii(dm, cdS), 3) / SS; cmF = cm / SS + org
        p = proj(V); q = p - cmF; r = np.linalg.norm(q, axis=1) + 1e-9; th = np.arctan2(q[:, 1], q[:, 0]); ti = np.round(np.degrees(th)).astype(int) % 360
        rmv = np.maximum(rm[ti], 1.0); rdv = rd[ti]; f = np.clip(1 - (r - rmv) / R_FALL, 0, 1); f = f * f * (3 - 2 * f)
        rn = np.where(r < rmv, r * rdv / rmv, r + (rdv - rmv) * f); cn = cmF + (cd - cmF) * np.where(r < rmv, 1.0, f)[:, None]
        pn = cn + q / r[:, None] * rn[:, None]; dpx = (pn - p) * zone_v[:, None]
        d = d + dpx @ Jp.T
        d = harmonic(smooth_delta(d, 2)) if RIN >= 0 else smooth_delta(d, 2)
    m1, _ = hole(old_basis + d)
    print(f'MOUTH20 {xn} opening IoU vs drawn {iou(m0):.3f} -> {iou(m1):.3f} | area px {m0.sum() / SS ** 2:.0f} -> {m1.sum() / SS ** 2:.0f} drawn {dm.sum() / SS ** 2:.0f} | max move mm {np.linalg.norm(d - xk[xn], axis=1).max() * 1000:.1f}')
    if xn == 'x_sing':   # anchor vertices for the teeth / tongue placement (tools/mouth20_bl.py): skin vertex at the top-centre and bottom-centre of the opening contour
        cx_ = int(round((cd[0] - org[0]) * SS)); ys = np.nonzero(m1[:, cx_])[0]; pv = proj(old_basis + d); sk = np.zeros(N, bool); sk[np.unique(ztri)] = True; anc = {}
        for nm, yy in (('U', ys.min()), ('Lo', ys.max())):
            dist = np.linalg.norm(pv - (np.array([cx_, yy]) / SS + org), axis=1); dist[~sk] = 1e9; cand = np.nonzero(dist < max(5.0, dist.min() + 1.0))[0]
            anc[nm] = int(cand[np.argmax((old_basis + d)[cand, 2])]); print(f'MOUTH20 anchor {nm} vert {anc[nm]} px dist {dist[anc[nm]]:.1f} basis pos', np.round(old_basis[anc[nm]], 4), 'sing', np.round((old_basis + d)[anc[nm]], 4))
        np.savez(f'{W15}/build/{TAG}_mouth20.npz', **anc)
    # bag funnel in this key, then back to a delta on the NEW basis
    Vk = bag_place(old_basis + d); hid = np.union1d(np.union1d(inter, dead), isl_v); dk = d.copy(); dk[hid] = (Vk - Vb)[hid]; xk[xn] = dk.astype(np.float32)
    raw = cv2.imread(f'{R2}/{view}.png'); o = np.round(org).astype(int); cr = cv2.resize(raw[o[1]:o[1] + 2 * HW, o[0]:o[0] + 2 * HW], None, fx=SS, fy=SS, interpolation=cv2.INTER_CUBIC)
    for mk, col in ((dm, (0, 255, 0)), (m0, (0, 0, 255)), (m1, (255, 0, 0))):
        cs, _ = cv2.findContours(mk, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(cr, cs, -1, col, 2)
    tiles.append(cr[HW * SS // 2:-HW * SS // 2, HW * SS // 4:-HW * SS // 4])
for xn in ('x_blink', 'x_smile'):   # bag funnel only
    Vk = bag_place(old_basis + xk[xn]); hid = np.union1d(np.union1d(inter, dead), isl_v); dk = xk[xn].astype(np.float64).copy(); dk[hid] = (Vk - Vb)[hid]; xk[xn] = dk.astype(np.float32)
st['Vb'] = Vb.astype(st['Vb'].dtype); np.savez(fp, **st); np.savez(xp, **xk)
cv2.imwrite(f'{W15}/log/mouth20_{TAG}.jpg', cv2.resize(np.hstack(tiles), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)); print('MOUTH20', TAG, 'done')
