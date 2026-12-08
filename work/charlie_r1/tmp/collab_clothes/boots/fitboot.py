"""WorkBoot (JMDavis, CC-BY-4.0) -> Charlie's boots (xcc). Places one boot per foot on the fitted interim boot (boots_toigo:
footprint axis, sole height, length from the drawing-fitted gfit), mirrored for the other foot; skin weights from the nearest
toigo verts. Texture: maker text painted out, colour moved to the drawn brown (Lab mean/std), lighter scuffed toes.
usage: fitboot.py GARMENTS_IN.npz GARMENTS_OUT.npz TEX_OUT.png [len_scale=1.0] [h_scale=1.12] [dL=-8] [toe_out_deg=0] [width_scale=1.0]"""
import sys, numpy as np, cv2
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/boots'); import gltfload
from scipy.spatial import cKDTree
R = '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/'
GIN, GOUT, TOUT = sys.argv[1:4]; LS = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0; HS = float(sys.argv[5]) if len(sys.argv) > 5 else 1.12; DL = float(sys.argv[6]) if len(sys.argv) > 6 else -8.0
YAW = np.radians(float(sys.argv[7])) if len(sys.argv) > 7 else 0.0
WS = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0; DZ = float(sys.argv[9]) if len(sys.argv) > 9 else 0.0   # DZ: forward shift along the foot (drawn side view: boot ~3 cm further forward)   # xcc29+: extra lateral (width) scale; drawn boots are chunkier than the WorkBoot   # xcc27+: toe-out yaw about the shaft centre (drawn boots splay out)
P, gj = gltfload.load(R+'dl/workboot/x/scene.gltf'); p = P[0]
Vb = p['V'].copy(); Fb = p['F']; UVb = p['UV']
# local frame: toe = -x, up = y, sole y=0 -> canonical: toe +z
Vc = np.c_[-Vb[:, 2], Vb[:, 1], -Vb[:, 0]]           # rotate 90 deg about y: (-x) -> +z
Lw = np.ptp(Vc[:, 2])
G = dict(np.load(GIN)); B = G['boots_toigo/V']; Wt = G['boots_toigo/Wdense']
out_V, out_F, out_VT, out_W = [], [], [], []
for sd in (-1, 1):
    m = np.sign(B[:, 0]) == sd; b = B[m]
    xz = b[:, [0, 2]]; c = xz.mean(0); u, s_, vt = np.linalg.svd(xz-c, full_matrices=False); a = vt[0]
    t = (xz-c) @ a
    # toe end = the end with the LOWER top (the shaft is at the heel)
    hi_p = b[t > np.percentile(t, 80), 1].max(); hi_n = b[t < np.percentile(t, 20), 1].max()
    if hi_p > hi_n: a = -a; t = -t
    Lt = np.ptp(t); sc = Lt/Lw*LS
    V = Vc*sc; V[:, 1] *= HS; V[:, 0] *= WS                              # drawn boots are a bit taller than the model's shaft
    if sd < 0: V[:, 0] *= -1                            # mirror for the other foot
    # orient: canonical +z -> a ; centre footprint ; sole on the toigo sole
    ang = np.arctan2(a[0], a[1]); ca, sa = np.cos(ang), np.sin(ang)
    Rm = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]); V = V @ Rm.T
    tv = (V[:, [0, 2]]) @ a; V[:, [0, 2]] += c - a*((tv.max()+tv.min())/2) - (V[:, [0, 2]].mean(0) - a*((V[:, [0, 2]].mean(0)) @ a))*0
    # lateral centring on the toigo footprint centre line
    n = np.array([-a[1], a[0]]); V[:, [0, 2]] += n*(((xz-c) @ n).mean() - ((V[:, [0, 2]]-c) @ n).mean())
    V[:, 1] += b[:, 1].min() - V[:, 1].min()
    if YAW:
        top = V[:, 1] > V[:, 1].max()-0.03; pc = V[top][:, [0, 2]].mean(0); ya = sd*YAW; cy, sy = np.cos(ya), np.sin(ya)
        d2 = V[:, [0, 2]]-pc; V[:, 0] = pc[0]+cy*d2[:, 0]+sy*d2[:, 1]; V[:, 2] = pc[1]-sy*d2[:, 0]+cy*d2[:, 1]
    V[:, [0, 2]] += a*DZ
    F = Fb[:, ::-1] if sd < 0 else Fb
    dd, ii = cKDTree(b).query(V, k=4); w = 1/np.maximum(dd, 1e-4)**2; w /= w.sum(1, keepdims=True)
    W = np.einsum('nk,nkj->nj', w, Wt[m][ii])
    o = sum(len(x) for x in out_V); out_V.append(V); out_F.append(F+o); out_VT.append(np.c_[UVb[:, 0], 1-UVb[:, 1]]); out_W.append(W)
    print('side', sd, 'toigo len %.3f -> scale %.2f, boot h %.3f w %.3f' % (Lt, sc, np.ptp(V[:, 1]), np.ptp(V @ np.r_[n[0], 0, n[1]])))
