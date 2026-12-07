# Shoulder-top offset per view: first silhouette row of the bare body vs first row of the drawn figure (shirt) in columns
# 9-14 cm either side of the head centre (front/q34/back: lateral; side: in front of / behind the neck), below the chin/hairline.
# + = model shoulder line BELOW the drawn one (cm). usage: xmc_shtop.py MASKS.npz [label]
import sys, json, numpy as np, cv2
CAM = json.load(open('/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/cam/xmc_body_cams.json'))
M = np.load(sys.argv[1]); out = {}
LIM = dict(front=212, q34=212, side=207, back=203)        # drawing chin / hairline rows (read off the gridded crops)
WIN = dict(front=(40, 440), q34=(425, 770), side=(770, 1060), back=(1060, 1480))
for v, (x0, x1) in WIN.items():
    fig = cv2.imread(f'/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/cam/xmc_mask_{v}.png', 0) > 0
    m = M[v] > 0; hair = M[v] == 2; s = CAM['views'][v]['scale_px_per_m']
    ys, xs = np.nonzero(hair[:, x0:x1]); c = x0 + (xs.min() + xs.max()) / 2
    res = {}
    if v == 'side':   # profile: shoulder top over the arm (drawing's MediaPipe shoulder column +-1.5 cm)
        L = np.load(f'/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/cam/xmc_pose_side.npy'); cx = L[[11, 12], 0].mean()
        dm, dd = [], []
        for x in range(int(cx - 0.015 * s), int(cx + 0.015 * s) + 1):
            a = np.flatnonzero(m[LIM[v]:, x]); b = np.flatnonzero(fig[LIM[v]:, x])
            if len(a) and len(b): dm.append(a[0]); dd.append(b[0])
        res['arm'] = round(float(np.median(np.array(dm) - np.array(dd)) / s * 100), 1); out[v] = res; continue
    for side in (-1, 1):
        cols = [int(c + side * d * s) for d in np.arange(0.09, 0.141, 0.01)]
        dm, dd = [], []
        for x in cols:
            a = np.flatnonzero(m[LIM[v]:, x]); b = np.flatnonzero(fig[LIM[v]:, x])
            if len(a) and len(b): dm.append(a[0]); dd.append(b[0])
        res['L' if side < 0 else 'R'] = round(float(np.median(np.array(dm) - np.array(dd)) / s * 100), 1) if dm else None
    out[v] = res
print('SHTOP', sys.argv[2] if len(sys.argv) > 2 else '', out)
