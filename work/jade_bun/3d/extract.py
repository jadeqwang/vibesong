"""Extract the updo hair from the aligned Hunyuan mesh (out/TAG_Vjade.npy): dark faces (texture luminance), minus pencil colours,
minus small dark islands (brows, eyes, lashes), minus the black top/collar (below the neck line, inside the neck radius).
Keeps the largest connected dark region(s). Writes out/TAG_hair_raw.npz (V, F, C)."""
import sys, numpy as np, trimesh
sys.path.insert(0, '.'); from lib3d import *
tag = sys.argv[1]; d = np.load(f'out/{tag}.npz'); V = np.load(f'out/{tag}_Vjade.npy'); F = d['F']; C = d['C'][:, ::-1]   # RGB
fc = C[F].mean(1); lum = fc @ [0.3, 0.59, 0.11]; fv = V[F].mean(1)
yellowish = (fc[:, 0] > 120) & (fc[:, 1] > 90) & (fc[:, 0] - fc[:, 2] > 50)
dark = (lum < 80) & ~yellowish & (np.abs(fc[:, 0] - fc[:, 2]) < 40)
# black top: below 1.375 and close to the neck axis (r < 7.5 cm from the neck centre) or below 1.33 anywhere
nc = np.array([0.0, 0, -0.01]); r = np.hypot(fv[:, 0] - nc[0], fv[:, 2] - nc[2])
top = (fv[:, 1] < 1.33) | ((fv[:, 1] < 1.385) & (r < 0.075) & (fv[:, 2] > -0.03))
sel = dark & ~top
m = trimesh.Trimesh(V, F[sel], process=False)
cc = trimesh.graph.connected_components(m.face_adjacency, nodes=np.arange(len(m.faces)), min_len=1)
cc = sorted(cc, key=len, reverse=True); print('components', [len(c) for c in cc[:8]])
keep = np.concatenate([c for c in cc if len(c) > 2000]); fidx = np.nonzero(sel)[0][keep]
Fh = F[fidx]; u = np.unique(Fh); remap = -np.ones(len(V), int); remap[u] = np.arange(len(u))
np.savez(f'out/{tag}_hair_raw.npz', V=V[u], F=remap[Fh], C=C[u], FT=d['FT'][fidx], VT=d['VT'])
print('hair faces', len(Fh), 'verts', len(u), 'y range', V[u][:, 1].min(), V[u][:, 1].max())
