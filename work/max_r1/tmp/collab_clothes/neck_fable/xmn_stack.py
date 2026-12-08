# Head-vs-body STACK vs the turnaround, anchored on the HEAD (the head is fixed), all 4 body_turn views (CPU, solved body cameras).
# usage: xmn_stack.py GLB OUT_PREFIX [label] [POSE.json] [shot]   -> OUT_PREFIX.json, OUT_PREFIX.jpg (overlay), OUT_PREFIX_masks.npz
# Anchor: translation that best overlays the model's face skin (hair in the back view) on the drawing's, rows skin-top .. +FACE_N.
# Landmarks (same code on drawing and model class masks, after anchoring; cm, model minus drawing; + = image right; side view: + = BACK):
#   neck front/back/centre (skin run, rows between jaw and collar), collar top row + opening centre, shoulder row (collar+6 %H) front/back/centre,
#   chest row (collar+13 %H), waist (jeans top) centre, hem. Side view also: neck lean, torso lean (shoulder row -> waist).
import sys, json, numpy as np, cv2, torch
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/garm')
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools')
import xmc_posed as xp
from xmc_glb import GLB
GLBP = sys.argv[1]; LABEL = sys.argv[3] if len(sys.argv) > 3 else GLBP
POSEJ = sys.argv[4] if len(sys.argv) > 4 else '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/audit/body.json'
SHOT = sys.argv[5] if len(sys.argv) > 5 else 'body_y+000'
import xmc_glb; xmc_glb.NC['MAT4'] = 16
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/male'); import xmc_skel as xs
from scipy.spatial.transform import Rotation as Rot
g = GLB(GLBP)
POSE = next(sh for sh in json.load(open(POSEJ)) if sh['name'] == SHOT).get('pose', {})
sk = g.J['skins'][0]; Nd = g.J['nodes']; jnames = [Nd[j]['name'] for j in sk['joints']]
par = {c: i for i, n in enumerate(Nd) for c in n.get('children', [])}; Gm = xs.node_globals(g.J)
jpos = {jnames[k]: Gm[j][:3, 3] for k, j in enumerate(sk['joints'])}
jpar = {jnames[k]: (Nd[par[j]]['name'] if j in par and Nd[par[j]]['name'] in jnames else None) for k, j in enumerate(sk['joints'])}
order = []
def _visit(n):
    order.append(n); [_visit(c) for c in jnames if jpar[c] == n]
for r in [n for n in jnames if jpar[n] is None]: _visit(r)
def _e2q(e): x, y, z = np.radians(e); return Rot.from_euler('YXZ', [y, x, z])
Qd, Xd, Sm = {}, {}, {}
for n in order:
    p_ = jpar[n]; q = _e2q(POSE[n]) if n in POSE else Rot.identity()
    Qd[n] = (Qd[p_] * q) if p_ else q; Xd[n] = (Xd[p_] + Qd[p_].apply(jpos[n] - jpos[p_])) if p_ else jpos[n]
    Mm = np.eye(4); Mm[:3, :3] = Qd[n].as_matrix(); Mm[:3, 3] = Xd[n] - Qd[n].apply(jpos[n]); Sm[n] = Mm
SM = np.array([Sm[n] for n in jnames])
def mesh(name):
    mi = [i for i, m in enumerate(g.J['meshes']) if m['name'] == name]
    if not mi: return None
    pr = g.J['meshes'][mi[0]]['primitives'][0]
    P = g.get(pr['attributes']['POSITION']).astype(float); F = g.get(pr['indices']).reshape(-1, 3)
    if 'JOINTS_0' in pr['attributes']:
        J = g.get(pr['attributes']['JOINTS_0']).astype(int); Wt = g.get(pr['attributes']['WEIGHTS_0']).astype(float)
        if Wt.max() > 1.5: Wt = Wt / 255.0
        Wt = Wt / Wt.sum(1, keepdims=True); Ph = np.c_[P, np.ones(len(P))]; out = np.zeros((len(P), 3))
        for c in range(4): out += Wt[:, c:c + 1] * np.einsum('nij,nj->ni', SM[J[:, c]], Ph)[:, :3]
        P = out
    return np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1), F
