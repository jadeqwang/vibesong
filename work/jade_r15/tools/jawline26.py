# jawline26: drawn under-jaw shadow edge of both profile drawings as one line y = a + b z in model space (mean of the two profiles), + chin point helper
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import geoclean
def chin(V, V0, tri_, sk, N0, A):
    used = np.zeros(len(V), bool); used[tri_[sk].ravel()] = True; ok = used & ~geoclean.zone_tongue(V0, N0, A) & (np.abs(V[:, 0]) < 0.006) & (V[:, 1] > 1.36) & (V[:, 1] < 1.44)
    k = np.nonzero(ok)[0][np.argmax(V[ok, 2])]; return V[k, 2], V[k, 1]
def drawn_line(st, dl=-8.0):
    V0, tri_, A, N0, sk = geoclean.topo(); V = st['Vb'].astype(np.float64); cz, cy = chin(V, V0, tri_, sk, N0, A); res = []; info = []
    for v in ('head_profile_l', 'head_profile_r'):
        t = target(v); raw = t['raw']; skin = t['face']; left = 'profile_l' in v
        p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
        z = (np.abs(np.abs(V[:, 0]) - 0.045) < 0.02) & (V[:, 1] > 1.36) & (V[:, 1] < 1.5) & (V[:, 2] > 0.0); _, pix, _ = project(T(V[z]), cam, 1024); pix = pix.cpu().numpy()
        M, *_ = np.linalg.lstsq(np.c_[pix, np.ones(len(pix))], V[z][:, [2, 1]], rcond=None)   # pixel -> (z, y) on the jaw-side depth
        Lr = cv2.GaussianBlur(cv2.cvtColor(raw, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32), (0, 0), 2.5); rows = np.arange(1024)[:, None]
        ref = np.median(Lr[skin & (rows > 560) & (rows < 640)]); dark = (Lr < ref + dl) & skin; pts = []
        for x in range(1024):
            zz = M[0, 0] * x + M[2, 0]   # approx depth of this column (y term small)
            if not (cz - 0.085 < zz < cz - 0.018): continue
            col = dark[:, x]; ys = np.nonzero(col & (rows[:, 0] > 600))[0]
            if len(ys) == 0: continue
            y = ys.min(); zy = np.array([x, y, 1.0]) @ M; pts.append(zy)
        pts = np.array(pts); bb, aa = np.polyfit(pts[:, 0], pts[:, 1], 1); r = pts[:, 1] - (aa + bb * pts[:, 0]); k = np.abs(r) < 0.006; bb, aa = np.polyfit(pts[k, 0], pts[k, 1], 1)
        res.append((aa, bb)); info.append('%s a %.4f b %.3f n %d rms mm %.1f | y at chin-40 %.0f mm above chin tip level, chin-70 %.0f' % (v[5:], aa, bb, k.sum(), 1000 * np.sqrt((r[k] ** 2).mean()), 1000 * (aa + bb * (cz - 0.04) - cy), 1000 * (aa + bb * (cz - 0.07) - cy)))
    res = np.array(res).mean(0); return res[0], res[1], info
