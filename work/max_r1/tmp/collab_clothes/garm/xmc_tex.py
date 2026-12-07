# Bake Max's garment textures on the MPFB suit UV layout (CC0 male_casualsuit03):
# period 0.039: calibrated so the RENDERED front chest stripe period matches the drawing's (36 mm at the solved 545 px/m; FFT of the blue-red channel, audit 12-07: 0.033 -> 28.9 mm, 0.0445 -> 43.3 mm)
#  shirt: blue (#ADB9D1) / off-white (#E4D9D4) stripes of equal width, 33 mm per pair, following each pattern piece's own
#         grain (detected from the source texture), the back yoke (back, above the yoke line) turned horizontal; buttons kept
#         from the source; the source AO multiplied in softly.
#  jeans: source denim recoloured to the drawing's mid stonewash blue; back waistband patch painted out.
# usage: xmc_tex.py SUIT.npz OUTDIR [yoke_z=1.255]
import sys, json, numpy as np, cv2
SRC = '/home/jade/.config/blender/4.5/extensions/.user/user_default/mpfb/data/clothes/male_casualsuit03/male_casualsuit03'
SUIT, OD = sys.argv[1], sys.argv[2]; P = dict(yoke_z=1.255, period=0.039, N=2048, pk_x0=0.040, pk_x1=0.150, pk_z0=1.105, pk_z1=1.240)
for kv in sys.argv[3:]: k, v = kv.split('='); P[k] = v if ',' in v else float(v)
N = int(P['N'])
S = np.load(SUIT, allow_pickle=True); X = S['X']; lab = S['lab']; SF = [[int(i) for i in f] for f in S['SF']]; SUV = [np.array(u, dtype=float) for u in S['SUV']]
shirt = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)]))
dif = cv2.resize(cv2.imread(SRC + '_diffuse.png'), (N, N)); ao = cv2.resize(cv2.imread(SRC + '_ao.png', 0), (N, N)).astype(float) / 255
def px(uv): return np.stack([uv[:, 0] * N, (1 - uv[:, 1]) * N], 1)
# islands = connected components of the rasterised UV layout (per garment)
isl = -np.ones(len(SF), int); CF = set(S['collarF'].tolist()) if 'collarF' in S else set()
for gid in (shirt, 1 - shirt):
    mm = np.zeros((N, N), np.uint8)
    fl = [fi for fi, f in enumerate(SF) if lab[f[0]] == gid and fi not in CF]
    for fi in fl: cv2.fillConvexPoly(mm, np.round(px(SUV[fi]) * 4).astype(np.int32), 255, shift=2)
    nl, cc = cv2.connectedComponents(cv2.dilate(mm, np.ones((3, 3), np.uint8)))
    for fi in fl:
        q = px(SUV[fi]).mean(0).astype(int); isl[fi] = gid * 10000 + cc[min(q[1], N - 1), min(q[0], N - 1)]
