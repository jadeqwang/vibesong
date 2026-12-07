# MaxBody skin texture (round 3c): tone-matched copy of Max's skin atlas for the MaxBody mesh only (head material untouched).
# texel = LF(per-vertex colour field, solved on the mesh) + HF(original atlas detail: freckles/grain carry on).
# LF: pinned to the head texture's own low-frequency colour on the fixed seam ring (unmoved verts) and, far below the seam
# (new z < zlo), to the body skin graded to the neck tone; everything between is a harmonic (soft) blend -> no tone step,
# no squeezed shading in the neck band.  usage: xmc_bodytex.py ATLAS_GLB BUILD_maxbody.npz OUT.png [zlo=1.20 hfband=0.5]
import sys, numpy as np, cv2
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); from xmc_glb import GLB
from scipy.sparse import coo_matrix
SRC, MB, OUT = sys.argv[1:4]; P = dict(zlo=1.33, hfband=0.0, sig=6.0, face=1.0)
for kv in sys.argv[4:]: k, v = kv.split('='); P[k] = float(v)
g = GLB(SRC); bv = g.J['bufferViews'][g.J['images'][0]['bufferView']]
off = bv.get('byteOffset', 0); A = cv2.imdecode(np.frombuffer(bytes(g.bin[off:off + bv['byteLength']]), np.uint8), cv2.IMREAD_UNCHANGED)
alpha = A[:, :, 3:] if A.shape[2] == 4 else None; I = A[:, :, :3].astype(np.float32); H, W = I.shape[:2]
# coverage of the original Body UV layout (normalised blur stays inside islands)
pr = g.J['meshes'][0]['primitives'][0]; UVb = g.get(pr['attributes']['TEXCOORD_0']).astype(float); Fb = g.get(pr['indices']).reshape(-1, 3)
cov = np.zeros((H, W), np.uint8)
for t in np.round(UVb[Fb] * [W, H] * 4).astype(np.int32): cv2.fillConvexPoly(cov, t, 1, shift=2)
cov = cv2.dilate(cov, np.ones((3, 3), np.uint8)).astype(np.float32)
k = int(P['sig'] * 3) * 2 + 1
LFimg = cv2.GaussianBlur(I * cov[..., None], (k, k), P['sig']) / np.maximum(cv2.GaussianBlur(cov, (k, k), P['sig']), 1e-4)[..., None]
HF = I - LFimg
M = np.load(MB); Vn, V0, UV, F, moved, w = M['V'], M['V0'], M['UV'], M['F'], M['moved'], M['w']; z1 = float(M['z1'])
def samp(img, uv):
    x = np.clip(uv[:, 0] * W - 0.5, 0, W - 1); y = np.clip(uv[:, 1] * H - 0.5, 0, H - 1)
    return cv2.remap(img, x.astype(np.float32)[:, None], y.astype(np.float32)[:, None], cv2.INTER_LINEAR)[:, 0]
c = samp(LFimg, UV).astype(float)
ring = ~moved
# ring colour = the head texels actually rendered just above the ring: sample inside each adjacent untouched head triangle
idx = M['idx']; mall = M['moved_all']; V0a = M['V0_all']
head_t = ~mall[Fb].any(1); acc = {}
for t in np.flatnonzero(head_t & np.isin(Fb, idx[ring]).any(1)):
    f = Fb[t]
    for k in range(3):
        bc = np.full(3, 0.2); bc[k] = 0.6; col = samp(I, (bc @ UVb[f])[None])[0]
        acc.setdefault(int(f[k]), []).append(col)
pos = {int(v): i for i, v in enumerate(idx)}
for v, cols in acc.items():
    if v in pos and ring[pos[v]]: c[pos[v]] = np.median(cols, 0)
