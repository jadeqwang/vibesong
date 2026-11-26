import numpy as np
from scipy import ndimage as nd
def hexset(s): return [int(x, 16) for x in s.split(',')] if s else []
def keyof(rgb): return rgb[..., 0].astype(np.int32) * 65536 + rgb[..., 1].astype(np.int32) * 256 + rgb[..., 2]
def skinlike(rgb):
    r, g, b = [rgb[..., i].astype(int) for i in range(3)]
    return (r > 200) & (r - b > 25) & (r - b < 90) & (g > 150) & (r > g)
def guitar_mask(occ, rgb, frame, wood, half=11.0, front_pad=0.0, close=3, skin_extra=None, core=0.55, wood_pad=8, dc=0.0, a1min=-1e9, a1max=1e9):
    c = frame[:3]; V = frame[3:].reshape(3, 3)
    surf = occ & ~nd.binary_erosion(occ); key = keyof(rgb)
    W = np.isin(key, wood) & surf
    idx = np.argwhere(occ); pr = (idx - c) @ V.T; pr[:, 2] -= dc
    Pw = np.argwhere(W); prw = (Pw - c) @ V.T; prw[:, 2] -= dc; m = np.abs(prw[:, 2]) < half + 1; prw = prw[m]
    lo = np.floor(prw[:, :2].min(0)).astype(int) - 4; hi = np.ceil(prw[:, :2].max(0)).astype(int) + 4
    F = np.zeros(hi - lo + 1, bool); q = np.round(prw[:, :2]).astype(int) - lo; F[q[:, 0], q[:, 1]] = True
    # keep the big footprint component (drops stray wood-coloured specks)
    F = nd.binary_closing(F, iterations=close); F = nd.binary_fill_holes(F)
    lab, n = nd.label(F); s = nd.sum(F, lab, range(1, n + 1)); F = lab == (np.argmax(s) + 1)
    qa = np.round(pr[:, :2]).astype(int) - lo; ok = (qa >= 0).all(1) & (qa < F.shape).all(1)
    inF = np.zeros(len(idx), bool); inF[ok] = F[qa[ok, 0], qa[ok, 1]]; inF &= (pr[:, 0] >= a1min) & (pr[:, 0] <= a1max)
    R = inF & (pr[:, 2] > -half) & (pr[:, 2] < half + front_pad)
    Rm = np.zeros(occ.shape, bool); Rm[tuple(idx[R].T)] = True
    Fe = nd.binary_erosion(F, iterations=1); inFe = np.zeros(len(idx), bool); inFe[ok] = Fe[qa[ok, 0], qa[ok, 1]]; inFe &= inF
    Core = np.zeros(occ.shape, bool); Core[tuple(idx[inFe & (np.abs(pr[:, 2]) < half * core)].T)] = True
    Rw = np.zeros(occ.shape, bool); Rw[tuple(idx[inF & (np.abs(pr[:, 2]) < half + wood_pad)].T)] = True
    # surface voxels in R: skin -> not guitar; back-side voxels with non-wood colour -> body (shirt against the guitar back)
    sk = skinlike(rgb) & surf
    if skin_extra is not None: sk |= np.isin(key, skin_extra) & surf
    dmap = np.zeros(occ.shape, np.float32); dmap[tuple(idx.T)] = pr[:, 2]
    nonG = Rm & surf & (sk | (~np.isin(key, wood) & (dmap < -half * 0.45)))
    isG = (Rm & surf & ~nonG) | (Rw & surf & np.isin(key, wood))
    # interior voxels of R: label of the nearest surface voxel (guitar vs not) inside R ∪ surface
    seeds = np.zeros(occ.shape, np.int8); seeds[isG] = 1; seeds[surf & ~isG] = 2
    _, ind = nd.distance_transform_edt(seeds == 0, return_indices=True)
    lab_near = seeds[tuple(ind)]
    G = (Rm & (lab_near == 1)) | Core | (Rw & (lab_near == 1))
    lab, n = nd.label(G, np.ones((3, 3, 3))); s = nd.sum(G, lab, range(1, n + 1)); G = lab == (np.argmax(s) + 1)
    return G
