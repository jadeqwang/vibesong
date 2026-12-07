# shirt/jeans UV islands of the suit -> per-face island id (shared helper)
import numpy as np, cv2
def islands(SF, SUV, lab, N=1024):
    px = lambda uv: np.stack([uv[:, 0] * N, (1 - uv[:, 1]) * N], 1)
    isl = -np.ones(len(SF), int)
    for gid in np.unique(lab):
        mm = np.zeros((N, N), np.uint8); fl = [fi for fi, f in enumerate(SF) if lab[f[0]] == gid]
        for fi in fl: cv2.fillConvexPoly(mm, np.round(px(SUV[fi]) * 4).astype(np.int32), 255, shift=2)
        nl, cc = cv2.connectedComponents(cv2.dilate(mm, np.ones((3, 3), np.uint8)))
        for fi in fl:
            q = px(SUV[fi]).mean(0).astype(int); isl[fi] = gid * 100 + cc[min(q[1], N - 1), min(q[0], N - 1)]
    return isl
