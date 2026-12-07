# Body "stack" alignment vs the turnaround (assets/concepts/max_turn_r1/body_turn.png) at the solved body cameras (CPU).
# Renders a class map of the glb (skin / hair / shirt / jeans / shoes; painter's order by depth) posed to the solved A-pose,
# measures the same landmarks on the drawing's class masks and on the model's, ANCHORED ON THE HEAD (the head is fixed):
#   head centre, neck centre, shoulder centre (+ L/R shoulder heights), pelvis (waistband) centre, feet centre;
#   in the side view also the neck lean (deg from vertical) and its forward offset.
# usage: xmc_stack.py GLB OUT.jpg OUT.json [label] [POSE.json] [shot]   (pose: viewer dict through the glb's OWN skeleton;
#   default audit/body.json body_y+000 = the A-pose the body renders use; bodies without garments get row-based pseudo classes)
import sys, json, numpy as np, cv2, torch
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/garm')
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools')
import xmc_posed as xp
from xmc_glb import GLB
GLBP, OUT, OJ = sys.argv[1:4]; LABEL = sys.argv[4] if len(sys.argv) > 4 else GLBP.split('/')[-1]
POSEJ = sys.argv[5] if len(sys.argv) > 5 else '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/audit/body.json'
SHOT = sys.argv[6] if len(sys.argv) > 6 else 'body_y+000'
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
    r = np.flatnonzero(np.diff(np.r_[0, row.astype(np.int8), 0]))
    return list(zip(r[::2], r[1::2] - 1))
def measure(cl, v, x0, x1):
    """cl: dict of class masks (full image). Returns landmark dict in px (image coords)."""
    fig = np.zeros_like(cl['skin'])
    for k in cl: fig |= cl[k]
    fig[:, :x0] = False; fig[:, x1:] = False
    hs = (cl['hair'] | cl['skin']) & fig
    sh = cl['shirt'].copy(); sh[:, :x0] = False; sh[:, x1:] = False
    je = cl['jeans'].copy(); je[:, :x0] = False; je[:, x1:] = False
    so = cl['shoes'].copy(); so[:, :x0] = False; so[:, x1:] = False
    ys = np.flatnonzero(fig.any(1)); top, bot = ys[0], ys[-1]; Hpx = bot - top
    def big(m):   # largest connected component
        n, lab_, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
        return m if n < 2 else lab_ == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    sh = big(sh); je = big(je); hs = big(hs)
    ys = np.flatnonzero(hs.any(1)); top = ys[0]
    rs = sh.sum(1); sh_top = int(np.flatnonzero(rs > 0.3 * rs.max())[0])
    # head: skin+hair above the collar; centre from rows top .. sh_top-0.03H, but horizontal centre from the
    # FACE/SKULL band (rows 35-75 % of that span) so spiky hair tips do not pull it
    h0, h1 = top, sh_top - int(0.02 * Hpx)
    band = hs[h0 + int(0.35 * (h1 - h0)): h0 + int(0.75 * (h1 - h0))]
    cols = np.flatnonzero(band.any(0)); head_c = (cols[0] + cols[-1]) / 2
    head_y = (h0 + h1) / 2
    # neck: narrowest skin run near the head centre in rows between chin region and collar
    best = None
    for y in range(h0 + int(0.6 * (h1 - h0)), sh_top + int(0.01 * Hpx)):
        rr = [r for r in runs(hs[y]) if r[0] - 15 <= head_c <= r[1] + 15]
        if not rr: continue
        r = min(rr, key=lambda r: abs((r[0] + r[1]) / 2 - head_c)); w = r[1] - r[0]
        if best is None or w < best[0]: best = (w, y, (r[0] + r[1]) / 2, r)
    neck_w, neck_y, neck_c, neck_r = best
    # neck in the side view: centre line through 3 rows -> lean
    lean = None
    if v == 'side':
        pts = []
        for y in range(neck_y - int(0.03 * Hpx), sh_top + 1, 2):
            rr = [r for r in runs(hs[y]) if r[0] - 30 <= neck_c <= r[1] + 30]
            if rr: r = min(rr, key=lambda r: abs((r[0] + r[1]) / 2 - neck_c)); pts.append((y, (r[0] + r[1]) / 2))
        if len(pts) > 3:
            pts = np.array(pts); k = np.polyfit(pts[:, 0], pts[:, 1], 1)[0]; lean = float(np.degrees(np.arctan(k)))
    # shoulders: shirt extents in the band 4-8 % H below the shirt top (torso + sleeves at the deltoid)
    yb = sh_top + int(0.06 * Hpx); rr = runs(sh[yb]); sh_l, sh_r = rr[0][0], rr[-1][1]
    sh_c = (sh_l + sh_r) / 2
    # L/R shoulder top heights: first shirt row at +-60 % of the half-width
    hw = (sh_r - sh_l) / 2; sl = []
    for s in (-1, 1):
        x = int(sh_c + s * 0.6 * hw); col = np.flatnonzero(sh[:, x - 2:x + 3].any(1)); sl.append(int(col[0]) if len(col) else -1)
    # pelvis: jeans waistband centre (rows 2-5 % H below the jeans top)
    rj = je.sum(1); jt = int(np.flatnonzero(rj > 0.3 * rj.max())[0])
    wb = je[jt + int(0.02 * Hpx): jt + int(0.05 * Hpx)].any(0); c = np.flatnonzero(wb); pel_c = (c[0] + c[-1]) / 2
    # feet: shoes centroid
    fy, fx = np.nonzero(so); feet_c = float(fx.mean()) if len(fx) else float('nan')
    return dict(top=int(top), bot=int(bot), H=int(Hpx), head_c=float(head_c), head_y=float(head_y), neck_c=float(neck_c), neck_y=int(neck_y),
                neck_w=int(neck_w), neck_lean_deg=lean, sh_top=int(sh_top), sh_l=int(sh_l), sh_r=int(sh_r), sh_c=float(sh_c), sh_w=int(sh_r - sh_l),
                sh_top_l=sl[0], sh_top_r=sl[1], pel_c=float(pel_c), jeans_top=int(jt), feet_c=feet_c)
