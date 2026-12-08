# 3D sagittal stack of a body glb (rest pose): per height z, front/back surface y at the midline strip (|x| < 12 mm) of all skin meshes
# -> centre + depth; joints. Forward = +f (mm), f = -y(Blender). usage: xmn_axis.py GLB...
import sys, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); import xmc_glb; from xmc_glb import GLB
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/male'); import xmc_skel as xs
xmc_glb.NC['MAT4'] = 16
def load(path, names=('Body', 'MaxBody', 'MaxNeckTop')):
    g = GLB(path); T = []
    for m in g.J['meshes']:
        if m['name'] in names:
            for pr in m['primitives']:
                P = g.get(pr['attributes']['POSITION']).astype(float); F = g.get(pr['indices']).reshape(-1, 3)
                X = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1); T.append(X[F])
    return g, np.concatenate(T)
def midline(T, z, hw=0.012):
    """triangles crossing the plane z within |x|<hw: forward coords of the crossing points -> (front, back)"""
    zmin = T[:, :, 2].min(1); zmax = T[:, :, 2].max(1); t = T[(zmin < z) & (zmax > z)]
    pts = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        A, B = t[:, a], t[:, b]; ok = (A[:, 2] - z) * (B[:, 2] - z) < 0
        s = (z - A[ok, 2]) / (B[ok, 2] - A[ok, 2]); pts.append(A[ok] + s[:, None] * (B[ok] - A[ok]))
    p = np.concatenate(pts); p = p[np.abs(p[:, 0]) < hw]
    return (-p[:, 1].min() * 1000, -p[:, 1].max() * 1000) if len(p) else (np.nan, np.nan)
if __name__ == '__main__':
    for path in sys.argv[1:]:
        g, T = load(path); JB = xs.joints_blender(g.J)
        print(path.split('/')[-1]); print(' joints fwd mm / z:', {k: (round(-JB[k][1] * 1000), round(JB[k][2], 3)) for k in ('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'LeftShoulder', 'LeftArm', 'LeftUpLeg', 'LeftFoot') if k in JB})
        for z in (1.46, 1.42, 1.40, 1.38, 1.36, 1.34, 1.32, 1.30, 1.28, 1.25, 1.20, 1.15, 1.10, 1.00, 0.90, 0.85):
            f, b = midline(T, z); print('  z %.2f front %5.0f back %5.0f centre %5.0f depth %4.0f' % (z, f, b, (f + b) / 2, f - b))
