# Sneaker decal (coordinator 12-07: drawing shows grey laces, an eyelet row and a darker sole line; the scan alone reads blank):
# ONE canonical decal painted into the shoe texture through the shoe's own UVs (the other foot is the mirrored mesh with the same
# UVs, so both feet carry the same, mirrored decal). Every texel is placed in shoe-local coords (u heel->toe 0..1, v lateral m, w height)
# by rasterising the decimated scan in UV space; laces / eyelets / sole line are drawn as functions of those coords.
# usage: xmc_sk_decal.py SHOE.glb IN_TEX.png OUT_TEX.png [lace_u0=.40 lace_u1=.70 eye_v=.017 n_eye=5 sole_w=.30]
import sys, numpy as np, cv2, trimesh
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); from xmc_glb import GLB
SRC, TIN, TOUT = sys.argv[1:4]; KW = dict(a.split('=', 1) for a in sys.argv[4:]); f = lambda k, d: float(KW.get(k, d))
s = trimesh.load(SRC).to_geometry(); g = GLB(SRC); pr = g.J['meshes'][0]['primitives'][0]
F = g.get(pr['indices']).reshape(-1, 3); UV = g.get(pr['attributes']['TEXCOORD_0']).astype(float)    # glTF: v down = image row / N
V0 = np.stack([s.vertices[:, 0], -s.vertices[:, 2], s.vertices[:, 1]], 1); sc = 0.27 / np.ptp(V0[:, 0])   # metres (shoe 270 mm)
P = V0 * sc; L = np.ptp(P[:, 0]); u = (P[:, 0].max() - P[:, 0]) / L; v = P[:, 1] - np.median(P[:, 1]); w = P[:, 2] - P[:, 2].min(); H = w.max()
nrm = trimesh.Trimesh(P, F, process=False).vertex_normals
tex = cv2.imread(TIN); N = tex.shape[0]
Q = np.zeros((N, N, 5), np.float32); hit = np.zeros((N, N), bool)          # u, v, w, n_up, |n_lat|
attr = np.stack([u, v, w, nrm[:, 2], np.abs(nrm[:, 1])], 1)
for t in F:
    q = UV[t] * N; x0, y0 = np.floor(q.min(0)).astype(int); x1, y1 = np.ceil(q.max(0)).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, N - 1), min(y1, N - 1)
    if x1 < x0 or y1 < y0: continue
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    T = np.array([[q[1, 0] - q[0, 0], q[2, 0] - q[0, 0]], [q[1, 1] - q[0, 1], q[2, 1] - q[0, 1]]])
    if abs(np.linalg.det(T)) < 1e-9: continue
    b = np.linalg.solve(T, np.stack([xs.ravel() - q[0, 0], ys.ravel() - q[0, 1]]))
    l1, l2 = b; l0 = 1 - l1 - l2; m = (l0 >= -0.02) & (l1 >= -0.02) & (l2 >= -0.02)
    if not m.any(): continue
    val = l0[m, None] * attr[t[0]] + l1[m, None] * attr[t[1]] + l2[m, None] * attr[t[2]]
    yy = ys.ravel()[m].astype(int); xx = xs.ravel()[m].astype(int); Q[yy, xx] = val; hit[yy, xx] = True
U, Vl, W, NU, NL = [Q[..., i] for i in range(5)]
out = tex.astype(np.float32)
# 1. darker sole line: a thin band at the sole's top edge, all round (drawing: grey-beige line between upper and sole)
sw = f('sole_w', 0.30) * H; band = hit & (np.abs(W - sw) < f('sole_band', 0.0018)) & (NU < 0.7)
out[band] *= f('sole_k', 0.78)
# 2. eyelets (two rows) and grey laces (bars between the rows at each eyelet pair, one diagonal cross per gap) on the upward vamp
u0, u1, ev, ne = f('lace_u0', 0.40), f('lace_u1', 0.70), f('eye_v', 0.017), int(f('n_eye', 5))
top = hit & (NU > 0.35) & (U > u0 - 0.03) & (U < u1 + 0.03)
ue = np.linspace(u0, u1, ne); lace = np.zeros((N, N), bool); eye = np.zeros((N, N), bool)
du_m = (U - 0) * L                                                       # metres along the length
for i, uu in enumerate(ue):
    for sg in (-1, 1): eye |= top & (np.hypot((U - uu) * L, Vl - sg * ev) < f('eye_r', 0.0024))
    lace |= top & (np.abs((U - uu) * L) < f('lace_w', 0.0022)) & (np.abs(Vl) < ev)
    if i + 1 < ne:                                                       # crossing diagonals between consecutive pairs
        un = ue[i + 1]
        for sg in (-1, 1):
            t_ = ((U - uu) * L) / ((un - uu) * L); vline = sg * ev * (1 - 2 * t_)
            lace |= top & (t_ > 0) & (t_ < 1) & (np.abs(Vl - vline) < f('lace_w', 0.0022) * 1.2) & (np.abs(Vl) < ev)
lace_c = np.array([int(c) for c in KW.get('lace_bgr', '168,170,172').split(',')], np.float32)
eye_c = np.array([int(c) for c in KW.get('eye_bgr', '120,122,126').split(',')], np.float32)
out[lace] = 0.25 * out[lace] + 0.75 * lace_c; out[eye] = eye_c
o8 = np.clip(out, 0, 255).astype(np.uint8); cv2.imwrite(TOUT, o8)
print('SK_DECAL', dict(texels=int(hit.sum()), sole=int(band.sum()), lace=int(lace.sum()), eye=int(eye.sum()), H_mm=round(H * 1000), L_mm=round(L * 1000)))