if CF: isl[list(CF)] = -5
out = dif.copy(); info = {}
# round 3c: cream warmed to the drawing (body_turn front chest cream BGR 220/225/236, R-B 16; the viewer lights the front ~1.16x
# and clipped the old #E4D9D4 to near-white): white BGR 198/205/218 (R-B 20), blue a touch darker so stripe contrast holds
B = np.array([float(v) for v in str(P.get('blue', '203,181,169')).split(',')]); Wc = np.array([float(v) for v in str(P.get('cream', '198,205,218')).split(',')])   # BGR
gray = cv2.cvtColor(dif, cv2.COLOR_BGR2GRAY).astype(float)
for I in np.unique(isl):
    if I < 0: continue
    fs = np.flatnonzero(isl == I)
    if lab[SF[fs[0]][0]] != shirt: continue
    m = np.zeros((N, N), np.uint8)
    for fi in fs: cv2.fillConvexPoly(m, np.round(px(SUV[fi]) * 4).astype(np.int32), 255, shift=2)
    m = cv2.dilate(m, np.ones((11, 11), np.uint8)) > 0
    # px per metre of this island (UV area vs 3D area)
    a2 = a3 = 0.0
    for fi in fs:
        q = px(SUV[fi]); p = X[SF[fi]]
        c2 = lambda a, b: a[0] * b[1] - a[1] * b[0]
        a2 += 0.5 * abs(c2(q[1] - q[0], q[2] - q[0])) + 0.5 * abs(c2(q[2] - q[0], q[3] - q[0]))
        a3 += 0.5 * np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) + 0.5 * np.linalg.norm(np.cross(p[2] - p[0], p[3] - p[0]))
    # grain: dominant gradient direction of the source stripes inside the island (structure tensor)
    gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3); gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    jxx, jyy, jxy = (gx * gx)[m].sum(), (gy * gy)[m].sum(), (gx * gy)[m].sum()
    th = 0.5 * np.arctan2(2 * jxy, jxx - jyy)          # gradient direction = across the stripes
    # px per metre ALONG the stripe-normal direction (UV layouts are anisotropic; the area-average was ~35 % off)
    def ppm_dir(dv):
        L = []; Wt = []
        for fi in fs:
            q = px(SUV[fi]); p3 = X[SF[fi]]
            for a, b, c_ in ((0, 1, 2), (0, 2, 3)):
                Q = np.stack([q[b] - q[a], q[c_] - q[a]], 1)
                if abs(np.linalg.det(Q)) < 1e-6: continue
                J = np.stack([p3[b] - p3[a], p3[c_] - p3[a]], 1) @ np.linalg.inv(Q)
                L.append(np.linalg.norm(J @ dv)); Wt.append(abs(np.linalg.det(Q)))
        L = np.array(L); o = np.argsort(L); cw = np.cumsum(np.array(Wt)[o]); return 1.0 / L[o][np.searchsorted(cw, cw[-1] / 2)]
    ppm = ppm_dir(np.array([np.cos(th), np.sin(th)])); per = P['period'] * ppm
    per_y = P['period'] * ppm_dir(np.array([-np.sin(th), np.cos(th)]))
    yy, xx = np.nonzero(m)
    s = (xx * np.cos(th) + yy * np.sin(th)) / per
    # yoke: faces of this island on the back above yoke_z -> horizontal stripes (phase from height)
    fy = np.zeros((N, N), np.uint8)
    cen3 = np.array([X[SF[fi]].mean(0) for fi in fs]); is_back = cen3[:, 1].mean() > 0.02 and np.abs(cen3[:, 0]).mean() < 0.12 and len(fs) > 100   # the back panel only
    for fi in fs:
        c = X[SF[fi]].mean(0)
        if is_back and c[2] > P['yoke_z']: cv2.fillConvexPoly(fy, np.round(px(SUV[fi]) * 4).astype(np.int32), 255, shift=2)
    # for yoke texels: stripe coordinate = height, approximated in texture space by the direction perpendicular to the grain
    sy = (-xx * np.sin(th) + yy * np.cos(th)) / per_y
    isy = fy[yy, xx] > 0
    s = np.where(isy, sy, s)
    t = (s % 1.0); edge = 0.06                           # soft stripe edges
    wgt = np.clip((np.abs(t - 0.5) - 0.25) / edge + 0.5, 0, 1)   # 1 = blue half, 0 = white half
    col = wgt[:, None] * B + (1 - wgt[:, None]) * Wc
    weave = 1 + 0.025 * np.sin(xx * 2.1) * np.sin(yy * 1.7)
    aok = 0.0 if len(fs) < 100 else 1.0                 # collar islands: the source AO there is the old flat-collar shadow
    col = col * (1 - aok * 0.15 * (1 - ao[yy, xx]))[:, None] * weave[:, None]
    # keep the source buttons: small bright round blobs on the dark source stripes
    out[yy, xx] = np.clip(col, 0, 255).astype(np.uint8)
    info[int(I)] = dict(faces=int(len(fs)), ppm=round(float(ppm), 1), period_px=round(float(per), 1), grain_deg=round(float(np.degrees(th)), 1), yoke_texels=int(isy.sum()))
# collar patch (garm/xmc_crisp.py collarUV): vertical stripes across the collar band
if 'collarUV' in S:
    cx0, cy0, cppm, cw, ch = S['collarUV']; xs_ = np.arange(int(cx0) - 4, min(int(cx0 + cw) + 4, N)); ys_ = np.arange(int(cy0) - 4, int(cy0 + ch) + 4)
    XX, YY = np.meshgrid(xs_, ys_); t = ((XX - cx0) / (P['period'] * cppm)) % 1.0
    wgt = np.clip((np.abs(t - 0.5) - 0.25) / 0.06 + 0.5, 0, 1)[..., None]
    out[YY, XX] = np.clip(wgt * B + (1 - wgt) * Wc, 0, 255).astype(np.uint8)
# chest pocket on the wearer's left (+x) front: texel -> 3D position map, pocket box in 3D; stripes inside run on, shifted
# a quarter period (a real patch pocket rarely matches), soft shadow under its bottom / outer edges, top hem band + gold topstitch
pos = np.zeros((N, N, 3), np.float32); hit = np.zeros((N, N), bool)
for fi, f in enumerate(SF):
    if lab[f[0]] != shirt: continue
    c3 = X[f].mean(0)
    if not (c3[1] < 0 and 0.0 < c3[0] < 0.2 and 1.05 < c3[2] < 1.30): continue
    q = px(SUV[fi]); p3 = X[f]
    for a, b, c_ in ((0, 1, 2), (0, 2, 3)):
        Q = np.stack([q[b] - q[a], q[c_] - q[a]], 1)
        if abs(np.linalg.det(Q)) < 1e-6: continue
        Jm = np.stack([p3[b] - p3[a], p3[c_] - p3[a]], 1) @ np.linalg.inv(Q)
        mm = np.zeros((N, N), np.uint8); cv2.fillConvexPoly(mm, np.round(np.stack([q[a], q[b], q[c_]]) * 4).astype(np.int32), 1, shift=2)
        yy2, xx2 = np.nonzero(mm); pos[yy2, xx2] = (p3[a] + (np.stack([xx2, yy2], 1) - q[a]) @ Jm.T); hit[yy2, xx2] = True
