# body faces hidden under clothing (standard game practice: skin under cloth cannot poke through when posed). A body vertex is covered
# when a ray along its outward normal hits a garment within REACH; a face is hidden when all 3 corners are covered, then the hidden set
# is eroded by `ring` face rings so every garment edge keeps skin beneath it. Faces above zmax (neck / head) are never hidden.
import numpy as np, trimesh
import garm
def covered_faces(BV, BF, garments, reach=0.05, ring=2, zmax=1.30):
    n = garm.vnormals(BV, BF)
    GV = np.concatenate([g[0] for g in garments]); off = np.cumsum([0] + [len(g[0]) for g in garments])
    GF = np.concatenate([g[1] + o for g, o in zip(garments, off)])
    I = trimesh.ray.ray_triangle.RayMeshIntersector(trimesh.Trimesh(GV, GF, process=False))
    loc, ri, _ = I.intersects_location(BV + n * 0.0005, n, multiple_hits=False)
    cov = np.zeros(len(BV), bool); d = np.linalg.norm(loc - BV[ri], axis=1); cov[ri[d < reach]] = True
    hide = cov[BF].all(1) & (BV[BF][:, :, 2].max(1) < zmax)
    key = garm.weld_key(BV, 1e-5)
    for _ in range(ring):                         # erode: un-hide faces touching a visible face's vertex
        vis = np.zeros(key.max() + 1, bool); vis[key[BF[~hide]].ravel()] = True
        hide &= ~vis[key[BF]].any(1)
    return hide