CLS = dict(skin=1, hair=2, shirt=3, jeans=4, shoes=5)
parts = [('Body', 'skin'), ('MaxBody', 'skin'), ('JadeHair', 'hair'), ('MaxShirt', 'shirt'), ('MaxJeans', 'jeans'), ('MaxShoes', 'shoes')]
M = {n: mesh(n) for n, _ in parts}
def classmap(v, shape):
    c = xp.CAM['views'][v]; p = xp.cam_params(v)
    tris = []
    for n, cl in parts:
        if M[n] is None: continue
        X, F = M[n]; q = (torch.tensor(X) @ xp.rot(p[0], p[1], p[2]).T).numpy() if hasattr(xp, 'rot') else None
        xy = xp.proj(X, v); d = q[:, 1][F].mean(1)
        tris.append((xy[F], d, np.full(len(F), CLS[cl])))
    P = np.concatenate([t[0] for t in tris]); D = np.concatenate([t[1] for t in tris]); C = np.concatenate([t[2] for t in tris])
    o = np.argsort(-D); m = np.zeros(shape, np.uint8); Pi = np.round(P * 4).astype(np.int32)
    for i in o: cv2.fillConvexPoly(m, Pi[i], int(C[i]), lineType=cv2.LINE_8, shift=2)
    return m
from xmc_floor import rot
xp.rot = rot
WIN = dict(front=(40, 440), q34=(425, 770), side=(770, 1060), back=(1060, 1480))
def runs(row):
    r = np.flatnonzero(np.diff(np.r_[0, row.astype(np.int8), 0])); return list(zip(r[::2], r[1::2] - 1))
def big(m):
    n, lab_, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    return m if n < 2 else lab_ == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
def win(m, x0, x1): m = m.copy(); m[:, :x0] = False; m[:, x1:] = False; return m
def shirt_top(sh):
    rs = sh.sum(1); return int(np.flatnonzero(rs > 0.3 * rs.max())[0])
def anchor(D, Mo, v, x0, x1, Hpx):
    """translation (dx, dy) to add to MODEL pixels so its face lands on the drawing's; also best head scale (report only)"""
    key = 'hair' if v == 'back' else 'skin'
    d = win(D[key], x0, x1); m = win(Mo[key], x0, x1)
    dst = shirt_top(big(win(D['shirt'], x0, x1)))
    d[dst - int(0.035 * Hpx):] = False            # face only: stop above the jaw underside/neck
    ys = np.flatnonzero(d.any(1)); y0, y1 = ys[0], ys[-1]
    xs = np.flatnonzero(d.any(0)); xa, xb = xs[0] - 40, xs[-1] + 40
    dd = d[y0:y1 + 1, xa:xb].astype(np.float32)
    best = (-1, 0, 0)
    for dy in range(-30, 31):
        if y0 - dy < 0: continue
        for dx in range(-40, 41):
            mm = m[y0 - dy:y1 + 1 - dy, xa - dx:xb - dx]
            if mm.shape != dd.shape: continue
            i = (dd * mm).sum(); u = dd.sum() + mm.sum() - i; s = i / max(u, 1)
            if s > best[0]: best = (s, dx, dy)
    return dict(dx=best[1], dy=best[2], iou=round(float(best[0]), 3), rows=(int(y0), int(y1)))
def shift(m, dx, dy):
    return cv2.warpAffine(m.astype(np.uint8), np.float32([[1, 0, dx], [0, 1, dy]]), m.shape[::-1], flags=cv2.INTER_NEAREST) > 0
