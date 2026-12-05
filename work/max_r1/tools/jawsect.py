# jawsect.py TAG [fit.npz] : r4 probe. Mesh sections of the Body (x = 0 mid-sagittal, x = +-0.025, +-0.045 m; one horizontal cut at y = chin-0.5cm)
# projected with the fit's profile cameras onto both profile drawings (zoom on chin/jaw/neck) -> log/jawsect_TAG.jpg
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
TAG = sys.argv[1]; st = np.load(sys.argv[2] if len(sys.argv) > 2 else f'{W15}/build/{TAG}_fit.npz')
S = Scene(f'{W15}/build/r13d_base.npz'); V = st['Vb'].astype(np.float64); tri = S.btri.cpu().numpy(); tin = S.tri_inner.cpu().numpy() > 0.5; tri = tri[~tin]
def section(axis, val):
    d = V[:, axis] - val; segs = []
    for t in tri:
        s = d[t]; pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (s[a] > 0) != (s[b] > 0): u = s[a] / (s[a] - s[b]); pts.append(V[t[a]] + u * (V[t[b]] - V[t[a]]))
        if len(pts) == 2: segs.append(pts)
    return np.array(segs)
def cam_of(v):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]
    return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
cuts = [(0, 0.0, (0, 255, 255)), (0, 0.025, (0, 200, 0)), (0, -0.025, (0, 200, 0)), (0, 0.045, (255, 120, 0)), (0, -0.045, (255, 120, 0))]
S_ = [(section(a, v_), c) for a, v_, c in cuts]
tiles = []
for v in ('head_profile_l', 'head_profile_r'):
    cam = cam_of(v); im = cv2.imread(f'{R2}/{v}.png'); Z = 3; x0 = 230 if v.endswith('_l') else 470; y0 = 470; w = 330
    big = cv2.resize(im[y0:y0 + w, x0:x0 + w], None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC)
    for segs, col in S_:
        if not len(segs): continue
        _, px, _ = project(T(segs.reshape(-1, 3)).float(), cam, 1024); px = px.cpu().numpy().reshape(-1, 2, 2)
        sel = segs[:, 0, 1] > 1.28
        for (a, b), s_ in zip(px, sel):
            if s_: cv2.line(big, tuple(((a - (x0, y0)) * Z).astype(int)), tuple(((b - (x0, y0)) * Z).astype(int)), col, 1, cv2.LINE_AA)
    # midline vertices as dots
    mid = (np.abs(V[:, 0]) < 0.006) & (V[:, 1] > 1.30) & (V[:, 1] < 1.40) & (V[:, 2] > -0.02)
    _, px, _ = project(T(V[mid]).float(), cam, 1024)
    for q in px.cpu().numpy(): cv2.circle(big, tuple(((q - (x0, y0)) * Z).astype(int)), 3, (0, 0, 255), -1)
    tiles.append(big)
cv2.imwrite(f'{W15}/log/jawsect_{TAG}.jpg', np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 88]); print('JAWSECT', f'{W15}/log/jawsect_{TAG}.jpg')