im, dcl = xp.drawing_classes()
res = {}; tiles = []; MASKS = {}
for v, (x0, x1) in WIN.items():
    m = classmap(v, im.shape[:2]); MASKS[v] = m; mcl = {k: m == c for k, c in CLS.items()}
    if M['MaxShirt'] is None:   # bare body: classes by height (neck base 1.30 / shirt hem 0.80 / ankle 0.09 m, projected rows)
        row = lambda zz: xp.proj(np.array([[0.0, 0.0, zz]]), v)[0, 1]
        rr = np.arange(im.shape[0])[:, None] * np.ones(im.shape[1])[None]; sk_ = mcl['skin']
        mcl['shirt'] = sk_ & (rr > row(1.30)) & (rr <= row(0.80)); mcl['jeans'] = sk_ & (rr > row(0.80)) & (rr <= row(0.09))
        mcl['shoes'] = sk_ & (rr > row(0.09)); mcl['skin'] = sk_ & (rr <= row(1.30))
    s = xp.CAM['views'][v]['scale_px_per_m']
    try: Dm = measure(dcl, v, x0, x1)
    except Exception as e: Dm = dict(err=str(e))
    try: Mm = measure(mcl, v, x0, x1)
    except Exception as e: Mm = dict(err=str(e))
    r = dict(drawing=Dm, model=Mm)
    if 'err' not in Dm and 'err' not in Mm:
        # offsets relative to the head centre, in cm (model minus drawing); + = image right
        rel = lambda d, k: (d[k] - d['head_c'])
        r['rel_to_head_cm'] = {k: round((rel(Mm, k) - rel(Dm, k)) / s * 100, 2) for k in ('neck_c', 'sh_c', 'pel_c', 'feet_c')}
        r['drawing_rel_to_head_cm'] = {k: round(rel(Dm, k) / s * 100, 2) for k in ('neck_c', 'sh_c', 'pel_c', 'feet_c')}
        r['model_rel_to_head_cm'] = {k: round(rel(Mm, k) / s * 100, 2) for k in ('neck_c', 'sh_c', 'pel_c', 'feet_c')}
        r['head_c_model_minus_drawing_cm'] = round((Mm['head_c'] - Dm['head_c']) / s * 100, 2)
        r['shoulder_width_cm'] = dict(drawing=round(Dm['sh_w'] / s * 100, 1), model=round(Mm['sh_w'] / s * 100, 1))
        r['shoulder_tilt_px_L_minus_R'] = dict(drawing=Dm['sh_top_l'] - Dm['sh_top_r'], model=Mm['sh_top_l'] - Mm['sh_top_r'])
        r['collar_top_below_head_cm'] = dict(drawing=round((Dm['sh_top'] - Dm['top']) / s * 100, 1), model=round((Mm['sh_top'] - Mm['top']) / s * 100, 1))
        if v == 'side': r['neck_lean_deg'] = dict(drawing=Dm['neck_lean_deg'], model=Mm['neck_lean_deg'])
    res[v] = r
    # overlay tile: drawing, model classes outlined (shirt yellow, jeans magenta, skin red, hair cyan), landmark ticks
    ov = (im.astype(float) * 0.75 + 255 * 0.25).astype(np.uint8)
    for k, col in (('skin', (0, 0, 255)), ('shirt', (0, 220, 255)), ('jeans', (255, 0, 255)), ('hair', (255, 255, 0)), ('shoes', (0, 160, 0))):
        cnt, _ = cv2.findContours(mcl[k].astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(ov, cnt, -1, col, 1)
    for d_, col in ((Dm, (0, 140, 0)), (Mm, (0, 0, 220))):
        if 'err' in d_: continue
        for key, yk in (('head_c', 'head_y'), ('neck_c', 'neck_y'), ('sh_c', 'sh_top'), ('pel_c', 'jeans_top'), ('feet_c', 'bot')):
            x, y = int(d_[key]), int(d_[yk]); cv2.line(ov, (x, y - 12), (x, y + 12), col, 2)
        cv2.line(ov, (int(d_['head_c']), d_['top']), (int(d_['head_c']), d_['bot']), col, 1)
    t = ov[:, x0:x1].copy()
    cv2.putText(t, v, (6, 20), 0, 0.6, (0, 0, 0), 2)
    if 'rel_to_head_cm' in r:
        q = r['rel_to_head_cm']; cv2.putText(t, f"vs head (cm): neck {q['neck_c']:+.1f} sh {q['sh_c']:+.1f}", (6, 1000), 0, 0.42, (0, 0, 0), 1)
        cv2.putText(t, f"pelvis {q['pel_c']:+.1f} feet {q['feet_c']:+.1f}", (6, 1016), 0, 0.42, (0, 0, 0), 1)
    tiles.append(t)
sheet = np.hstack(tiles)
cv2.putText(sheet, LABEL + "  (green ticks/line = drawing, red = model; model outlines: skin red, shirt yellow, jeans magenta)", (6, 42), 0, 0.5, (0, 0, 0), 1)
cv2.imwrite(OUT, sheet); json.dump(res, open(OJ, 'w'), indent=1); np.savez_compressed(OJ.replace('.json', '_masks.npz'), **MASKS)
for v, r in res.items():
    print('STACK', v, r.get('rel_to_head_cm'), 'shW', r.get('shoulder_width_cm'), 'tilt', r.get('shoulder_tilt_px_L_minus_R'), 'lean', r.get('neck_lean_deg'), r['drawing'].get('err'), r['model'].get('err'))