# neck tone: head texels mid-neck (z 1.365-1.385, front/sides), sampled at vertex UVs; chest tone: body LF
nv = (~mall) & (V0a[:, 2] > 1.365) & (V0a[:, 2] < 1.385) & (np.abs(V0a[:, 0]) < 0.05) & (V0a[:, 1] < 0)
neck_tone = np.median(samp(I, UVb[nv]), 0); chest = (V0[:, 2] > 1.00) & (V0[:, 2] < 1.22) & (np.abs(V0[:, 0]) < 0.15)
gain = neck_tone / np.median(c[chest], 0); neck = ring
if P.get('face', 1):
    # coordinator 3c: body base tone = the face's LIT skin (forehead + cheeks), not the shadow-painted neck
    fr = V0a[:, 1] < np.percentile(V0a[(~mall) & (V0a[:, 2] > 1.45), 1], 30)
    fh = (~mall) & fr & (V0a[:, 2] > 1.56) & (V0a[:, 2] < 1.60) & (np.abs(V0a[:, 0]) < 0.035)
    ck = (~mall) & fr & (V0a[:, 2] > 1.46) & (V0a[:, 2] < 1.50) & (np.abs(V0a[:, 0]) > 0.035) & (np.abs(V0a[:, 0]) < 0.055)
    neck_tone = np.median(samp(I, UVb[fh | ck]), 0); print('face lit tone (BGR)', neck_tone.round(1), 'forehead', int(fh.sum()), 'cheek', int(ck.sum()))
print('neck LF (BGR)', c[neck].mean(0).round(1), 'chest LF', c[chest].mean(0).round(1), 'gain', gain.round(3))
# Max's body below the neck is UV-collapsed onto one flat swatch texel, so the atlas can't carry a blend: MaxBody gets its own
# ramp texture. UV = (angle around the neck axis over two periods, harmonic blend a): a=0 on the seam ring (colour = head texels
# just above, by angle), a=1 from zlo down (neck tone). Triangles across the angle wrap get duplicated verts (+1 period).
low = (Vn[:, 2] < P['zlo']) & ~ring
key = np.unique(np.round(Vn, 6), axis=0, return_inverse=True)[1].ravel(); K = key.max() + 1
e = np.r_[np.c_[key[F[:, 0]], key[F[:, 1]]], np.c_[key[F[:, 1]], key[F[:, 2]]], np.c_[key[F[:, 2]], key[F[:, 0]]]]
Adj = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(K, K)).tocsr(); Adj = ((Adj + Adj.T) > 0).astype(float); deg = np.asarray(Adj.sum(1)).ravel() + 1e-9
ak = np.full(K, 0.5); rk = np.zeros(K, bool); np.logical_or.at(rk, key, ring); lk = np.zeros(K, bool); np.logical_or.at(lk, key, low)
ak[rk] = 0; ak[lk & ~rk] = 1; fk = rk | lk
for _ in range(4000):
    an = (Adj @ ak) / deg; ak[~fk] = an[~fk]
a = ak[key]
c0 = Vn[ring, :2].mean(0); th = (np.arctan2(Vn[:, 1] - c0[1], Vn[:, 0] - c0[0]) / (2 * np.pi)) % 1.0
# ring tone by angle (smoothed), table over 256 angle bins
NB = 256; tb = (np.arange(NB) + 0.5) / NB; rth = th[ring]; rc = c[ring]
dd = np.abs(((tb[:, None] - rth[None, :]) + 0.5) % 1.0 - 0.5); ww = np.exp(-(dd / 0.03) ** 2) + 1e-12
ring_tone = (ww @ rc) / ww.sum(1, keepdims=True)
print('ring tone range (BGR)', ring_tone.min(0).round(1), ring_tone.max(0).round(1), 'neck tone', neck_tone.round(1))
TW, TH = 2 * NB, 64
av = (np.arange(TH) + 0.5) / TH
img = (1 - av)[:, None, None] * np.tile(ring_tone, (2, 1))[None] + av[:, None, None] * neck_tone[None, None]
# duplicate verts of wrap triangles
U = np.stack([th / 2, a * (TH - 1) / TH + 0.5 / TH], 1)
Fn = F.copy(); extra = []
span = th[F].max(1) - th[F].min(1); wrap = np.flatnonzero(span > 0.5)
for t in wrap:
    for k in range(3):
        v = F[t, k]
        if th[v] < 0.5: extra.append(v); Fn[t, k] = len(th) + len(extra) - 1
extra = np.array(extra, int); U = np.r_[U, np.stack([(th[extra] + 1) / 2, U[extra, 1]], 1)] if len(extra) else U
cv2.imwrite(OUT, np.clip(img, 0, 255).astype(np.uint8))
np.savez(OUT.replace('.png', '_uv.npz'), UV=U, F=Fn, dup=extra)
print('BODYTEX ramp', OUT, (TW, TH), 'wrap tris', len(wrap), 'dup verts', len(extra))