px3, pz3 = pos[..., 0], pos[..., 2]
pk = hit & (px3 > P['pk_x0']) & (px3 < P['pk_x1']) & (pz3 > P['pk_z0']) & (pz3 < P['pk_z1'])
if pk.any():
    # shift stripes inside: copy the texture from a quarter period sideways (in texture x; front panel grain ~vertical)
    sh = int(round(0.25 * info[min(info, key=lambda k: abs(info[k]['grain_deg']))]['period_px']))
    shifted = np.roll(out, sh, axis=1); out[pk] = shifted[pk]
    def band(cond): return hit & cond
    e = 0.0025; dark = np.array([0.93, 0.93, 0.94])   # j2: the grey box outline read as a drawn box
    edge = band((np.abs(px3 - P['pk_x0']) < e) | (np.abs(px3 - P['pk_x1']) < e) | (np.abs(pz3 - P['pk_z0']) < e)) & (pz3 > P['pk_z0'] - e) & (pz3 < P['pk_z1']) & (px3 > P['pk_x0'] - e) & (px3 < P['pk_x1'] + e)
    out[edge] = (out[edge] * dark).astype(np.uint8)
    hem = pk & (pz3 > P['pk_z1'] - 0.018); out[hem] = (out[hem] * 0.95).astype(np.uint8)
    gold = np.array([70, 150, 196.])                      # BGR topstitch
    st = pk & ((np.abs(pz3 - (P['pk_z1'] - 0.016)) < 0.0012) | ((np.abs(px3 - P['pk_x0'] - 0.004) < 0.0011) | (np.abs(px3 - P['pk_x1'] + 0.004) < 0.0011) | (np.abs(pz3 - P['pk_z0'] - 0.004) < 0.0011)))
    st &= (np.sin((px3 + pz3) * 2 * np.pi / 0.006) > -0.2)
    out[st] = (0.5 * out[st] + 0.5 * gold).astype(np.uint8)
info['pocket_texels'] = int(pk.sum())
# buttons: source texels much brighter than their neighbourhood in the shirt islands
br = gray - cv2.GaussianBlur(gray, (0, 0), 6)
btn = (br > 45) & (gray > 150)
btn = cv2.morphologyEx(btn.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, labm, st, cen = cv2.connectedComponentsWithStats(btn)
nb = 0
for i in range(1, n):
    if 30 < st[i, 4] < 900 and 0.6 < st[i, 2] / max(st[i, 3], 1) < 1.6:
        cx, cy = cen[i]; r = 0.5 * max(st[i, 2], st[i, 3])
        cv2.circle(out, (int(cx), int(cy)), int(r + 2), (150, 150, 155), -1, cv2.LINE_AA)
        cv2.circle(out, (int(cx), int(cy)), int(r), (228, 232, 236), -1, cv2.LINE_AA); nb += 1
# jeans recolour (luminance-preserving map to the drawing's denim)
jm = np.zeros((N, N), np.uint8)
for fi, f in enumerate(SF):
    if lab[f[0]] != shirt: cv2.fillConvexPoly(jm, np.round(px(SUV[fi]) * 4).astype(np.int32), 255, shift=2)
jm = cv2.dilate(jm, np.ones((7, 7), np.uint8)) > 0
L = gray[jm] / 255.0
tgt_dark = np.array([125, 82, 42.]); tgt_light = np.array([205, 165, 118.])   # BGR denim shadow / faded
lo, hi = np.percentile(L, 3), np.percentile(L, 97); tt = np.clip((L - lo) / (hi - lo), 0, 1)[:, None]
out[jm] = np.clip(tgt_dark * (1 - tt) + tgt_light * tt * 0.85 + 0.15 * tgt_dark * tt, 0, 255).astype(np.uint8)
# paint out the source's back waistband patch / dark labels on the jeans (callout: no brand patch): dark blobs in the jeans pieces
dark = jm & (gray < np.percentile(gray[jm], 4)) 
dark = cv2.dilate(dark.astype(np.uint8), np.ones((9, 9), np.uint8))
out = cv2.inpaint(out, dark, 9, cv2.INPAINT_TELEA)
cv2.imwrite(f'{OD}/xmc_suit_diffuse.png', out)
json.dump(dict(params=P, islands={k: v for k, v in info.items() if k != 'pocket_texels'}, pocket_texels=info.get('pocket_texels'), buttons=nb), open(f'{OD}/xmc_suit_tex.json', 'w'), indent=1)
print('TEX', len(info), 'shirt islands', 'buttons', nb)
print(json.dumps(info))
