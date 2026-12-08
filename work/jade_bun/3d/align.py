"""Similarity-align a Hunyuan head (out/TAG.npz) into Jade's 3D head frame by fitting its silhouette to the v5 drawings'
silhouettes (above the chin) under the solved turnaround cameras (front, back, profile_l, profile_r; the 3/4 drawings are
not 3D-consistent). The cameras were solved on Jade's 3D head, so a good silhouette fit also puts the Hunyuan face on hers.
Then reports the face fit: distance of Hunyuan skin points (face) to Jade's Body surface. Writes out/TAG_align.json."""
import sys, json, numpy as np, cv2
sys.path.insert(0, '.'); from lib3d import *
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation as R
tag = sys.argv[1]; d = np.load(f'out/{tag}.npz'); V0 = d['V']; C = d['C']
FITV = ['head_front', 'head_back', 'head_profile_l', 'head_profile_r']
SC = 4   # quarter-res masks
def fg(v):
    im = cv2.imread(f'{V5}/{v}.png').astype(int); bg = np.median(np.r_[im[:40].reshape(-1, 3), im[:, :20].reshape(-1, 3)], 0)
    m = (np.abs(im - bg).max(2) > 16).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m[LM[v]['chin']:] = 0
    return cv2.resize(m, (1024 // SC, 1280 // SC), interpolation=cv2.INTER_AREA) > 0.5
TGT = {v: fg(v) for v in FITV}
CAM = {v: cams.cam(v) for v in FITV}
sub = V0[::3]
def xf(p, V):
    s = np.exp(p[0]); rot = R.from_rotvec(p[1:4]).as_matrix(); return (V @ rot.T) * s + p[4:7]
def sil(V, v):
    uv, _ = CAM[v].project(V); u = (uv / SC).astype(int); m = np.zeros((1280 // SC, 1024 // SC), np.uint8)
    ok = (u[:, 0] >= 0) & (u[:, 0] < 1024 // SC) & (u[:, 1] >= 0) & (u[:, 1] < 1280 // SC); m[u[ok, 1], u[ok, 0]] = 1
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); m[LM[v]['chin'] // SC:] = 0; return m > 0
def loss(p):
    V = xf(p, sub); l = 0
    for v in FITV:
        a = sil(V, v); b = TGT[v]; l += 1 - (a & b).sum() / max((a | b).sum(), 1)
    return l / len(FITV)
# init: scale so the Hunyuan top (0.93) .. shoulders map roughly onto Jade's head; Jade hair top ~1.65, chin ~1.37
g = GLB(CORE); BV, BF = load_mesh(g, 'Body')
s0 = 0.26 / 0.93 * 1.25
best = None
for ty in (1.20, 1.25, 1.30):
    for sc in (0.30, 0.34, 0.38):
        p0 = np.array([np.log(sc), 0, 0, 0, 0, ty, -0.02]); l = loss(p0)
        if best is None or l < best[0]: best = (l, p0)
print('init', best)
r = minimize(loss, best[1], method='Powell', options=dict(maxiter=4000, xtol=1e-4, ftol=1e-5))
p = r.x; print('fit loss', r.fun, 'scale', np.exp(p[0]), 'rot deg', np.degrees(p[1:4]), 't', p[4:7])
per = {}
for v in VIEWS:
    CAM.setdefault(v, cams.cam(v))
    if v not in TGT: TGT[v] = fg(v)
    a = sil(xf(p, sub), v); b = TGT[v]; per[v] = float((a & b).sum() / max((a | b).sum(), 1))
print('IoU above chin', {k: round(x, 3) for k, x in per.items()})
# face fit: skin-coloured Hunyuan points in the face zone -> nearest Jade Body surface distance
from scipy.spatial import cKDTree
Vt = xf(p, V0); c = C[:, ::-1]   # BGR->RGB
skin = (c[:, 0] > 150) & (c[:, 0] - c[:, 2] > 30) & (c[:, 1] > 90) & ~((c[:, 1] / np.maximum(c[:, 0], 1) > 0.78) & (c[:, 2] < 110))
face = skin & (Vt[:, 1] > 1.38) & (Vt[:, 1] < 1.56) & (Vt[:, 2] > 0.02)
import trimesh
bm = trimesh.Trimesh(BV, BF, process=False)
hv = BF[(BV[BF][:, :, 1].min(1) > 1.30)]; hm = trimesh.Trimesh(BV, hv, process=False)
pts = Vt[face][::5]; _, dist, _ = trimesh.proximity.closest_point(hm, pts)
print('face pts', len(pts), 'dist mm median/p90', np.median(dist) * 1000, np.percentile(dist, 90) * 1000)
json.dump(dict(p=p.tolist(), scale=float(np.exp(p[0])), iou=per, face_mm_med=float(np.median(dist) * 1000), face_mm_p90=float(np.percentile(dist, 90) * 1000)), open(f'out/{tag}_align.json', 'w'), indent=1)
np.save(f'out/{tag}_Vjade.npy', Vt)