def measure(cl, v, x0, x1, face_rows):
    fig = np.zeros_like(cl['skin'])
    for k in cl: fig |= cl[k]
    fig = win(fig, x0, x1); ys = np.flatnonzero(fig.any(1)); Hpx = ys[-1] - ys[0]
    hs = big(win(cl['hair'] | cl['skin'], x0, x1)); sk = win(cl['skin'], x0, x1)
    sh = big(win(cl['shirt'], x0, x1)); je = big(win(cl['jeans'], x0, x1))
    st = shirt_top(sh); o = dict(H=int(Hpx), collar_top=st)
    # head: face-skin column centre over the anchor rows (for reference) and skin+hair extents
    fr = sk[face_rows[0]:face_rows[1] + 1]; c = np.flatnonzero(fr.any(0)); o['face_l'], o['face_r'] = int(c[0]), int(c[-1])
    hb = hs[face_rows[0]:face_rows[1] + 1]; c = np.flatnonzero(hb.any(0)); o['head_l'], o['head_r'] = int(c[0]), int(c[-1]); hc = (c[0] + c[-1]) / 2
    # neck: skin(+hair in the back view) runs nearest the head centre, rows from the narrowest row down to the collar top
    nm = hs if v == 'back' else sk
    cand = []
    for y in range(face_rows[1] - int(0.02 * Hpx), st + 1):
        rr = [r for r in runs(nm[y]) if r[1] - r[0] > 8]
        if not rr: continue
        r = min(rr, key=lambda r: abs((r[0] + r[1]) / 2 - hc)); cand.append((y, r[0], r[1]))
    cand = np.array(cand); w = cand[:, 2] - cand[:, 1]; i = int(np.argmin(w))
    o['neck_y'] = int(cand[i, 0]); o['neck_l'] = int(cand[i, 1]); o['neck_r'] = int(cand[i, 2]); o['neck_c'] = float(cand[i, 1:].mean()); o['neck_w'] = int(w[i])
    o['neck_rows'] = cand.tolist()
    # collar opening: skin run at the collar top row (+2)
    def ext(m, y, k=2):
        c = np.flatnonzero(m[y - k:y + k + 1].any(0)); return (int(c[0]), int(c[-1])) if len(c) else (None, None)
    for nm_, dy in (('sho', 0.06), ('chest', 0.13), ('ribs', 0.20)):
        a, b = ext(sh, st + int(dy * Hpx)); o[nm_ + '_l'], o[nm_ + '_r'], o[nm_ + '_c'], o[nm_ + '_y'] = a, b, (a + b) / 2, st + int(dy * Hpx)
    rj = je.sum(1); jt = int(np.flatnonzero(rj > 0.3 * rj.max())[0]); a, b = ext(je, jt + int(0.035 * Hpx), 6)
    o['waist_l'], o['waist_r'], o['waist_c'], o['waist_y'] = a, b, (a + b) / 2, jt
    so = win(cl['shoes'], x0, x1); fy, fx = np.nonzero(so); o['feet_c'] = float(fx.mean()) if len(fx) else None
    # shirt centre column per row (all shirt rows), for lean
    return o
