"""wide-range (-1.2..+1.5 s) template fit, whole card + each half, for one take: widefit.py NAME TAKEGLOB S0 CARD CROP INSTALLED_LAG A B"""
import sys, glob, re, numpy as np, cv2, mediapipe as mp
name, take, s0, card, crop, li, A, B = sys.argv[1], glob.glob(sys.argv[2])[0], float(sys.argv[3]), sys.argv[4], [float(v) for v in sys.argv[5].split(',')], float(sys.argv[6]), float(sys.argv[7]), float(sys.argv[8])
SEG = eval(re.search(r"SEG = (\{.*?\})\[card\]", open('tools/cutscenes/pb_tmplsync.py').read(), re.S).group(1))[card]
cap = cv2.VideoCapture(take); fps = cap.get(cv2.CAP_PROP_FPS); fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=True, min_detection_confidence=.3); g = []
while True:
    ok, f = cap.read()
    if not ok: break
    h, w = f.shape[:2]; f = f[int(crop[1]*h):int(crop[3]*h), int(crop[0]*w):int(crop[2]*w)]; h, w = f.shape[:2]
    r = fm.process(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    if not r.multi_face_landmarks: g.append(np.nan); continue
    L = r.multi_face_landmarks[0].landmark; P = lambda i: np.array([L[i].x*w, L[i].y*h]); g.append(np.linalg.norm(P(13)-P(14)) / np.linalg.norm(P(10)-P(152)))
g = np.array(g); tm = np.arange(len(g))/fps; ok = ~np.isnan(g); g = np.interp(tm, tm[ok], g[ok]); g = g / g.max()
def tmpl(t):
    v = np.full_like(t, np.nan)
    for s, e, val in SEG: v[(t >= s) & (t <= e)] = val
    return v
def corr(lag, a, b):
    st = tm + s0 - lag; sel = (st >= a) & (st <= b); T = tmpl(st[sel]); m = g[sel]; k = ~np.isnan(T)
    if k.sum() < 8: return np.nan
    T, m = T[k] - T[k].mean(), m[k] - m[k].mean(); return float((T*m).sum() / np.sqrt((T*T).sum()*(m*m).sum() + 1e-12))
Ls = np.arange(-1.2, 1.51, 0.02); a0, b0 = SEG[0][0], SEG[-1][1]; mid = (a0 + b0) / 2; out = []
for nm, (a, b) in (("whole", (a0, b0)), ("1st", (a0, mid)), ("2nd", (mid, b0))):
    c = np.array([corr(l, a, b) for l in Ls]); i = int(np.nanargmax(c)); out.append(f"{nm} best {Ls[i]:+.2f} (r {c[i]:.2f}; r@installed {corr(li, a, b):.2f})")
print(f"{name} installed {li:+.2f} | " + " | ".join(out))
