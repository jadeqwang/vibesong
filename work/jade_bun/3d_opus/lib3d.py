"""Shared helpers for the 3D bun: GLB mesh loading (world = bind pose), the v5 turnaround cameras (proxy/cams.py,
1024x1280 padded frame), a CPU painter's-algorithm label raster, and v5 landmarks (H = chin - hair top)."""
import sys, json, numpy as np, cv2
ROOT = '/home/jade/Documents/vibesong'
sys.path.insert(0, ROOT + '/assets/concepts/jade_turn_r2_bun/proxy'); sys.path.insert(0, ROOT + '/work/jade_r15/tmp/opus_j5/tools')
import cams
from jbglb import GLB
VIEWS = ['head_front', 'head_high_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r', 'head_back']
V5 = ROOT + '/assets/concepts/jade_turn_r2_bun/v5'
LM = json.load(open(ROOT + '/work/jade_bun/v2/landmarks.json'))
CORE = ROOT + '/work/jade_r15/tmp/opus_j5/build/oj_core_j1c.glb'
def load_mesh(g, name):
    m = next(m for m in g.J['meshes'] if m['name'] == name); V = []; F = []; o = 0
    for p in m['primitives']:
        v = g.get(p['attributes']['POSITION']); f = g.get(p['indices']).reshape(-1, 3)
        V.append(v); F.append(f + o); o += len(v)
    return np.vstack(V).astype(np.float64), np.vstack(F)
def raster(parts, view, res=(1024, 1280), cam=None):
    """parts: list of (V, F, label>0). Returns label image (H, W) uint8 + depth (nearer = bigger)."""
    c = cam or cams.cam(view); W, Hh = res; lab = np.zeros((Hh, W), np.uint8)
    tris = []; depth = []; labels = []
    for V, F, l in parts:
        uv, d = c.project(V); t = uv[F]; dz = d[F].mean(1)
        tris.append(t); depth.append(dz); labels.append(np.full(len(F), l, np.uint8))
    T = np.concatenate(tris); D = np.concatenate(depth); L = np.concatenate(labels)
    o = np.argsort(D)   # far first
    S = 8; Ti = np.round(T * S).astype(np.int32)
    for i in o:
        cv2.fillConvexPoly(lab, Ti[i], int(L[i]), lineType=cv2.LINE_8, shift=3)
    return lab
def hair_mask_v5(view, thr=70):
    im = cv2.imread(f'{V5}/{view}.png'); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); return g < thr, im
def raster_col(parts, view, bg=(212, 210, 213), res=(1024, 1280), cam=None, shade=True):
    """parts: list of (V, F, per-face BGR colours (n,3)). Painter's algorithm; simple Lambert from the camera direction."""
    c = cam or cams.cam(view); W, Hh = res; im = np.zeros((Hh, W, 3), np.uint8); im[:] = bg
    T = []; D = []; Cl = []
    for V, F, col in parts:
        uv, d = c.project(V); t = uv[F]; T.append(t); D.append(d[F].mean(1))
        if shade:
            n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
            k = 0.55 + 0.45 * np.abs(n @ c.z); col = col * k[:, None]
        Cl.append(col)
    T = np.concatenate(T); D = np.concatenate(D); Cl = np.concatenate(Cl).clip(0, 255).astype(np.uint8)
    Ti = np.round(T * 8).astype(np.int32)
    for i in np.argsort(D): cv2.fillConvexPoly(im, Ti[i], Cl[i].tolist(), lineType=cv2.LINE_8, shift=3)
    return im