im, dcl = xp.drawing_classes()
res = {}; tiles = []; MASKS = {}
KEYS = ['neck_l', 'neck_r', 'neck_c', 'sho_l', 'sho_r', 'sho_c', 'chest_l', 'chest_r', 'chest_c', 'ribs_l', 'ribs_r', 'ribs_c', 'waist_l', 'waist_r', 'waist_c', 'feet_c']
for v, (x0, x1) in WIN.items():
    m = classmap(v, im.shape[:2]); mcl = {k: m == c for k, c in CLS.items()}
    if M['MaxShirt'] is None:
        row = lambda zz: xp.proj(np.array([[0.0, 0.0, zz]]), v)[0, 1]
        rr = np.arange(im.shape[0])[:, None] * np.ones(im.shape[1])[None]; sk_ = mcl['skin']
        mcl['shirt'] = sk_ & (rr > row(1.30)) & (rr <= row(0.80)); mcl['jeans'] = sk_ & (rr > row(0.80)) & (rr <= row(0.09))
        mcl['shoes'] = sk_ & (rr > row(0.09)); mcl['skin'] = sk_ & (rr <= row(1.30))
    s = xp.CAM['views'][v]['scale_px_per_m']; Hd = np.flatnonzero(win(dcl['shirt'] | dcl['jeans'] | dcl['hair'], x0, x1).any(1)); Hpx = Hd[-1] - Hd[0]
    A = anchor(dcl, mcl, v, x0, x1, Hpx)
    mcl = {k: shift(mm, A['dx'], A['dy']) for k, mm in mcl.items()}; MASKS[v] = sum(mcl[k].astype(np.uint8) * c for k, c in CLS.items())
    Dm = measure(dcl, v, x0, x1, A['rows']); Mm = measure(mcl, v, x0, x1, A['rows'])
    r = dict(anchor=A, drawing={k: Dm[k] for k in Dm if k != 'neck_rows'}, model={k: Mm[k] for k in Mm if k != 'neck_rows'})
    r['model_minus_drawing_cm'] = {k: round((Mm[k] - Dm[k]) / s * 100, 1) for k in KEYS if Mm.get(k) is not None and Dm.get(k) is not None}
    r['collar_top_cm_lower'] = round((Mm['collar_top'] - Dm['collar_top']) / s * 100, 1)
    if v == 'side':
        def lean(o, a, b): return round(float(np.degrees(np.arctan2(o[a + '_c'] - o[b + '_c'], o[b + '_y'] - o[a + '_y']))), 1)   # + = top is BACK of bottom
        r['torso_lean_back_deg'] = dict(drawing=lean(Dm, 'sho', 'waist'), model=lean(Mm, 'sho', 'waist'))
        def nlean(o):
            c = np.array(o['neck_rows'], float); c = c[c[:, 0] >= o['neck_y'] - 2]
            return round(float(-np.degrees(np.arctan(np.polyfit(c[:, 0], c[:, 1:].mean(1), 1)[0]))), 1) if len(c) > 3 else None     # + = top FORWARD
        r['neck_lean_fwd_deg'] = dict(drawing=-nlean(Dm) if nlean(Dm) is not None else None, model=-nlean(Mm) if nlean(Mm) is not None else None)
    res[v] = r
    ov = (im.astype(float) * 0.8 + 255 * 0.2).astype(np.uint8)
    for k, col in (('skin', (0, 0, 255)), ('shirt', (0, 150, 255)), ('jeans', (255, 0, 255)), ('hair', (200, 160, 0)), ('shoes', (0, 160, 0))):
        cnt, _ = cv2.findContours(mcl[k].astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(ov, cnt, -1, col, 1)
    tiles.append((v, ov[:, x0:x1].copy(), Dm, Mm, x0))
json.dump(res, open(sys.argv[2] + '.json', 'w'), indent=1); np.savez_compressed(sys.argv[2] + '_masks.npz', **MASKS)
# overlay sheet: upper body 2x, drawing landmarks green, model red
out = []
for v, t, Dm, Mm, x0 in tiles:
    y1 = min(t.shape[0], Dm['waist_y'] + 60); c = cv2.resize(t[:y1], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    for o, col in ((Dm, (0, 150, 0)), (Mm, (0, 0, 230))):
        pts = [((o[k + '_c'] - x0) * 2, o[k + '_y'] * 2) for k in ('neck', 'sho', 'chest', 'ribs', 'waist')]
        for (x, y) in pts: cv2.circle(c, (int(x), int(y)), 4, col, -1)
        cv2.polylines(c, [np.int32(pts)], False, col, 1, cv2.LINE_AA)
    q = res[v]['model_minus_drawing_cm']; cv2.putText(c, f"{v}: neck {q['neck_c']:+.1f} sho {q['sho_c']:+.1f} chest {q['chest_c']:+.1f} waist {q['waist_c']:+.1f} cm", (6, 18), 0, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
    out.append(c)
h = max(c.shape[0] for c in out); out = [cv2.copyMakeBorder(c, 0, h - c.shape[0], 0, 6, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for c in out]
cv2.imwrite(sys.argv[2] + '.jpg', np.hstack(out), [cv2.IMWRITE_JPEG_QUALITY, 92])
for v, r in res.items(): print('STACK2', v, 'anchor', r['anchor']['dx'], r['anchor']['dy'], r['anchor']['iou'], r['model_minus_drawing_cm'], 'collar', r['collar_top_cm_lower'], r.get('torso_lean_back_deg', ''), r.get('neck_lean_fwd_deg', ''))
