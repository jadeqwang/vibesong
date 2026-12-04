"""r4_guides.py OUTDIR HEAD_V.npy HEAD_F.json EYES_V.npy EYES_F.json [yaws]: plain shaded guide renders of the untextured head
(skin grey-peach, white eyeballs) at ortho yaw cameras (r4_lib.Cam) for the image-model painters. Writes guide_<yaw>.png + cams.json"""
import sys, os, json, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__)); from r4_lib import raster, Cam, vnormals
from geom import tris
out, hv, hf, ev, ef = sys.argv[1:6]; yaws = [float(y) for y in (sys.argv[6] if len(sys.argv) > 6 else '0,35,80').split(',')]
os.makedirs(out, exist_ok=True)
HV = np.load(hv); HT = tris(json.load(open(hf))); EV = np.load(ev); ET = tris(json.load(open(ef)))
zcut = float(os.environ.get('ZCUT', 1.30))
HT = HT[(HV[HT][:, :, 2].min(1) > zcut)]
meshes = [(HV, HT, np.array([238, 205, 186.])), (EV, ET, np.array([248, 248, 250.]))]
L = np.array([-0.35, -0.8, 0.5]); L /= np.linalg.norm(L)
cams = {}
for yaw in yaws:
    c = Cam(yaw); S = c.S; zb = tid = bary = None; Ns = []; off = 0; tri_m = []
    for mi, (V, T, col) in enumerate(meshes):
        X, Y, Z = c.proj(V); zb, tid, bary = raster(X, Y, Z, T, S, zb, tid, bary, off); off += len(T); tri_m.append((V, T, col, vnormals(V, T)))
    img = np.full((S, S, 3), 255.0)
    offs = np.cumsum([0] + [len(m[1]) for m in tri_m])
    for mi, (V, T, col, N) in enumerate(tri_m):
        m = (tid >= offs[mi]) & (tid < offs[mi + 1])
        if not m.any(): continue
        t = T[tid[m] - offs[mi]]; b = bary[m]
        n = (N[t] * b[..., None]).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True)
        sh = 0.55 + 0.45 * np.clip(n @ L, 0, 1)
        img[m] = col * sh[:, None]
    Image.fromarray(img.clip(0, 255).astype(np.uint8)).save(os.path.join(out, f'guide_{int(yaw):03d}.png'))
    cams[int(yaw)] = c.to_json()
json.dump(cams, open(os.path.join(out, 'cams.json'), 'w'), indent=1); print('GUIDES', list(cams))
