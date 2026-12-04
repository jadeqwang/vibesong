"""r4_preview.py OUT.png SKIN.png EYE.png [yaws] [--keys keys.npz --key NAME] [--toon]: lock-free textured preview (numpy raster,
ortho r4_lib.Cam) of the Head (face_uv) + eyeballs (their front-projection UVs) from the r4 dump. Lambert or toon."""
import sys, os, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(__file__)); from r4_lib import raster, Cam, load_dump, vnormals
a = sys.argv[1:]; toon = '--toon' in a; a = [x for x in a if x != '--toon']
keys = key = None
if '--keys' in a: i = a.index('--keys'); keys = np.load(a[i + 1]); key = a[i + 3]; a = a[:i] + a[i + 4:]
out, skin, eye = a[0], a[1], a[2]; yaws = [float(y) for y in (a[3] if len(a) > 3 else '0,35,80').split(',')]
D = os.environ.get('DUMP', 'out/jade_r4/dump'); S = int(os.environ.get('PS', 700)); half = float(os.environ.get('HALF', 0.1))
cz = float(os.environ.get('CZ', 1.41))
objs = []
for n, tx in (('Head', skin), ('Eye.L', eye), ('Eye.R', eye)):
    d = load_dump(os.path.join(D, f'dump_{n}.npz')); V = d['sk_Basis']
    if keys is not None and f'{n}|{key}' in keys: V = keys[f'{n}|{key}']
    elif keys is not None and f'{n}|Basis' in keys: V = keys[f'{n}|Basis']
    objs.append((V, d['Tv'], d['T'], d['UV'], np.asarray(Image.open(tx).convert('RGB')).astype(float) / 255, vnormals(V, d['Tv'])))
Lw = np.array([-0.45, -0.75, 0.5]); Lw /= np.linalg.norm(Lw)
panels = []
for yaw in yaws:
    cam = Cam(yaw, cz=cz, half=half, S=S); zb = tid = bary = None; offs = [0]
    for V, Tv, T, UV, tex, N in objs:
        zb, tid, bary = raster(*cam.proj(V), Tv, S, zb, tid, bary, offs[-1]); offs.append(offs[-1] + len(Tv))
    img = np.full((S, S, 3), 0.42)
    for k, (V, Tv, T, UV, tex, N) in enumerate(objs):
        m = (tid >= offs[k]) & (tid < offs[k + 1])
        if not m.any(): continue
        t = tid[m] - offs[k]; b = bary[m]
        uv = (UV[T[t]] * b[..., None]).sum(1); H, W = tex.shape[:2]
        col = np.stack([ndi.map_coordinates(tex[..., c], [(1 - uv[:, 1]) * H - 0.5, uv[:, 0] * W - 0.5], order=1, mode='nearest') for c in range(3)], -1)
        n = (N[Tv[t]] * b[..., None]).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True)
        if k > 0: sh = np.ones(len(n))
        elif toon:
            hc = np.array([0.006, 0.05, 1.42]); p = (V[Tv[t]] * b[..., None]).sum(1); sn = p - hc; sn /= np.linalg.norm(sn, axis=1, keepdims=True)
            nn = 0.45 * n + 0.55 * sn; nn /= np.linalg.norm(nn, axis=1, keepdims=True)
            sh = np.clip(((nn @ Lw) + 0.12) / 0.08, 0, 1); col = col * (np.array([0.92, 0.80, 0.80]) + (1 - np.array([0.92, 0.80, 0.80])) * sh[:, None]); sh = np.ones(len(n))
        else: sh = 0.62 + 0.45 * np.clip(n @ Lw, 0, 1)
        img[m] = col * sh[:, None]
    panels.append(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)))
W = Image.new('RGB', (S * len(panels), S)); [W.paste(p, (S * i, 0)) for i, p in enumerate(panels)]; W.save(out); print('PREVIEW', out)
