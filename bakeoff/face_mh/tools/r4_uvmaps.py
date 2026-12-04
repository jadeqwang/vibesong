"""r4_uvmaps.py DUMP_DIR RES: per-texel 3D position / normal / valid maps of the Head in its face_uv (from r4_dump.py), plus
the occluder set for visibility. Writes DUMP_DIR/uvmaps_<RES>.npz (pos, nrm, valid). Basis shape (no expression)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); from r4_lib import raster, load_dump, vnormals
D, RES = sys.argv[1], int(sys.argv[2])
h = load_dump(os.path.join(D, 'dump_Head.npz')); V = h.get("sk_Basis", h["V"]) + (np.load(os.environ["DELTA"]) if os.environ.get("DELTA") else 0); T, Tv, UV = h['T'], h['Tv'], h['UV']
N = vnormals(V, Tv)
X = UV[:, 0] * RES; Y = (1 - UV[:, 1]) * RES
zb, tid, bary = raster(X, Y, None, T, RES)
valid = tid >= 0; t = Tv[np.maximum(tid, 0)]
pos = (V[t] * bary[..., None]).sum(2); nrm = (N[t] * bary[..., None]).sum(2)
nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True) + 1e-12
pos[~valid] = 0; nrm[~valid] = 0
np.savez_compressed(os.path.join(D, f'uvmaps_{RES}.npz'), pos=pos.astype(np.float32), nrm=nrm.astype(np.float32), valid=valid, tid=tid.astype(np.int32))
print('UVMAPS', RES, valid.mean())
