"""Load a Hunyuan OBJ (+texture) -> npz: V, F, UV per vertex (OBJ has per-corner UVs; we split), vertex colour sampled from the texture."""
import sys, numpy as np, cv2
src, out = sys.argv[1], sys.argv[2]
V = []; VT = []; F = []; FT = []
with open(src + '/model_urls_obj.obj') as f:
    for l in f:
        if l.startswith('v '): V.append(l.split()[1:4])
        elif l.startswith('vt '): VT.append(l.split()[1:3])
        elif l.startswith('f '):
            p = [x.split('/') for x in l.split()[1:4]]; F.append([int(a[0]) - 1 for a in p]); FT.append([int(a[1]) - 1 for a in p])
V = np.array(V, float); VT = np.array(VT, float); F = np.array(F); FT = np.array(FT)
tex = cv2.imread(src + '/model_urls_texture.png')
h, w = tex.shape[:2]
# per-face-corner colour -> per-vertex mean
uv = VT[FT.ravel()]; px = np.clip((uv[:, 0] * (w - 1)).astype(int), 0, w - 1); py = np.clip(((1 - uv[:, 1]) * (h - 1)).astype(int), 0, h - 1)
cc = tex[py, px].astype(float)
C = np.zeros((len(V), 3)); n = np.zeros(len(V)); np.add.at(C, F.ravel(), cc); np.add.at(n, F.ravel(), 1); C /= np.maximum(n, 1)[:, None]
print(len(V), len(F), V.min(0), V.max(0))
np.savez(out, V=V, F=F, C=C, VT=VT, FT=FT)