for k in [k for k in G if k.startswith('boots_toigo/')]: G.pop(k)
V = np.vstack(out_V); F = np.vstack(out_F)
G['boots_work/V'] = V.astype(np.float32); G['boots_work/F'] = F; G['boots_work/FT'] = F.copy(); G['boots_work/VT'] = np.vstack(out_VT).astype(np.float32)
G['boots_work/Wdense'] = np.vstack(out_W).astype(np.float32)
np.savez(GOUT, **G)
# ---- texture
T = cv2.imread(R+'dl/workboot/x/textures/BootMaterial1_baseColor.png')
for (x0, y0, x1, y1) in ((2140, 750, 2470, 885), (1485, 3195, 1605, 3275)):   # maker text: paint out (no brands unless drawn)
    roi = T[y0:y1, x0:x1]; g_ = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY); med = np.median(g_)
    mk = (g_ < med*0.62).astype(np.uint8); mk = cv2.dilate(mk, np.ones((9, 9), np.uint8))
    full = np.zeros(T.shape[:2], np.uint8); full[y0:y1, x0:x1] = mk; T = cv2.inpaint(T, full, 15, cv2.INPAINT_TELEA)
im = cv2.imread(R+'../../../../assets/concepts/charlie_turn_r1/body_turn.png'); C = np.load(R+'seg_body_turn.npz')['cls']
dl = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)[C == 4]
lab = cv2.cvtColor(T, cv2.COLOR_BGR2LAB).astype(np.float32); valid = T.max(2) < 250   # atlas background is white
mu_t, sd_t = lab[valid].mean(0), lab[valid].std(0); mu_d, sd_d = dl.mean(0), dl.std(0)
lab2 = (lab-mu_t)/np.maximum(sd_t, 1e-3)*np.minimum(sd_d, sd_t*1.2)+mu_d+[DL, 0, 0]   # engine light reads lighter than the drawing
# scuffed lighter toes: texels whose 3D point is in the front 22 % of the boot (canonical frame), noisy lightening
Hh, Ww = T.shape[:2]; tz = np.full((Hh, Ww), -1.0, np.float32)
Zc = (Vc[:, 2]-Vc[:, 2].min())/Lw; Yc = Vc[:, 1]/np.ptp(Vc[:, 1])
uvp = np.c_[UVb[:, 0]*Ww, UVb[:, 1]*Hh]
for f in Fb:
    q = uvp[f].astype(np.int32)
    if Zc[f].mean() < 0.72 or Yc[f].mean() < 0.06: continue
    msk = np.zeros((Hh, Ww), np.uint8); cv2.fillConvexPoly(msk, q, 1)
    tz[msk > 0] = Zc[f].mean()
toe = np.clip((tz-0.72)/0.2, 0, 1)
rng = np.random.default_rng(3); nz = cv2.GaussianBlur(rng.random((Hh//8, Ww//8)).astype(np.float32), (0, 0), 2); nz = cv2.resize(nz, (Ww, Hh))
nz = np.clip((nz-nz.min())/(np.ptp(nz)+1e-6)*1.6-0.3, 0, 1)
lab2[..., 0] += 22*toe*nz
out = cv2.cvtColor(np.clip(lab2, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR); out[~valid] = T[~valid]
out = cv2.resize(out, (2048, 2048), interpolation=cv2.INTER_AREA); cv2.imwrite(TOUT, out)
print('BOOTTEX', TOUT, 'drawn L mean %.1f, tex L mean %.1f -> %.1f' % (mu_d[0], mu_t[0], lab2[valid][:, 0].mean()))
